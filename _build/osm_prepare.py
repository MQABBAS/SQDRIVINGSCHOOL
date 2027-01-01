"""Turn the raw OpenStreetMap and NaPTAN downloads into the small inventory files the page generators read.

usage: python3 -B _build/osm_prepare.py <folder with retail.json, leisure.json, industrial.json, signals.json,
       crossings.json, calming.json, roundabouts.json (Overpass 'out center tags') and naptan180.csv>

Data: (c) OpenStreetMap contributors, Open Database Licence; NaPTAN, Department for Transport, Open Government Licence.
Only points inside Greater Manchester are kept: a point counts as inside when an Ordnance Survey named road for
Greater Manchester lies within 350 metres.
"""
import sys, os, csv, json, re, collections
from pyproj import Transformer

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "inventory")
T = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
grid = collections.defaultdict(list)
for r in csv.DictReader(open(os.path.join(OUT, "gm_names.csv"), encoding="utf-8-sig")):
    if r["local_type"] == "Named Road":
        x, y = float(r["x"]), float(r["y"])
        grid[(int(x // 350), int(y // 350))].append((x, y))


def inside(e, n):
    gx, gy = int(e // 350), int(n // 350)
    return any((x - e) ** 2 + (y - n) ** 2 <= 350 ** 2 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for x, y in grid.get((gx + dx, gy + dy), ()))


def els(name):
    for el in json.load(open(os.path.join(SRC, name + ".json")))["elements"]:
        lat, lon = (el["lat"], el["lon"]) if "lat" in el else (el.get("center", {}).get("lat"), el.get("center", {}).get("lon"))
        if lat is None:
            continue
        e, n = T.transform(lon, lat)
        if inside(e, n):
            yield el.get("tags", {}), round(e), round(n), el["type"]


feat = []
for t, e, n, _ in els("signals"):
    feat.append(({"traffic_signals": "signals", "mini_roundabout": "mini_roundabout", "motorway_junction": "motorway_junction", "speed_camera": "speed_camera"}[t["highway"]], e, n))
for t, e, n, _ in els("crossings"):
    c = t.get("crossing", "")
    k = "crossing_signals" if "signals" in c or c in ("toucan", "puffin", "pelican", "controlled") else "crossing_zebra" if c == "zebra" or t.get("crossing_ref") == "zebra" else None
    if k:
        feat.append((k, e, n))
for t, e, n, _ in els("calming"):
    c = t["traffic_calming"]
    feat.append(("hump" if re.search("hump|bump|cushion|table", c) else "narrowing" if re.search("choker|chicane|island", c) else "calming_other", e, n))
with open(os.path.join(OUT, "gm_osm_features.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["kind", "e", "n"]); w.writerows(sorted(feat))
print("features", collections.Counter(k for k, _, _ in feat))

places = []
for t, e, n, typ in els("retail"):
    nm = t.get("name")
    if nm and (t.get("shop") == "mall" or t.get("landuse") == "retail"):
        places.append(("retail", nm, e, n, typ))
    elif nm and t.get("shop") == "supermarket":
        places.append(("supermarket", nm, e, n, typ))
for t, e, n, typ in els("industrial"):
    if t.get("name") and t.get("landuse") == "industrial":
        places.append(("industrial", t["name"], e, n, typ))
    elif t.get("name") and t.get("amenity") == "parking":
        places.append(("parking", t["name"], e, n, typ))
for t, e, n, typ in els("leisure"):
    k = t.get("leisure") if t.get("leisure") in ("stadium", "sports_centre", "park") else t.get("amenity") if t.get("amenity") in ("cinema", "theatre") else t.get("tourism")
    if t.get("name") and k:
        places.append((k, t["name"], e, n, typ))
for t, e, n, typ in els("roundabouts"):
    if t.get("name"):
        places.append(("roundabout", t["name"], e, n, typ))
with open(os.path.join(OUT, "gm_osm_places.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["kind", "name", "e", "n", "osm_type"]); w.writerows(sorted(set(places)))
print("places", collections.Counter(p[0] for p in places))

stops, bus = {}, 0
rows = [r for r in csv.DictReader(open(os.path.join(SRC, "naptan180.csv"), encoding="utf-8-sig")) if r["Status"] == "active" and r["Easting"]]
with open(os.path.join(OUT, "gm_stops.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["kind", "name", "e", "n", "locality"])
    for r in rows:
        if r["StopType"] in ("BCT", "BCS"):
            w.writerow(["bus", "", r["Easting"], r["Northing"], ""]); bus += 1
        elif r["StopType"] == "TMU":
            nm = re.sub(r"\s*\((Manchester )?Metrolink\)|\s*Metrolink Stop|\s*\(.*?\)$", "", r["CommonName"]).strip()
            stops.setdefault(nm, []).append((float(r["Easting"]), float(r["Northing"]), r["LocalityName"]))
    for nm, v in sorted(stops.items()):
        w.writerow(["tram", nm, round(sum(x[0] for x in v) / len(v)), round(sum(x[1] for x in v) / len(v)), v[0][2]])
print("bus stops", bus, "tram stops", len(stops), list(stops)[:12])

# Motorway junctions: each exit node carries its junction number; the motorway comes from the carriageway the node is
# on (mways.json: Overpass 'way[highway=motorway][ref]; out body'). Exits with the same motorway and number are joined.
node_road = {}
for wy in json.load(open(os.path.join(SRC, "mways.json")))["elements"]:
    for nd in wy["nodes"]:
        node_road.setdefault(nd, wy["tags"]["ref"].split(";")[0])
mj = collections.defaultdict(list)
for el in json.load(open(os.path.join(SRC, "signals.json")))["elements"]:
    t = el.get("tags", {})
    if t.get("highway") == "motorway_junction" and re.match(r"^\d+[A-Z]?$", t.get("ref", "")) and el["id"] in node_road:
        e, n = T.transform(el["lon"], el["lat"])
        if inside(e, n):
            mj[(node_road[el["id"]], t["ref"])].append((e, n, t.get("name", "")))
with open(os.path.join(OUT, "gm_motorway_junctions.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["motorway", "junction", "name", "e", "n", "exits"])
    for (road, ref), v in sorted(mj.items(), key=lambda kv: (kv[0][0], int(re.match(r"\d+", kv[0][1]).group()))):
        ce, cn = sum(x[0] for x in v) / len(v), sum(x[1] for x in v) / len(v)
        w.writerow([road, ref, next((x[2] for x in v if x[2]), ""), round(ce), round(cn), len(v)])
print("motorway junctions", len(mj))
