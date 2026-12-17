"""Step 3: route planner (beam search over markets, respects opening hours + time budget).
   python solve.py --date 2026-12-19 --start 17:00 --end 21:00 --from-market 41
   python solve.py --date 2026-12-19 --start 17:00 --end 21:00 --lat 52.52 --lon 13.38 --free-only"""
import argparse, datetime as dt, json
from common import load, hours_for, close_assumed, haversine_m, fmt, parse_hhmm, WALK_M_PER_MIN, DETOUR

def load_problem(matrix_path="matrix_walk.json"):
    mat = json.load(open(matrix_path))
    idx = {i: k for k, i in enumerate(mat["ids"])}
    full = {m["id"]: m for m in load()}
    return mat["minutes"], idx, full

def score(m):
    return 1.0 + (0.5 if m["typ"] == "klassiker" else 0.0)

def plan(T, idx, full, date, t0, t1, start, dwell=35, free_only=False, beam=300, max_wait=20, greedy=False, max_leg=45):
    cands = {}
    for i in idx:
        m = full[i]
        h = hours_for(m, date)
        if h and (not free_only or m["eintritt"]["art"] in ("frei", "spende")):
            cands[i] = (m, h)

    def travel(frm, to):
        if isinstance(frm, tuple):    # (lat, lon) start point
            return haversine_m(frm[0], frm[1], full[to]["lat"], full[to]["lng"]) * DETOUR / WALK_M_PER_MIN
        return T[idx[frm]][idx[to]]

    def step(state, c):
        sc, t, last, vis, route, walk = state
        m, (o, cl) = cands[c]
        tr = travel(last, c)
        if tr > max_leg: return None
        arr = t + tr
        if arr < o:
            if o - arr > max_wait: return None
            arr = o
        if arr + dwell > cl or arr + dwell > t1: return None
        return (sc + score(m), arr + dwell, c, vis | {c}, route + [(c, arr, arr + dwell)], walk + tr)

    init = (0.0, t0, start, frozenset(), [], 0.0)
    best, frontier = init, [init]
    while frontier:
        nxt = {}
        for s in frontier:
            options = [x for x in (step(s, c) for c in cands if c not in s[3]) if x]
            if greedy and options:          # nearest-next baseline
                options = [min(options, key=lambda x: x[5] - s[5])]
            for x in options:
                key = (x[3], x[2])
                if key not in nxt or x[1] < nxt[key][1]:
                    nxt[key] = x
        frontier = sorted(nxt.values(), key=lambda x: (-x[0], x[1]))[:beam]
        if frontier and (frontier[0][0], -frontier[0][1]) > (best[0], -best[1]):
            best = frontier[0]
    return best

def show(best, full, date):
    sc, t, last, vis, route, walk = best
    print(f"\n{len(route)} markets, score {sc:.1f}, walking {walk:.0f} min, finish {fmt(t)}\n")
    for k, (c, a, d) in enumerate(route, 1):
        m = full[c]
        print(f" {k}. {fmt(a)}-{fmt(d)}  {m['name']}  ({m['bezirk']}, entry: {m['eintritt']['art']})"
              + ("  [closing time not listed - assumed]" if close_assumed(m, date) else ""))

def to_geojson(best, full, start, path="route.geojson"):
    pts = [[full[c]["lng"], full[c]["lat"]] for c, _, _ in best[4]]
    if isinstance(start, tuple): pts = [[start[1], start[0]]] + pts
    elif start in full: pts = [[full[start]["lng"], full[start]["lat"]]] + pts
    feats = [{"type": "Feature", "properties": {"stop": k, "name": full[c]["name"], "arrive": fmt(a)},
              "geometry": {"type": "Point", "coordinates": [full[c]["lng"], full[c]["lat"]]}}
             for k, (c, a, d) in enumerate(best[4], 1)]
    feats.append({"type": "Feature", "properties": {"name": "route"}, "geometry": {"type": "LineString", "coordinates": pts}})
    json.dump({"type": "FeatureCollection", "features": feats}, open(path, "w"))
    print(f"\nroute written to {path} (drag it onto geojson.io to see it)")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--start", default="17:00"); ap.add_argument("--end", default="21:00")
    ap.add_argument("--from-market"); ap.add_argument("--lat", type=float); ap.add_argument("--lon", type=float)
    ap.add_argument("--dwell", type=int, default=35); ap.add_argument("--free-only", action="store_true")
    ap.add_argument("--matrix", default="matrix_walk.json"); ap.add_argument("--max-leg", type=int, default=45)
    a = ap.parse_args()
    T, idx, full = load_problem(a.matrix)
    start = a.from_market if a.from_market else (a.lat, a.lon)
    best = plan(T, idx, full, dt.date.fromisoformat(a.date), parse_hhmm(a.start), parse_hhmm(a.end),
                start, a.dwell, a.free_only, max_leg=a.max_leg)
    show(best, full, dt.date.fromisoformat(a.date)); to_geojson(best, full, start)
