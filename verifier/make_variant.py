#!/usr/bin/env python3
"""Produce isolated negative/alternate implementations to demonstrate verifier sensitivity.
Original reference is never changed; excludes generated output and caches.
"""
import argparse, pathlib, shutil
def replace_file(path, old, new):
    text=path.read_text(encoding='utf-8')
    if text.count(old)!=1:
        raise ValueError(f"Variant marker not unique: {path}")
    path.write_text(text.replace(old,new,1),encoding='utf-8',newline='\n')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('kind',choices=('desktop-only','fake-success','missing-confirmation','fake-refresh','alternative'))
    p.add_argument('--reference',type=pathlib.Path,default=pathlib.Path('reference'))
    p.add_argument('--out',type=pathlib.Path,required=True)
    a=p.parse_args(); src=a.reference.resolve(); dest=a.out.resolve()
    if dest.exists() or dest==src or src in dest.parents:
        raise SystemExit('Variant output must be new, outside reference')
    shutil.copytree(src,dest,ignore=shutil.ignore_patterns('target','node_modules','dist','logs','.git'))
    app=dest/'frontend/src/App.vue'
    if a.kind=='desktop-only':
        with (dest/'frontend/src/style.css').open('a',encoding='utf-8',newline='\n') as f:
            f.write('\n/* DELIBERATELY DEFECTIVE: no booking interface at phone viewport */\n@media(max-width:600px){ .side{display:none!important} }\n')
    elif a.kind=='fake-success':
        # Replace the whole method, not an unreachable post-return tail;
        # the deliberately deceptive variant must itself compile.
        text=app.read_text(encoding='utf-8')
        start_marker="async function book(){"
        end_marker="\nwatch(day,"
        if text.count(start_marker)!=1 or text.count(end_marker)!=1:
            raise ValueError("Fake success markers not unique")
        begin=text.index(start_marker)
        end=text.index(end_marker,begin)
        replacement="async function book(){\n  if(!canBook.value)return\n  status.value='Reservation confirmed.'\n}\n"
        app.write_text(text[:begin]+replacement+text[end:],encoding='utf-8',newline='\n')
    elif a.kind=='missing-confirmation':
        replace_file(app,"status.value='Reservation confirmed.'","status.value=''")
    elif a.kind=='fake-refresh':
        replace_file(app,"      await refresh(false)\n      return",
          "      if(selectedSlot.value)selectedSlot.value.available=false\n      return")
    else:
        # Replace the efficient set lookup with a different correct linear scan of
        # actual persisted bookings; neither exact code nor data structure is part of the behavior contract.
        ctrl=dest/'booking-service/src/main/java/org/example/lab/booking/BookingController.java'
        replace_file(ctrl,'''Set<List<String>> occupied=new HashSet<>();
        for(Reservation r:reservations(day)) occupied.add(List.of(r.deviceId(),r.slot()));''',
            '''List<Reservation> dayReservations=reservations(day);''')
        replace_file(ctrl,'''!occupied.contains(List.of(d.id(),s))''',
            '''dayReservations.stream().noneMatch(r -> r.deviceId().equals(d.id()) && r.slot().equals(s))''')
        replace_file(app,'Browse daily time slots','Find a time to use the lab')
        replace_file(app,'{{device.id}}</p>','ID: {{device.id}}</p>')
        replace_file(app,"status.value='Reservation confirmed.'","status.value='Successfully booked.'")
    print(f"Created {a.kind} at {dest}; build and run independently against fresh fixture.")
if __name__=='__main__':main()
