# Berlin Christmas market crawl planner

Run in this order (Python 3.10+):

    python prepare.py --from 2026-12-17 --to 2026-12-31   # which markets are open when
    pip install osmnx networkx
    python matrix.py                                        # real walking times (first run is slow)
    python solve.py --date 2026-12-19 --start 17:00 --end 21:00 --lat 52.5208 --lon 13.4094
    python benchmark.py                                     # beam search vs nearest-next baseline

`python matrix.py --haversine` is a quick straight-line test version.
Output `route.geojson` can be dragged onto https://geojson.io

Data: ODIS Weihnachtsmarktkarte / Senatsverwaltung fuer Wirtschaft, Energie und Betriebe (CC BY 4.0).
Four markets list no closing time; the code assumes 4 h after opening and flags them.
