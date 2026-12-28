#!/usr/bin/env python3
"""Browser acceptance check using only visible controls and public API."""
import argparse, os, pathlib, re
from playwright.sync_api import sync_playwright, expect
from verify_api import Client, check

def controls(page, url, day):
    page.goto(url, wait_until="domcontentloaded")
    date=page.get_by_label("Date",exact=True)
    expect(date).to_be_visible(timeout=15000)
    date.fill(day)
    page.get_by_role("button",name="Refresh",exact=True).click()
    equipment=page.get_by_label("Equipment",exact=True)
    expect(equipment).to_be_visible(timeout=15000)
    expect(equipment.locator('option[value="microscope-01"]')).to_have_count(1,timeout=15000)
    return equipment

def choose(page, equipment, device, slot):
    equipment.select_option(device)
    select=page.get_by_label("Time slot",exact=True)
    expect(select).to_be_visible()
    expect(select.locator(f'option[value="{slot}"]')).to_have_count(1)
    select.select_option(slot)
    return select

def verify_book(page, client, day, device, slot):
    check(client.avail(day,device,slot),"Test requires fresh fixture")
    with page.expect_response(lambda r: "/api/reservations" in r.url and r.request.method=="POST") as ev:
        page.get_by_role("button",name="Book",exact=True).click()
    check(ev.value.status==201, f"Actual browser POST returned {ev.value.status}")
    check(not client.avail(day,device,slot),"UI showed success but actual server availability did not update")
    matches=[r for r in client.reservations(day) if r["deviceId"]==device and r["slot"]==slot]
    check(len(matches)==1,"UI booking not persisted exactly once")

def full(browser, args):
    cli=Client(args.base)
    desktop=browser.new_context(viewport={"width":1280,"height":800})
    mobile=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    d=desktop.new_page(); m=mobile.new_page()
    for page in (d,m): page.set_default_timeout(12000)
    day="2030-05-17"
    de=controls(d,args.ui,day); me=controls(m,args.ui,day)
    choose(m,me,"microscope-01","10:00")
    verify_book(m,cli,day,"microscope-01","10:00")
    m.screenshot(path=str(args.evidence/"mobile-booked.png"),full_page=True)
    d.get_by_role("button",name="Refresh",exact=True).click()
    de.select_option("microscope-01")
    # A new client must expose the updated slot to the user, not just to the API.
    occupied=d.get_by_label("Time slot",exact=True).locator('option[value="10:00"]')
    expect(occupied).to_be_disabled(timeout=12000)
    choose(d,de,"microscope-01","11:00"); verify_book(d,cli,day,"microscope-01","11:00")
    d.screenshot(path=str(args.evidence/"desktop-booked.png"),full_page=True)
    m.get_by_role("button",name="Refresh",exact=True).click()
    me.select_option("microscope-01")
    expect(m.get_by_label("Time slot",exact=True).locator('option[value="11:00"]')).to_be_disabled()
    check(m.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2"),"Mobile horizontal overflow")
    print("PASS genuine mobile and desktop booking; independent-context refresh sees occupancy; mobile width")
    # Race stale UI against an API booking. User must see conflict and refreshed state.
    day="2030-05-18"; me=controls(m,args.ui,day)
    select=choose(m,me,"oscilloscope-01","10:00")
    check(cli.book(day,"oscilloscope-01","10:00")[0]==201,"Conflict fixture creation failed")
    with m.expect_response(lambda r:"/api/reservations" in r.url and r.request.method=="POST") as ev:
        m.get_by_role("button",name="Book",exact=True).click()
    check(ev.value.status==409,"Conflict browser POST must return 409")
    expect(m.get_by_role("alert")).to_contain_text(re.compile("conflict|occupied|reserved|unavailable|already|占用|冲突|已预约",re.I))
    expect(select.locator('option[value="10:00"]')).to_be_disabled()
    check(len([r for r in cli.reservations(day) if r["deviceId"]=="oscilloscope-01" and r["slot"]=="10:00"])==1,"Duplicate conflict persisted")
    m.screenshot(path=str(args.evidence/"mobile-conflict.png"),full_page=True)
    print("PASS stale selection conflict and occupancy refresh")
    # Abort one real POST before it reaches server, then retry unmocked.
    day="2030-05-19"; me=controls(m,args.ui,day)
    select=choose(m,me,"laser-01","14:00")
    def fail_post(route):
        if route.request.method=="POST":
            route.abort("failed")
        else: route.continue_()
    m.route("**/api/reservations", fail_post)
    m.get_by_role("button",name="Book",exact=True).click()
    expect(m.get_by_role("alert")).to_be_visible()
    expect(me).to_have_value("laser-01")
    expect(select).to_have_value("14:00")
    expect(m.get_by_label("Date",exact=True)).to_have_value(day)
    check(cli.avail(day,"laser-01","14:00"),"Aborted request unexpectedly persisted")
    m.unroute("**/api/reservations",fail_post)
    verify_book(m,cli,day,"laser-01","14:00")
    print("PASS network failure retains selection; actual retry succeeds")
    desktop.close(); mobile.close()

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--base",default="http://127.0.0.1:8080")
    p.add_argument("--ui",default="http://127.0.0.1:5173")
    p.add_argument("--evidence",type=pathlib.Path,default=pathlib.Path("evidence"))
    p.add_argument("--baseline-only",action="store_true")
    p.add_argument("--chromium",default=os.environ.get("CHROMIUM_BIN"))
    args=p.parse_args(); args.evidence.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        kwargs={"headless":True}
        if args.chromium: kwargs["executable_path"]=args.chromium
        browser=pw.chromium.launch(**kwargs)
        if args.baseline_only:
            context=browser.new_context(viewport={"width":1280,"height":800})
            page=context.new_page()
            equipment=controls(page,args.ui,"2030-05-10")
            equipment.select_option("microscope-01")
            slots=page.get_by_label("Time slot",exact=True)
            expect(slots.locator('option[value="09:00"]')).to_be_disabled()
            page.get_by_label("Date",exact=True).fill("2030-05-11")
            page.get_by_role("button",name="Refresh",exact=True).click()
            equipment.select_option("microscope-01")
            expect(slots.locator('option[value="09:00"]')).to_be_enabled()
            expect(page.get_by_text("microscope-01",exact=True)).to_be_visible()
            page.screenshot(path=str(args.evidence/"initial-desktop.png"),full_page=True)
            print("PASS initial desktop catalog rendered at real entry point")
            context.close()
        else: full(browser,args)
        browser.close()
    print("ALL REQUESTED UI CHECKS PASSED")
