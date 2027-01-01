"""Build the named-street inventory from OpenStreetMap way geometry.

usage: python3 -B _build/osm_streets.py <folder with streets1.json ... (Overpass 'way[highway~main classes][name]; out tags geom')>

Ways with the same name are joined into one street when they touch or come within 120 m, so Chester Road in Stretford
and Chester Road in Hazel Grove stay separate. For each street: length, speed limits by length, one-way share, lit
share, road number, class, and the ids of police-reported collisions within 20 m of its centre line, plus the road
features and bus stops along it. Only streets with at least 8 collisions are written.
Data: (c) OpenStreetMap contributors, Open Database Licence.
"""
import sys, os, csv, json, re, glob, math, collections
from pyproj import Transformer

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "inventory")
T = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
grid = collections.defaultdict(list)
for r in csv.DictReader(open(os.path.join(OUT, "gm_names.csv"), encoding="utf-8-sig")):
    if r["local_type"] == "Named Road":
        grid[(int(float(r["x"]) // 350), int(float(r["y"]) // 350))].append((float(r["x"]), float(r["y"])))
inside = lambda e, n: any((x - e) ** 2 + (y - n) ** 2 <= 350 ** 2 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for x, y in grid.get((int(e // 350) + dx, int(n // 350) + dy), ()))
ways, seen = [], set()
for fn in sorted(glob.glob(os.path.join(SRC, "streets*.json"))):
    for el in json.load(open(fn))["elements"]:
        if el["id"] in seen or "geometry" not in el:
            continue
        seen.add(el["id"])
        xs, ys = T.transform([g["lon"] for g in el["geometry"]], [g["lat"] for g in el["geometry"]])
        if inside(xs[len(xs) // 2], ys[len(ys) // 2]):   # keep only the part inside Greater Manchester
            ways.append((re.sub(r"\s+", " ", el["tags"]["name"]).strip(), el["tags"], list(zip(xs, ys))))
print("ways", len(ways))

by = collections.defaultdict(list)
for w in ways:
    by[w[0]].append(w)
streets = []
for name, ws in by.items():
    parent = list(range(len(ws)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    ends = [[w[2][0], w[2][-1]] + w[2][::5] for w in ws]
    for i in range(len(ws)):
        for j in range(i + 1, len(ws)):
            if find(i) != find(j) and any(abs(a[0] - b[0]) <= 120 and abs(a[1] - b[1]) <= 120 and math.hypot(a[0] - b[0], a[1] - b[1]) <= 120 for a in ends[i] for b in ends[j]):
                parent[find(i)] = find(j)
    comp = collections.defaultdict(list)
    for i, w in enumerate(ws):
        comp[find(i)].append(w)
    streets += [(name, c) for c in comp.values()]
print("streets", len(streets))

cell = 100
seg = collections.defaultdict(list)                    # grid cell -> (street index, x1, y1, x2, y2)
for si, (_, ws) in enumerate(streets):
    for _, _, pts in ws:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x2 - x1, y2 - y1) // cell) + 1)
            for k in range(n + 1):
                seg[(int((x1 + (x2 - x1) * k / n) // cell), int((y1 + (y2 - y1) * k / n) // cell))].append((si, x1, y1, x2, y2))


def dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    t = 0 if dx == dy == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)


def on(px, py, rad):
    hit = set()
    for cx in (-1, 0, 1):
        for cy in (-1, 0, 1):
            for si, x1, y1, x2, y2 in seg.get((int(px // cell) + cx, int(py // cell) + cy), ()):
                if si not in hit and dist(px, py, x1, y1, x2, y2) <= rad:
                    hit.add(si)
    return hit


cols = collections.defaultdict(list)
for c in csv.DictReader(open(os.path.join(OUT, "gm_collisions.csv"), encoding="utf-8-sig")):
    if c["location_easting_osgr"] not in ("", "NULL"):
        for si in on(float(c["location_easting_osgr"]), float(c["location_northing_osgr"]), 20):
            cols[si].append(c["collision_index"])
feat = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(os.path.join(OUT, "gm_osm_features.csv"))):
    for si in on(float(r["e"]), float(r["n"]), 12):
        feat[si][r["kind"]] += 1
for r in csv.DictReader(open(os.path.join(OUT, "gm_stops.csv"), encoding="utf-8")):
    if r["kind"] == "bus":
        for si in on(float(r["e"]), float(r["n"]), 25):
            feat[si]["bus"] += 1

out = []
for si, (name, ws) in enumerate(streets):
    if len(cols[si]) < 8:
        continue
    L = lambda pts: sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    tot = sum(L(p) for _, _, p in ws)
    road_len = sum(L(p) * (0.5 if t.get('oneway') == 'yes' and len(ws) > 1 else 1) for _, t, p in ws)   # a dual carriageway is drawn twice
    lim, cls, refs = collections.Counter(), collections.Counter(), collections.Counter()
    oneway = lit = buslane = cyc = 0
    for _, t, p in ws:
        l = L(p)
        m = re.match(r"(\d+) mph", t.get("maxspeed", ""))
        lim[m.group(1) if m else "unknown"] += l
        cls[t["highway"]] += l
        for r in t.get("ref", "").split(";"):
            if r.strip():
                refs[r.strip()] += l
        oneway += l * (t.get("oneway") == "yes")
        lit += l * (t.get("lit") == "yes")
        buslane += l * any(k.startswith(("busway", "lanes:bus", "bus:lanes", "lanes:psv", "psv:lanes")) for k in t)
        cyc += l * any(k.startswith("cycleway") and v not in ("no", "none", "separate") for k, v in t.items())
    allp = [q for _, _, p in ws for q in p]
    out.append(dict(name=name, e=round(sum(q[0] for q in allp) / len(allp)), n=round(sum(q[1] for q in allp) / len(allp)), length=round(road_len),
                    limits={k: round(v) for k, v in lim.items()}, cls=cls.most_common(1)[0][0], refs=[r for r, v in refs.most_common(2) if v >= 0.25 * tot],
                    oneway=round(100 * oneway / tot), lit=round(100 * lit / tot), buslane=round(100 * buslane / tot), cycle=round(100 * cyc / tot),
                    feat=dict(feat[si]), cols=cols[si],
                    box=[round(min(q[0] for q in allp)), round(min(q[1] for q in allp)), round(max(q[0] for q in allp)), round(max(q[1] for q in allp))]))
json.dump(out, open(os.path.join(OUT, "gm_streets.json"), "w"), separators=(",", ":"))
print("written", len(out), [(t, sum(1 for s in out if len(s["cols"]) >= t)) for t in (8, 10, 15, 20, 30)])
print(sorted(((len(s["cols"]), s["name"], s["length"], s["refs"]) for s in out), reverse=True)[:12])
