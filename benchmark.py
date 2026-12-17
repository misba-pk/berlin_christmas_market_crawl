"""Beam search vs nearest-next baseline on random evenings.  python benchmark.py [matrix_file]"""
import random, sys, datetime as dt, statistics as st
from solve import load_problem, plan
from common import hours_for

mat = sys.argv[1] if len(sys.argv) > 1 else "matrix_walk.json"
T, idx, full = load_problem(mat)
random.seed(1)
days = [dt.date(2026, 12, d) for d in (17, 18, 19, 20, 21, 22, 23, 26, 27)]
rows = []
for _ in range(40):
    d = random.choice(days); t0 = random.choice([960, 1020, 1080]); t1 = t0 + 180
    open_ids = [i for i in idx if hours_for(full[i], d)]
    if len(open_ids) < 3: continue
    s = random.choice(open_ids)
    g = plan(T, idx, full, d, t0, t1, s, greedy=True)
    b = plan(T, idx, full, d, t0, t1, s)
    rows.append((len(g[4]), len(b[4]), g[0], b[0], g[5], b[5]))
print(f"{len(rows)} scenarios (3 h window, 35 min per market)")
print(f"markets visited   nearest-next {st.mean(r[0] for r in rows):.2f}   beam {st.mean(r[1] for r in rows):.2f}")
print(f"score             nearest-next {st.mean(r[2] for r in rows):.2f}   beam {st.mean(r[3] for r in rows):.2f}")
print(f"walking minutes   nearest-next {st.mean(r[4] for r in rows):.0f}     beam {st.mean(r[5] for r in rows):.0f}")
