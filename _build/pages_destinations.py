"""Destination guides from OpenStreetMap and NaPTAN: Metrolink stops, shopping centres and retail parks, business and
industrial estates, venues, parks, car parks and named roundabouts.

Measured like the other place guides (collisions within 500 m, streets within 400 m, traffic counts within 1 km; named
roundabouts use 250 m), plus one thing no earlier page has: the road features mapped within 500 m. Traffic signals,
signal and zebra crossings, mini roundabouts, speed humps, road narrowings and bus stops. A place needs 15 recorded
collisions and 8 named streets (roundabouts: 8 collisions) to get a page, and is skipped when another guide already
sits within 300 m. Supermarkets are not given pages: branch names repeat and say nothing about the place.

Data: (c) OpenStreetMap contributors (Open Database Licence); NaPTAN, Department for Transport (OGL v3.0).
"""
import csv, os, re, math, collections, statistics
from hub_shell import *
import pages_road_data as RD
import pages_road_sections as RS
import pages_sectors as PS
import pages_driving_to as DTO

N, F, SIDE = RD.N, RD.F, RD.SIDE
SRC = PS.SRC + [("OpenStreetMap: road features and places, © OpenStreetMap contributors", "https://www.openstreetmap.org/copyright"),
                ("Department for Transport: National Public Transport Access Nodes (NaPTAN)", "https://www.data.gov.uk/dataset/ff93ffc1-6656-47d8-9155-85ea0b8f2251/national-public-transport-access-nodes-naptan")]
_ord, slugify = DTO._ord, DTO.slugify
FEATS = [("signals", "Traffic signal points"), ("crossing_signals", "Signal-controlled crossings"), ("crossing_zebra", "Zebra crossings"), ("mini_roundabout", "Mini roundabouts"),
         ("hump", "Speed humps, cushions and tables"), ("narrowing", "Road narrowings and islands"), ("speed_camera", "Speed cameras"), ("motorway_junction", "Motorway junction exits"), ("bus", "Bus stops")]
# kind -> (group heading, label, plural, main text, second text)
KINDS = collections.OrderedDict([
    ("tram", ("Metrolink stops", "Metrolink stop", "Metrolink stops",
              "Trams cannot steer round you and cannot stop quickly. Where the track runs in the road, never stop on it, do not follow a tram into a tram-only lane, and cross the rails as close to a right angle as you can: they are slippery when wet, above all for anyone on two wheels. Diamond-shaped signs and white-light signals are for tram drivers only.",
              "Around a stop, expect people to cross from the platform as soon as the doors open. Highway Code rules 300 to 307 cover driving near trams, and examiners in Greater Manchester expect you to know them.")),
    ("retail", ("Shopping centres and retail parks", "shopping destination", "shopping centres and retail parks",
                "Retail park roads are where low-speed skills are tested for real: mini roundabouts with little room, drivers hunting for a space instead of watching the road, trolleys, and children walking between parked cars. Keep to a crawl inside the car park and expect a car to reverse out of any bay.",
                "A quiet corner of a large car park is also the best place to practise bay parking, which is one of the manoeuvres you can be asked for on the driving test. Ask whoever runs the car park first if you are practising privately.")),
    ("work", ("Business parks and industrial estates", "business or industrial estate", "business parks and industrial estates",
              "Estate roads carry lorries and vans at all hours. A long vehicle turning left may first swing right, and one turning out of a yard may need both lanes: hold back and let it finish. Never sit alongside a lorry at a junction, where the driver cannot see you.",
              "If you work here, lessons can start or end at the gate before or after a shift. Wide, quiet estate roads at the weekend are also good for first lessons in clutch control and turning in the road.")),
    ("venue", ("Stadiums, theatres, cinemas and museums", "venue", "venues",
               "Roads around a venue change completely when an event starts or ends. Expect road closures, stewards, coaches stopping where they should not, and large crowds stepping off the pavement. If you can, drive it first on a quiet day so the layout is familiar.",
               "Evening events mean driving and parking in the dark. Book at least one lesson after dark before your test so that judging speed and distance at night is not new.")),
    ("park", ("Parks", "park", "parks",
              "Roads beside a park mean children, dogs, runners and cyclists, often appearing from a gate or a path with no warning. Ice cream vans hide children: pass slowly and be ready to stop. Park entrances and car parks usually have a 5 or 10 mph limit and tight turns.",
              "Streets around a park fill with parked cars on a sunny weekend, which narrows the road to one lane. That makes them good practice for meeting traffic: who gives way, and where you can pull in.")),
    ("carpark", ("Car parks and park and ride", "car park", "car parks",
                 "A car park is a slow-speed test of everything: tight turns, ramps, pedestrians between cars, and bays that need the car straight and inside the lines. Drive at walking pace, follow the arrows even when the car park is empty, and use reverse bay parking when you can, because driving out forwards gives you a far better view.",
                 "Pulling up on the right and the two kinds of bay parking are manoeuvres on the driving test. Your instructor will teach a reference-point method that works in any car park, not just one.")),
    ("roundabout", ("Named roundabouts and interchanges", "roundabout or interchange", "named roundabouts",
                    "On the approach: mirrors, signal, position, speed, look. Read the sign and pick your lane early. As a rule, use the left lane to turn left or go ahead and the right lane to turn right, unless signs or markings say otherwise, and signal left as you pass the exit before yours.",
                    "At the line, give way to traffic from the right, but keep moving if it is clear. Check the car in front has actually gone before you go: a driver who looks right and assumes is the classic roundabout bump. Highway Code rules 184 to 190 cover roundabouts.")),
    ("mjunction", ("Motorway junctions", "motorway junction", "motorway junctions",
                   "Joining: use the slip road to build speed to match the traffic in the left-hand lane, check your mirrors and blind spot, and merge into a gap without forcing anyone to brake. Do not stop at the end of a slip road unless there is no gap at all. Leaving: move to the left-hand lane in good time, signal at the 300-yard countdown marker, and do your slowing down on the slip road, not the motorway. Highway Code rules 259 and 270 to 272 cover joining and leaving.",
                   "Check your speedometer on the exit slip road: after a long spell at 70 mph, 40 feels like walking pace. Learner drivers may use a motorway only with an approved driving instructor in a car fitted with dual controls, so this is a lesson to ask for once your dual carriageway driving is solid, or to book as a refresher after you pass.")),
])
NAME_OK = {"retail": r"Retail|Shopping|Centre|Precinct|Arcade|Outlet|Arndale|Market|Square|Quays|Exchange|Middlebrook|Park$|Rock|Gate|Village",
           "work": r"Industrial|Trading|Business|Distribution|Trade|Commerce|Enterprise|Estate|Logistics|Technology|Science|Park$|Point$",
           "park": r"Park$|Recreation Ground$|Country Park|Common$|Playing Fields$",
           "carpark": r"Car Park|Park and Ride|Park & Ride|Multi",
           "roundabout": r"Roundabout|Interchange|Circle|Island|Junction|Circus|Corner|Gyratory"}
NAME_BAD = r"Tesco|Asda|Aldi|Lidl|Morrisons|Sainsbury|Esso|Shell|Nissan|Staff|Private|Drop Off|Permit|Residents|Customer|Hotel|Medical|Surgery|Church|Mosque|School|Garden Centre|Nursery|Service Station|Caravans|Autoz|Car Centre|Society|Club|Players|Band Stand|Amphitheatre|Pocket|\d{3,}"
VENUE = {"stadium", "cinema", "theatre", "museum"}


def _features():
    I = RD.HERE
    grid = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(I, "gm_osm_features.csv"))):
        grid[(int(r["e"]) // 500, int(r["n"]) // 500)].append((int(r["e"]), int(r["n"]), r["kind"]))
    stops = []
    for r in csv.DictReader(open(os.path.join(I, "gm_stops.csv"), encoding="utf-8")):
        if r["kind"] == "bus":
            grid[(int(r["e"]) // 500, int(r["n"]) // 500)].append((int(r["e"]), int(r["n"]), "bus"))
        else:
            stops.append(r)

    def count(e, n, rad=500):
        c = collections.Counter()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for x, y, k in grid.get((int(e) // 500 + dx, int(n) // 500 + dy), ()):
                    if math.hypot(x - e, y - n) <= rad:
                        c[k] += 1
        return c
    return count, stops


def _load(taken_xy):
    rows, measure = DTO._measurer()
    count, stops = _features()
    cands = [("tram", re.sub(r" Station$", "", s["name"]).replace("o'th'barn", "o' th' Barn"), F(s["e"]), F(s["n"])) for s in stops]
    raw = list(csv.DictReader(open(os.path.join(RD.HERE, "gm_osm_places.csv"), encoding="utf-8")))
    order = {"retail": 1, "venue": 2, "work": 3, "park": 4, "roundabout": 6}      # car parks were tried and dropped: names like "Car Park 3" say nothing
    rb = collections.defaultdict(list)
    for r in raw:
        k = {"industrial": "work", "parking": "carpark", "sports_centre": "venue"}.get(r["kind"], "venue" if r["kind"] in VENUE else r["kind"])
        nm = re.sub(r"\s+", " ", r["name"]).strip().replace("Centrre", "Centre")
        if k not in order or re.search(NAME_BAD, nm) or len(nm) < 5 or len(nm) > 48 or not re.match(r"^[A-Za-z0-9 .,'&()\-]+$", nm):
            continue
        if r["kind"] == "sports_centre" and not re.search(r"Leisure Centre|Sports Centre|Arena|Sports Village|Stadium|Baths|Pool|Velodrome|Aquatics", nm):
            continue
        if k in NAME_OK and not re.search(NAME_OK[k], nm):
            continue
        if k in ("park", "work", "retail") and r["osm_type"] == "node":
            continue
        if k == "roundabout":
            rb[nm].append((F(r["e"]), F(r["n"])))
        else:
            cands.append((k, nm, F(r["e"]), F(r["n"])))
    for nm, v in rb.items():                            # a roundabout is drawn as several pieces: join those within 300 m
        groups = []
        for x, y in v:
            for g in groups:
                if math.hypot(g[0][0] - x, g[0][1] - y) <= 300:
                    g.append((x, y)); break
            else:
                groups.append([(x, y)])
        cands += [("roundabout", nm, sum(x for x, _ in g) / len(g), sum(y for _, y in g) / len(g)) for g in groups]
    cands.sort(key=lambda c: (0 if c[0] == "tram" else order[c[0]], c[1]))
    for r in csv.DictReader(open(os.path.join(RD.HERE, "gm_motorway_junctions.csv"), encoding="utf-8")):
        if not (r["motorway"] == "M66" and int(re.match(r"\d+", r["junction"]).group()) > 4):     # a mis-tagged exit
            cands.append(("mjunction", f"{r['motorway']} Junction {r['junction']}", F(r["e"]), F(r["n"])))
    out, used = [], list(taken_xy)
    for k, nm, e, n in cands:
        if (k != "mjunction" and any(math.hypot(x - e, y - n) <= (150 if k == "roundabout" else 300) for x, y in used)) or any(o["norm"] == re.sub(r"^the ", "", nm.lower()) and o["kind"] == k and math.hypot(o["e"] - e, o["n"] - n) <= 1500 for o in out):
            continue
        p = measure(nm, k, KINDS[k][1], KINDS[k][0], e, n, "", "", 250 if k == "roundabout" else 500)
        if p["council"] == "Greater Manchester" or not p["dist"]:
            continue
        ok = len(p["cols"]) >= 10 if k == "mjunction" else (len(p["cols"]) >= 8 and len(p["streets"]) >= 3) if k == "roundabout" else (len(p["cols"]) >= (25 if k == "park" else 15) and len(p["streets"]) >= 8)
        if not ok:
            continue
        p["feat"] = count(e, n)
        out.append(p)
        if k != "mjunction":
            used.append((e, n))
    seen = collections.Counter((p["kind"] == "tram", p["slug"]) for p in out)
    for p in out:
        if seen[(p["kind"] == "tram", p["slug"])] > 1:
            p["slug"] += "-" + slugify(p["council"])
    seen = collections.Counter((p["kind"] == "tram", p["slug"]) for p in out)
    for p in out:
        if seen[(p["kind"] == "tram", p["slug"])] > 1:
            p["slug"] += "-" + slugify(p["dist"])
    keep, got = [], set()
    for p in out:                                       # still the same name in the same district: one page is enough
        if path_of(p) not in got:
            got.add(path_of(p)); keep.append(p)
    return keep


def path_of(p):
    return {"tram": f"places/driving-lessons-near-{p['slug']}-metrolink-stop.html", "roundabout": f"junctions/{p['slug']}.html", "mjunction": f"junctions/{p['slug']}.html"}.get(p["kind"], f"places/driving-to-{p['slug']}.html")


def _feature_advice(ft):
    out = []
    if ft["crossing_signals"] >= 8:
        out.append(("Signal crossings", f"There are {ft['crossing_signals']} signal-controlled crossings mapped within 500 metres. At a pelican crossing a flashing amber light means give way to anyone still on the crossing; puffin and toucan crossings have no flashing phase. Never wave people across."))
    if ft["crossing_zebra"] >= 2:
        out.append(("Zebra crossings", f"{ft['crossing_zebra']} zebra crossings are mapped nearby. Highway Code Rule 195 says you must give way when someone has moved onto the crossing, and should give way to people waiting to cross. Scan both pavements as you approach."))
    if ft["mini_roundabout"] >= 2:
        out.append(("Mini roundabouts", f"{ft['mini_roundabout']} mini roundabouts are mapped within 500 metres. Treat them like any roundabout: give way to the right and pass round the white centre marking unless your vehicle is too large to do so. Signals are hard to time on something this small, so watch the other driver's wheels and position."))
    if ft["hump"] >= 10:
        out.append(("Speed humps", f"{ft['hump']} speed humps, cushions and raised tables are mapped nearby, which points to streets calmed to 20 mph. Hold a steady low speed instead of racing between them and braking: examiners mark planning, and so do your passengers."))
    if ft["signals"] >= 15:
        out.append(("Traffic lights", f"With {ft['signals']} traffic signal points mapped within 500 metres, expect to stop and start often. Look beyond the first set to the next, choose your lane from the road markings early, and do not enter a yellow box unless your exit is clear."))
    if ft["bus"] >= 12:
        out.append(("Buses", f"{ft['bus']} bus stops within 500 metres means buses pulling in and out constantly. Highway Code Rule 223 asks you to give priority to a bus signalling to pull out when you can do so safely, and to look for people stepping out from behind it."))
    return out


def place_page(p, places, med, sector_paths, district_codes, road_pages, ward_paths):
    f = PS._facts(p)
    k, nm, boro, ft = p["kind"], p["name"], p["council"], p["feat"]
    path = path_of(p)
    rb = k == "roundabout"
    rng = "250 metres" if rb else "500 metres"
    full = f"{nm} Metrolink stop" if k == "tram" else nm
    heading = {"tram": f"Driving lessons near {full}", "roundabout": f"{nm}: roads, traffic and collisions", "mjunction": f"{nm}: joining, leaving and the roads around it"}.get(k, f"Driving to {nm}")
    yrs = sorted(f["cy"])
    centres = sorted(((RS.MILES((p["e"], p["n"]), (x["e"], x["n"])), c, x["name"]) for c, x in RS.CENTRES.items()))[:3]
    hoods = sorted(((RS.MILES((p["e"], p["n"]), (h["e"], h["n"])), c, h["name"]) for c, h in RS.HOODS.items()))[:4]
    same = sorted((o for o in places if o["kind"] == k), key=lambda o: -len(o["cols"]))
    rank = same.index(p) + 1
    near_same = sorted((o for o in same if o is not p), key=lambda o: math.hypot(o["e"] - p["e"], o["n"] - p["n"]))[:5]
    near_any = sorted((o for o in places if o is not p and o["kind"] != k), key=lambda o: math.hypot(o["e"] - p["e"], o["n"] - p["n"]))[:4]
    rl = lambda r: f'<a href="../{road_pages[r]}">{r}</a>' if r in road_pages else r
    rd_rows = "".join(f"<tr><td><b>{rl(r)}</b></td><td>{v}</td><td>{100 * v / f['n']:.0f}%</td></tr>" for r, v in f["roads"].most_common(5))
    band_rows = "".join(f"<tr><td><b>{b}</b></td><td>{v}</td><td>{100 * v / f['hours']:.0f}%</td></tr>" for (b, _, _), v in zip(PS.BANDS, f["band"])) if f["hours"] else ""
    lim_rows = "".join(f"<tr><td><b>{l} mph</b></td><td>{v}</td><td>{100 * v / sum(f['limits'].values()):.0f}%</td></tr>" for l, v in sorted(f["limits"].items(), key=lambda x: int(x[0])))
    pt_rows = "".join(f"<tr><td><b>{(lambda t: f'<a href=\"../{RS.PID_PATH[r['count_point_id']]}\">{t}</a>' if r['count_point_id'] in RS.PID_PATH else t)(r['road_name'] + ': ' + RD._link(r))}</b></td><td>{N(F(r['all_motor_vehicles']))}</td></tr>" for r in p["pts"])
    ward_rows = "".join(f"<tr><td><b>{f'<a href=\"../{ward_paths[w]}\">{w[1]}</a>' if w in ward_paths else w[1]}</b></td><td>{w[0]}</td><td>{v}</td></tr>" for w, v in p["wards"].most_common(3) if v >= 2)
    ft_rows = "".join(f"<tr><td><b>{lab}</b></td><td>{ft[key]}</td><td>{med[k][key]:g}</td></tr>" for key, lab in FEATS if ft[key] or med[k][key])
    base = os.path.dirname(path)
    rel = lambda o: os.path.relpath(path_of(o), base)
    cmp_rows = "".join(f"<tr><td><b>{o['name'] if o is p else '<a href=' + chr(34) + rel(o) + chr(34) + '>' + o['name'] + '</a>'}</b></td><td>{RS.MILES((p['e'], p['n']), (o['e'], o['n'])):.1f} mi</td><td>{len(o['cols'])}</td><td>{o['feat']['signals']}</td><td>{o['feat']['crossing_signals'] + o['feat']['crossing_zebra']}</td></tr>" for o in [p] + near_same)
    advice = _feature_advice(ft)[:3] + PS._advice(f"the roads around {full}", f)[:3]
    dist_link = f'<a href="../postcodes/{p["dist"].lower()}.html">{p["dist"]}</a>' if p["dist"] in district_codes else p["dist"]
    where_link = (f'<a href="../{sector_paths[p["sector"]]}">{p["sector"]}</a>' if p["sector"] in sector_paths else p["sector"]) if p["sector"] else ""
    _, label, plural, main, extra = KINDS[k]
    tot_ft = sum(ft[key] for key, _ in FEATS if key != "bus")
    busiest = max(((ft[key], lab.lower()) for key, lab in FEATS if key != "bus"), default=(0, ""))
    stand = f"Of the {len(same)} {plural} with a guide here, {full} has the {'most' if rank == 1 else 'fewest' if rank == len(same) else _ord(rank) + ' most'} recorded collisions within {rng}." if len(same) > 1 else ""
    top = f["roads"].most_common(1)[0] if f["roads"] else None
    lead2 = (f"The {top[0]} accounts for {top[1]} of the {f['n']} collisions recorded within {rng}." if top and top[1] >= 0.3 * f["n"] else f"{f['n']} injury collisions were recorded within {rng} in five years, spread across the surrounding streets.")
    body = f"""<p class="lead">{nm if k == 'tram' else full} is {'an' if label[0] in 'aeiou' else 'a'} {label} in {boro}, in the {dist_link} postcode district{f' (sector {where_link})' if where_link else ''}. {lead2} This guide covers the roads around it and the road features you will meet on the way.</p>
<h2>{heading}</h2>
<p>{main}</p>
<p>{extra}</p>
<h2>Road features within 500 metres</h2>
<p>OpenStreetMap and the national stop register show {tot_ft} mapped road feature{'' if tot_ft == 1 else 's'} and {ft['bus']} bus stops within 500 metres of {full}{f', most of them {busiest[1]}' if busiest[0] > tot_ft / 2 and tot_ft else ''}. The last column is the typical figure for the {len(same)} {plural} with a guide here.</p>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Feature</th><th>Here</th><th>Typical</th></tr></thead><tbody>{ft_rows}</tbody></table></div>
<p style="font-size:.9em">Mapped by volunteers, so a feature may be missing or out of date. Always drive to the signs and markings in front of you.</p>
{f"""<h2>Streets within 400 metres</h2>
<p>Ordnance Survey lists {len(p['streets'])} named streets within 400 metres of {full}{', including:' if len(p['streets']) > 30 else ':'}</p>
<p style="columns:2;column-gap:2em;font-size:.95em">{"<br>".join(p['streets'][:30])}</p>""" if p['streets'] else ''}
{f'<h2>How busy the nearby roads are</h2><p>Department for Transport traffic counts within one kilometre, most recent year:</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Section</th><th>Vehicles a day</th></tr></thead><tbody>{pt_rows}</tbody></table></div>' if pt_rows else ''}
<h2>Reported collisions within {rng}, {yrs[0]} to {yrs[-1]}</h2>
<p>Police recorded <b>{f['n']}</b> injury collisions within {rng} of {full} in these years, {f['serious']} of them involving a death or serious injury. {f['dark']:.0f}% were in darkness, {f['wet']:.0f}% on a wet or damp road and {f['weekend']:.0f}% at a weekend. {stand} Busy places record more collisions because more people pass through, so read this as where to take care, not as a rating of the place.</p>
{PS._bars(yrs, [f['cy'][y] for y in yrs], f"Reported injury collisions within {rng} of {full} by year", f"Reported injury collisions within {rng} of {full} by year. Source: Department for Transport road safety data.")}
{f'<h3>Which roads</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Road</th><th>Reported collisions</th><th>Share</th></tr></thead><tbody>{rd_rows}</tbody></table></div>' if rd_rows else ''}
{f'<h3>Which wards</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Ward</th><th>Council</th><th>Collisions</th></tr></thead><tbody>{ward_rows}</tbody></table></div>' if ward_rows else ''}
{f'<h3>Time of day</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Time</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{band_rows}</tbody></table></div>' if band_rows and f['n'] >= 15 else ''}
{f'<h3>Speed limits</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{lim_rows}</tbody></table></div>' if lim_rows else ''}
<h2>What this means for a learner</h2>
{"".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice) or '<p>Nothing in the figures marks these roads out. Plan ahead, keep a safe gap and read every sign.</p>'}
{f'<h2>Compared with the nearest {plural}</h2><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Place</th><th>Distance</th><th>Collisions within {rng}</th><th>Signals within 500 m</th><th>Crossings within 500 m</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>' if near_same else ''}
<h2>Nearest driving test centres</h2>
<ul>{"".join(f'<li><a href="../test-routes/{c}-driving-test-routes.html">{x}</a>: about {d:.1f} miles in a straight line</li>' for d, c, x in centres)}</ul>
<h2>Lessons near {full}</h2>
<p>We pick up from {'the stop' if k == 'tram' else 'any address nearby'}, for manual and automatic lessons at £35 an hour. Each skill you cover is marked in your free DriveSQ Student Portal.</p>
<div class="hero__badges">{f'<a class="chip chip--red" href="../postcodes/{p["dist"].lower()}.html">Driving lessons in {p["dist"]}</a>' if p['dist'] in district_codes else ''}{"".join(f'<a class="chip" href="../driving-lessons/{c}.html">{h}</a>' for _, c, h in hoods)}{'<a class="chip" href="../knowledge/driving-with-trams-metrolink.html">Driving with trams</a>' if k == 'tram' else ''}{'<a class="chip" href="../research/greater-manchester-junction-collisions.html">Junction data</a>' if rb else ''}{'<a class="chip" href="../knowledge/m60-ring-road-guide.html">M60 ring road guide</a><a class="chip" href="../knowledge/smart-motorways-m60-m62.html">Smart motorways</a>' if k == 'mjunction' else ''}</div>
{'<h3>Other guides nearby</h3><div class="hero__badges">' + "".join(f'<a class="chip" href="{rel(o)}">{o["name"] + (" Metrolink stop" if o["kind"] == "tram" else "")}</a>' for o in near_any) + '</div>' if near_any else ''}
<p class="mt-2"><a href="../destinations.html">All destination guides →</a></p>"""
    faqs = [(f"What road features are near {full}?", f"Within 500 metres there are {ft['signals']} mapped traffic signal points, {ft['crossing_signals'] + ft['crossing_zebra']} signal or zebra crossings, {ft['mini_roundabout']} mini roundabouts, {ft['hump']} speed humps or tables and {ft['bus']} bus stops."),
            (f"Where are collisions recorded near {full}?", f"Police recorded {f['n']} injury collisions within {rng} between {yrs[0]} and {yrs[-1]}." + (f" The road with the most was the {top[0]}." if top else "")),
            (f"Which driving test centre is nearest to {full}?", f"{centres[0][2]}, about {centres[0][0]:.1f} miles away in a straight line, then {centres[1][2]}."),
            ((f"Can a learner driver use {nm}?", "Only with an approved driving instructor in a car fitted with dual controls. Learners cannot drive on a motorway with family or friends.") if k == "mjunction" else
             (f"Can a driving lesson start near {full}?", "Yes. We pick up from any address nearby, at £35 an hour for manual or automatic."))]
    stats = [(str(f["n"]), f"reported collisions within {rng}"), (str(ft["signals"]), "signal points within 500 m"), (str(ft["crossing_signals"] + ft["crossing_zebra"]), "crossings within 500 m"), ("£35", "per hour")]
    keys = [f"{full} is in {boro} ({p['dist']}).", f"{f['n']} reported collisions within {rng} in five years.", f"{tot_ft} mapped road features within 500 metres.", f"Nearest test centre: {centres[0][2]}."] + [t for t, _ in advice[:1]]
    desc = {"tram": f"Driving lessons near {full}, {boro}, from £35 an hour. The roads around the stop: signals, crossings, traffic counts and where collisions happen.",
            "mjunction": f"{nm}, {boro}: the roads that meet there, traffic counts, collisions recorded within 500 metres, how to join and leave safely, and motorway lessons.",
            "roundabout": f"{nm}, {boro}: collisions recorded within 250 metres, the roads that meet there, nearby signals and crossings, the roundabout rules, and lessons from £35 an hour."}.get(
        k, f"Driving to {nm}, {boro}: the roads around it, signals and crossings nearby, traffic counts, where collisions happen, and driving lessons from £35 an hour.")
    cands = {"tram": [f"Driving Lessons near {nm} Metrolink Stop: Roads and Trams", f"Driving Lessons near {nm} Metrolink Stop"],
             "mjunction": [f"{nm} ({boro}): Roads, Traffic and Collisions", f"{nm}: Roads, Traffic and Collisions"],
             "roundabout": [f"{nm}, {boro}: Roundabout Guide and Data", f"{nm}, {boro}: Roundabout Guide", f"{nm}: Roundabout Guide"]}.get(k, [f"Driving to {nm}, {boro}: Roads and Parking" if k in ("retail", "carpark") else f"Driving to {nm}, {boro}: Road Guide", f"Driving to {nm}, {boro}", f"Driving to {nm}"])
    title = next((t for t in cands if len(t) <= 62), cands[-1])
    return path, shell(path, title, KINDS[k][0], [("Destination guides", "destinations.html"), (full, path)], f"{heading}.", desc, stats, keys, body, faqs, SRC,
                       [("driving-lessons-manchester.html", "Manchester", "Driving lessons in Manchester", "Prices, every area and the learner planner."),
                        ("research/greater-manchester-junction-collisions.html", "Research", "Junction collisions", "Where and how they happen."),
                        ("driving-quiz.html", "Quiz", "Driving quizzes by topic", "A question, the answer and the rule.")],
                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


def all_pages(sector_index, district_codes, road_index, ward_index, taken_xy):
    sector_paths = {s: p for p, s, _ in sector_index}
    road_pages = {r: p for p, r, _ in road_index}
    ward_paths = {(council, ward): p for p, ward, council in ward_index}
    places = _load(taken_xy)
    paths = [path_of(p) for p in places]
    assert len(set(paths)) == len(paths), [x for x, c in collections.Counter(paths).items() if c > 1]
    med = {k: {key: statistics.median([o["feat"][key] for o in places if o["kind"] == k] or [0]) for key, _ in FEATS} for k in KINDS}
    out = dict(place_page(p, places, med, sector_paths, district_codes, road_pages, ward_paths) for p in places)
    groups = collections.OrderedDict((k, sorted((p for p in places if p["kind"] == k), key=lambda p: p["name"])) for k in KINDS)
    body = f"""<p class="lead">{len(places)} guides to the roads around Greater Manchester's Metrolink stops, shopping centres, retail parks, business parks, venues, parks, named roundabouts and motorway junctions. Each lists the signals, crossings, mini roundabouts and speed humps mapped nearby, with traffic counts and collision records.</p>
{"".join(f'<h2>{KINDS[k][0]} ({len(ps)})</h2><div class="hero__badges">' + "".join(f'<a class="chip" href="{path_of(p)}">{p["name"]}</a>' for p in ps) + '</div>' for k, ps in groups.items() if ps)}
<h2>How these are measured</h2>
<p>Road features come from OpenStreetMap and bus and tram stops from the Department for Transport's national stop register, counted within 500 metres. Collisions are police-reported injury collisions from 2021 to 2025 in Department for Transport road safety data, within 500 metres (250 metres for a roundabout). Streets are from Ordnance Survey Open Names. A place needs at least 15 recorded collisions and 8 named streets to get a guide, and is left out when another guide already covers the same spot.</p>
<p><a href="places.html">Railway and bus stations →</a> · <a href="driving-to.html">Hospitals, colleges and test centres →</a> · <a href="schools.html">Schools →</a></p>"""
    faqs = [("Why is a place missing?", "Either too few collisions were recorded around it to say anything specific, or another guide already covers the same spot within 300 metres."),
            ("How accurate are the road features?", "They are mapped by OpenStreetMap volunteers and are generally good in Greater Manchester, but a feature can be missing or out of date. Always drive to the signs and markings in front of you.")]
    out["destinations.html"] = shell("destinations.html", "Destination Road Guides: Greater Manchester", "Places", [("Destination guides", "destinations.html")], "Destination road guides for Greater Manchester.",
                                     f"{len(places)} road guides for Greater Manchester Metrolink stops, shopping centres, retail parks, business parks, venues, parks and roundabouts, with signals, crossings and collision data.",
                                     [(str(len(places)), "guides"), (str(sum(1 for ps in groups.values() if ps)), "kinds of place"), ("500 m", "range"), ("£35", "per hour")],
                                     [f"{len(places)} guides, each measured from the place's own position.", "Road features from OpenStreetMap; stops from the national register."], body, faqs, SRC,
                                     [("places.html", "Places", "Station guides", "Railway and bus stations."), ("driving-to.html", "Places", "Driving-to guides", "Hospitals, colleges, test centres."), ("neighbourhoods.html", "Local", "Local road guides", "Suburbs and villages.")],
                                     side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)
    return out, [(path_of(p), p["name"], p["kind"]) for p in places]
