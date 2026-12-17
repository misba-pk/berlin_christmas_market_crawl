"""Builds index.html (self-contained: data + planner inlined).  python3 build_site.py"""
import json, os, datetime as dt
from common import load, hours_for, close_assumed

mat = json.load(open("matrix_walk.json"))
full = {m["id"]: m for m in load()}
days = [dt.date(2026, 12, 17) + dt.timedelta(days=k) for k in range(15)]
markets = []
for i in mat["ids"]:
    m = full[i]
    markets.append(dict(
        id=i, name=m["name"], lat=m["lat"], lng=m["lng"], typ=m["typ"], bezirk=m["bezirk"],
        free=m["eintritt"]["art"] in ("frei", "spende"), entry=m["eintritt"]["text"],
        web=(m.get("web") or {}).get("url", ""), webkind=(m.get("web") or {}).get("art", ""),
        hours={d.isoformat(): list(hours_for(m, d)) for d in days if hours_for(m, d)},
        assumed=[d.isoformat() for d in days if close_assumed(m, d)]))
T = [[round(x, 2) for x in row] for row in mat["minutes"]]
data = dict(markets=markets, T=T, days=[d.isoformat() for d in days])
stand = json.load(open("markets.json", encoding="utf-8"))["stand"]
html = open("template.html", encoding="utf-8").read().replace("__DATA__", json.dumps(data, ensure_ascii=False)).replace("__STAND__", stand).replace("__CARTO_KEY__", os.environ.get("CARTO_KEY", ""))
open("index.html", "w", encoding="utf-8").write(html)
print(f"index.html written: {len(markets)} markets, {len(html) // 1024} KB")
