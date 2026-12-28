#!/usr/bin/env python3
"""Black-box contract verifier: no imports, database reads or source coupling."""
import argparse
import concurrent.futures
import json
import threading
import time
import urllib.error
import urllib.request
import urllib.parse

DEVICES = {"microscope-01", "oscilloscope-01", "laser-01"}
SLOTS = {"09:00", "10:00", "11:00", "14:00"}

def check(condition, message):
    if not condition:
        raise AssertionError(message)

class Client:
    def __init__(self, base):
        self.base = base.rstrip("/")
    def request(self, method, path, payload=None):
        body = None if payload is None else json.dumps(payload).encode()
        req = urllib.request.Request(self.base + path, data=body, method=method,
              headers={"Accept":"application/json", "Content-Type":"application/json"})
        try:
            response = urllib.request.urlopen(req, timeout=8)
        except urllib.error.HTTPError as err:
            response = err
        with response:
            status, raw = response.status, response.read()
        try:
            data = json.loads(raw)
        except (ValueError, UnicodeError):
            data = None
        return status, data
    def data(self, path):
        status, obj = self.request("GET", path)
        check(status == 200 and isinstance(obj, dict) and isinstance(obj.get("data"), list),
              f"GET {path}: expected 200/data array, got {status}, {obj}")
        return obj["data"]
    def equipment(self, day):
        rows = self.data("/api/equipment?date="+urllib.parse.quote(day))
        byid = {r["id"]:r for r in rows}
        check(len(byid)==len(rows), "Duplicate equipment IDs")
        return byid
    def avail(self, day, device, slot):
        eq = self.equipment(day)[device]
        matches = [s for s in eq["slots"] if s["time"] == slot]
        check(len(matches)==1 and type(matches[0]["available"]) is bool, "Invalid/duplicate slot or availability")
        return matches[0]["available"]
    def reservations(self, day):
        return self.data("/api/reservations?date="+day)
    def book(self, day, device, slot):
        return self.request("POST", "/api/reservations", {"deviceId":device,"date":day,"slot":slot})

def error_reason(status, body):
    check(isinstance(body, dict), f"HTTP {status}: missing JSON error explanation")
    reason = next((body.get(k) for k in ("message","detail","error")
                   if isinstance(body.get(k),str) and body[k].strip()), "")
    check(reason.strip().lower() not in {"","bad request","not found","conflict","error","not implemented"},
          f"HTTP {status}: missing specific error reason: {body}")

def baseline(c):
    day = "2030-05-10"
    eq = c.equipment(day)
    check(set(eq)==DEVICES, f"Fixture devices: {set(eq)}")
    for device, value in eq.items():
        check(isinstance(value.get("name"), str) and value["name"].strip(), "Missing display name: "+device)
        check({s["time"] for s in value["slots"]}==SLOTS and len(value["slots"])==4,"Missing/duplicate slots")
        for s in value["slots"]:
            check(type(s.get("available")) is bool,"Availability is not boolean")
    check(c.avail(day,"microscope-01","09:00") is False,"Seed reservation not shown")
    check(c.avail(day,"oscilloscope-01","09:00") is True,"Unrelated seed state changed")
    check(c.avail("2030-05-11","microscope-01","09:00") is True,"Date filter has stale occupancy")
    for boundary in ("2030-05-01","2030-05-31"):
        check(set(c.equipment(boundary))==DEVICES, f"Valid boundary rejected: {boundary}")
    for path in ("/api/equipment","/api/reservations"):
        for query in ("","?date=2030-06-01","?date=2030-05-32","?date="):
            st,body=c.request("GET",path+query)
            check(st==400,f"Invalid GET {path+query}: got HTTP {st}")
            error_reason(st,body)
    print("PASS baseline catalog, fixture, date separation and GET boundary validation")

def reference(c):
    day="2030-05-12"; dev="microscope-01"; slot="10:00"
    check(c.avail(day,dev,slot),"Test fixture dirty; restart with clean database")
    st, obj = c.book(day,dev,slot)
    check(st==201 and isinstance(obj,dict) and isinstance(obj.get("data"),dict),
          f"Expected 201/data reservation, received {st}: {obj}")
    r=obj["data"]
    check(r.get("id") is not None and str(r["id"]) and (r.get("deviceId"),r.get("date"),r.get("slot"))==(dev,day,slot),"Incorrect reservation payload")
    check(c.avail(day,dev,slot) is False,"Availability did not reflect actual accepted booking")
    check(c.avail(day,"laser-01",slot) is True,"Unrelated device changed")
    check(c.avail("2030-05-13",dev,slot) is True,"Unrelated date changed")
    matches=[x for x in c.reservations(day) if (x.get("deviceId"),x.get("date"),x.get("slot"))==(dev,day,slot)]
    check(len(matches)==1 and matches[0].get("id")==r["id"],"Reservation not reflected in list")
    st,body=c.book(day,dev,slot)
    check(st==409,"Duplicate booking did not return HTTP 409")
    error_reason(st,body)
    check(len([x for x in c.reservations(day) if x.get("deviceId")==dev and x.get("slot")==slot])==1,"Duplicate persisted")
    print("PASS booking persistence, cross-client occupancy and conflict")
    d="2030-05-14"
    before=c.reservations(d)
    for payload,expected in [
        ({"deviceId":"not-found","date":d,"slot":"09:00"},404),
        ({"deviceId":dev,"date":"2030-02-30","slot":"09:00"},400),
        ({"deviceId":dev,"date":"2030-06-01","slot":"09:00"},400),
        ({"deviceId":dev,"date":d,"slot":"12:37"},400),
        ({"deviceId":dev,"date":d},400),
        ({"date":d,"slot":"09:00"},400),
        ({"deviceId":" ","date":d,"slot":"09:00"},400),
        ({"deviceId":dev,"date":d,"slot":" "},400),
        ({"deviceId":dev,"slot":"09:00"},400),
    ]:
        st,body=c.request("POST","/api/reservations",payload)
        check(st==expected,f"Validation {payload}: {st} != {expected}; {body}")
        error_reason(st,body)
    check(c.reservations(d)==before and c.avail(d,dev,"09:00"),"Invalid input polluted state")
    print("PASS invalid date/slot, missing fields and unknown device")
    # Independent dates and four synchronized clients per round reduce accidental
    # passes of non-atomic check-then-insert implementations; not a load test.
    dev="oscilloscope-01"; slot="11:00"
    for day in ("2030-05-15","2030-05-16","2030-05-20","2030-05-21"):
        check(c.avail(day,dev,slot),"Race fixture dirty")
        barrier=threading.Barrier(4)
        def race():
            local=Client(c.base)
            barrier.wait(timeout=5)
            st,body=local.book(day,dev,slot)
            if st==409: error_reason(st,body)
            return st
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results=sorted(pool.map(lambda _:race(),range(4)))
        check(results==[201,409,409,409],f"Concurrent bookings expected one 201 and three 409, got {results}")
        check(len([x for x in c.reservations(day) if x.get("deviceId")==dev and x.get("slot")==slot])==1,"Race created multiple persisted records")
        check(c.avail(day,dev,slot) is False,"After race slot remained available")
    print("PASS concurrent conflicting requests: four rounds, four clients, exactly one success each")
    
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--base",default="http://127.0.0.1:8080")
    parser.add_argument("--baseline-only",action="store_true")
    args=parser.parse_args()
    c=Client(args.base)
    baseline(c)
    if not args.baseline_only: reference(c)
    print("ALL REQUESTED API CHECKS PASSED")
