"""Step 1: which markets are open when?   python prepare.py --from 2026-12-17 --to 2026-12-31"""
import argparse, datetime as dt, json
from common import load, hours_for, fmt

ap = argparse.ArgumentParser()
ap.add_argument("--from", dest="d0", default=dt.date.today().isoformat())
ap.add_argument("--to", dest="d1", default="2026-12-31")
a = ap.parse_args()
d0, d1 = dt.date.fromisoformat(a.d0), dt.date.fromisoformat(a.d1)

M = load()
keep, d = {}, d0
print("date        open markets")
while d <= d1:
    n = 0
    for m in M:
        if hours_for(m, d):
            n += 1
            keep[m["id"]] = m
    print(f"{d} {d.strftime('%a')}  {n}")
    d += dt.timedelta(days=1)

out = [dict(id=m["id"], name=m["name"], lat=m["lat"], lng=m["lng"], typ=m["typ"],
            bezirk=m["bezirk"], eintritt=m["eintritt"]["art"], oepnv=m.get("oepnv"))
       for m in keep.values()]
json.dump(out, open("markets_open.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"\n{len(out)} distinct markets open at least once in the range -> markets_open.json")
