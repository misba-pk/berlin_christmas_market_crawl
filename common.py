"""Shared helpers: load markets, opening hours per date, distances."""
import json, math, datetime as dt

def load(path="markets.json"):
    return json.load(open(path, encoding="utf-8"))["maerkte"]

ASSUMED_OPEN_MIN = 240   # some markets list no closing time: assume 4 h after opening

def _raw_hours(m, d):
    s = d.isoformat()
    if s in m.get("zu", []):
        return None
    if s in m.get("sonder", {}):
        return m["sonder"][s]
    if not (m["von"] <= s <= m["bis"]):
        return None
    return m["woche"][d.weekday()]       # 0 = Monday

def hours_for(m, d):
    """(open_min, close_min) minutes after midnight for market m on date d, or None if closed."""
    h = _raw_hours(m, d)
    if not h:
        return None
    a, b = h
    return (a, b if b is not None else a + ASSUMED_OPEN_MIN)

def close_assumed(m, d):
    h = _raw_hours(m, d)
    return bool(h) and h[1] is None

def haversine_m(lat1, lon1, lat2, lon2):
    R = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))

WALK_M_PER_MIN = 80.0      # 4.8 km/h
DETOUR = 1.3               # straight line -> street distance fallback

def fmt(minutes):
    minutes = int(round(minutes))
    return f"{minutes // 60:02d}:{minutes % 60:02d}"

def parse_hhmm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)
