"""Real walking-time matrix from openrouteservice (OpenStreetMap data), one API request.
   1) free key: https://openrouteservice.org/dev/#/signup   (Standard plan)
   2) export ORS_API_KEY="your_key_here"
   3) python matrix_ors.py            # writes matrix_walk.json (same format solve.py reads)
No extra packages needed.
Attribution when you publish: (c) openrouteservice.org by HeiGIT | Map data (c) OpenStreetMap contributors"""
import json, os, sys, urllib.request, urllib.error
from common import haversine_m, WALK_M_PER_MIN, DETOUR

key = os.environ.get("ORS_API_KEY")
if not key:
    sys.exit("Set your key first:  export ORS_API_KEY='...'")

M = json.load(open("markets_open.json", encoding="utf-8"))
n = len(M)
if n * n > 3500:
    sys.exit(f"{n}x{n} exceeds the 3500-route limit per request; split into blocks")

body = json.dumps({"locations": [[m["lng"], m["lat"]] for m in M], "metrics": ["duration"]}).encode()
URL = "https://api.heigit.org/openrouteservice/v2/matrix/foot-walking"
UA = "xmas-crawl-planner/1.0 (student project, Berlin)"

def call(url, headers):
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                          "Accept": "application/json", "User-Agent": UA, **headers})
    return json.load(urllib.request.urlopen(req, timeout=120))

resp = None
for label, url, hdr in [("key as query parameter", URL + "?api_key=" + key, {}),
                        ("key in Authorization header", URL, {"Authorization": key})]:
    try:
        resp = call(url, hdr)
        print("OK using", label)
        break
    except urllib.error.HTTPError as e:
        print(f"{label}: error {e.code}: {e.read().decode()[:200]}")
if resp is None:
    sys.exit("Both attempts failed - see messages above.")

dur = resp["durations"]            # seconds
T, missing = [], 0
for i in range(n):
    row = []
    for j in range(n):
        v = dur[i][j]
        if i == j:
            row.append(0.0)
        elif v is None:            # point not routable: fall back to straight line
            missing += 1
            row.append(haversine_m(M[i]["lat"], M[i]["lng"], M[j]["lat"], M[j]["lng"]) * DETOUR / WALK_M_PER_MIN)
        else:
            row.append(v / 60.0)
    T.append(row)
json.dump({"ids": [m["id"] for m in M], "minutes": T, "mode": "walk-ors"}, open("matrix_walk.json", "w"))
print(f"wrote matrix_walk.json ({n}x{n}), {missing} pairs fell back to straight-line")
