"""Driving-to guides: hospitals, colleges, universities, airports and the roads around each driving test centre.

Measured the same way as the station guides (pages_landmarks): streets within 400 m (OS Open Names), reported collisions
within 500 m (DfT road safety data, 2021 to 2025; one mile for test centres) and traffic counts within 1 km (DfT road
traffic statistics). A place only gets a page when it EARNS one. These sit beside the nhs/ and students/ pages, which
are about lessons for staff and students; these are about the roads, and each links to the other where both exist.
"""
import csv, os, re, math, collections, glob
from hub_shell import *
import pages_road_data as RD
import pages_road_sections as RS
import pages_sectors as PS
import pages_landmarks as LM

HERE, N, F, SIDE = RD.HERE, RD.N, RD.F, RD.SIDE
SRC = PS.SRC
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = {"Hospital": ("hospital", "hospital", "Hospitals"), "Further Education": ("college", "college", "Colleges and universities"),
         "Higher or University Education": ("college", "university site", "Colleges and universities"), "Further Education,Higher or University Education": ("college", "college", "Colleges and universities"),
         "Airport": ("airport", "airport", "Airports")}
CENTRE_TEXT = ("Every driving test at this centre starts and ends on these roads, whatever route the examiner picks. The first and last few minutes are where nerves are highest, so knowing the speed limits, the busy junctions and where people cross near the centre takes pressure off the rest of the drive.",
               "We do not publish or teach fixed test routes: they change, and learning one by heart does not make a safe driver. What helps is practising every type of road near the centre until none of it is new.")
slugify = LM.slugify
_ord = lambda n: f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _measurer():
    """(rows of OS names, measure(name, kind, label, group, e, n, council, district, radius in metres))."""
    rows = list(csv.DictReader(open(os.path.join(HERE, "gm_names.csv"), encoding="utf-8-sig")))
    roads = [(F(r["x"]), F(r["y"]), r["name"]) for r in rows if r["local_type"] == "Named Road"]
    cols = [c for c in csv.DictReader(open(os.path.join(HERE, "gm_collisions.csv"), encoding="utf-8-sig")) if c["location_easting_osgr"] not in ("", "NULL")]
    cxy = [(F(c["location_easting_osgr"]), F(c["location_northing_osgr"])) for c in cols]
    where = {r["key"]: r for r in csv.DictReader(open(os.path.join(HERE, "gm_point_sectors.csv"), encoding="utf-8"))}
    latest = {}
    for r in csv.DictReader(open(os.path.join(HERE, "gm_aadf.csv"), encoding="utf-8-sig")):
        if r["road_name"] not in ("U", "C") and (r["count_point_id"] not in latest or int(r["year"]) > int(latest[r["count_point_id"]]["year"])):
            latest[r["count_point_id"]] = r
    pts = [r for r in latest.values() if int(r["year"]) >= 2021]

    def measure(name, kind, label, group, e, n, council, dist, rad):
        near = [c for c, (x, y) in zip(cols, cxy) if abs(x - e) <= rad and abs(y - n) <= rad and math.hypot(x - e, y - n) <= rad]
        w = [where["c:" + c["collision_index"]] for c in near if "c:" + c["collision_index"] in where]
        secs = collections.Counter(x["sector"] for x in w if x["sector"])
        wards = collections.Counter((x["council"], x["ward"]) for x in w if x["ward"])
        cn = collections.Counter(x["council"] for x in w if x["council"])
        return dict(name=name, norm=re.sub(r"^the ", "", name.lower()), slug=slugify(name), kind=kind, label=label, group=group, e=e, n=n, rad=rad, council=council or (cn.most_common(1)[0][0] if cn else "Greater Manchester"),
                    dist=(secs.most_common(1)[0][0].split()[0] if secs else dist), cols=near, sector=secs.most_common(1)[0][0] if secs else None, wards=wards,
                    streets=sorted({nm for x, y, nm in roads if abs(x - e) <= 400 and abs(y - n) <= 400 and math.hypot(x - e, y - n) <= 400}),
                    pts=sorted((p for p in pts if math.hypot(F(p["easting"]) - e, F(p["northing"]) - n) <= 1000), key=lambda p: -F(p["all_motor_vehicles"]))[:6])
    return rows, measure


def _load():
    rows, measure = _measurer()
    out = []
    for r in rows:
        k = KINDS.get(r["local_type"])
        if not k or not re.search(r"Hospital|Infirmary|College|University|Christie|Airport", r["name"]) or r["name"] in ("University of Bolton", "Manchester University"):
            continue                      # only names that say what the place is; two are old or duplicate names
        e, n = F(r["x"]), F(r["y"])
        norm = re.sub(r"^the ", "", r["name"].lower())
        if any(o["norm"] == norm or math.hypot(o["e"] - e, o["n"] - n) <= 300 for o in out):
            continue
        out.append(measure(r["name"], k[0], k[1], k[2], e, n, r["district"], r["postcode_district"], 500))
    for key, c in RS.CENTRES.items():
        p = measure(f"{c['name']} driving test centre", "centre", "driving test centre", "Driving test centres", c["e"], c["n"], "", c["pc"].split()[0], 1609)
        p["centre"] = key
        out.append(p)
    return out


def EARNS(p):
    """Fifteen recorded collisions in range and eight named streets within 400 m."""
    return len(p["cols"]) >= 15 and len(p["streets"]) >= 8


def _twin(p):
    """The existing lessons page for the same hospital or college, if there is one."""
    s = re.sub(r"^the-", "", p["slug"])
    for d in ("nhs", "students"):
        for f in glob.glob(os.path.join(ROOT, d, "*.html")):
            b = os.path.basename(f)[:-5]
            if b == s or b == p["slug"] or (len(b) > 9 and (b in s or s in b)):
                return f"{d}/{b}.html"
    return None


def path_of(p):
    return f"places/roads-around-{p['slug']}.html" if p["kind"] == "centre" else f"places/driving-to-{p['slug']}.html"


def place_page(p, others, sector_paths, district_codes, road_pages, ward_paths):
    f = PS._facts(p)
    path, nm, c = path_of(p), p["name"], p["kind"] == "centre"
    rng = "one mile" if c else "500 metres"
    yrs = sorted(f["cy"])
    centres = sorted(((RS.MILES((p["e"], p["n"]), (x["e"], x["n"])), k, x["name"]) for k, x in RS.CENTRES.items() if not (c and k == p["centre"])))[:3]
    hoods = sorted(((RS.MILES((p["e"], p["n"]), (h["e"], h["n"])), k, h["name"]) for k, h in RS.HOODS.items()))[:4]
    same = sorted((o for o in others if o["kind"] == p["kind"]), key=lambda o: -len(o["cols"]))
    rank = [o["slug"] for o in same].index(p["slug"]) + 1
    near = sorted((o for o in others if o["slug"] != p["slug"]), key=lambda o: math.hypot(o["e"] - p["e"], o["n"] - p["n"]))[:5]
    rd_rows = "".join(f"<tr><td><b>{f'<a href=\"../{road_pages[r]}\">{r}</a>' if r in road_pages else r}</b></td><td>{k}</td><td>{100 * k / f['n']:.0f}%</td></tr>" for r, k in f["roads"].most_common(8 if c else 5))
    band_rows = "".join(f"<tr><td><b>{b}</b></td><td>{v}</td><td>{100 * v / f['hours']:.0f}%</td></tr>" for (b, _, _), v in zip(PS.BANDS, f["band"])) if f["hours"] else ""
    lim_rows = "".join(f"<tr><td><b>{k} mph</b></td><td>{v}</td><td>{100 * v / sum(f['limits'].values()):.0f}%</td></tr>" for k, v in sorted(f["limits"].items(), key=lambda x: int(x[0])))
    pt_rows = "".join(f"<tr><td><b>{(lambda t: f'<a href=\"../{RS.PID_PATH[r['count_point_id']]}\">{t}</a>' if r['count_point_id'] in RS.PID_PATH else t)(r['road_name'] + ': ' + RD._link(r))}</b></td><td>{N(F(r['all_motor_vehicles']))}</td></tr>" for r in p["pts"])
    ward_rows = "".join(f"<tr><td><b>{f'<a href=\"../{ward_paths[k]}\">{k[1]}</a>' if k in ward_paths else k[1]}</b></td><td>{k[0]}</td><td>{v}</td></tr>" for k, v in p["wards"].most_common(6 if c else 3) if v >= 2)
    cmp_rows = "".join(f"<tr><td><b>{o['name'] if o is p else '<a href=' + chr(34) + os.path.basename(path_of(o)) + chr(34) + '>' + o['name'] + '</a>'}</b></td><td>{len(o['cols'])}</td><td>{len(o['streets'])}</td><td>{N(F(o['pts'][0]['all_motor_vehicles'])) if o['pts'] else 'no count point'}</td></tr>"
                       for o in (same if len(same) <= 12 else same[max(0, min(rank - 4, len(same) - 7)):max(0, min(rank - 4, len(same) - 7)) + 7]))
    advice = PS._advice(f"the roads around {nm}", f)
    dist_link = f'<a href="../postcodes/{p["dist"].lower()}.html">{p["dist"]}</a>' if p["dist"] in district_codes else p["dist"]
    where_link = (f'<a href="../{sector_paths[p["sector"]]}">{p["sector"]}</a>' if p["sector"] in sector_paths else p["sector"]) if p["sector"] else ""
    main, extra = CENTRE_TEXT if c else LM.TEXT[p["kind"]]
    twin = None if c else _twin(p)
    peak = max(zip(f["band"], PS.BANDS))[1][0].lower() if f["hours"] else ""
    plural = {"hospital": "hospitals", "college": "colleges and university sites", "airport": "airports", "centre": "test centres"}[p["kind"]]
    stand = (f"Of the {len(same)} {plural} measured in Greater Manchester, {nm} has the {'most' if rank == 1 else 'fewest' if rank == len(same) else _ord(rank) + ' most'} recorded collisions within {rng}." if len(same) > 1 else "")
    body = f"""<p class="lead">{nm} is in {p['council']}, in the {dist_link} postcode district{f' (sector {where_link})' if where_link else ''}. This guide covers the roads you use to reach it: the streets, how busy they are, and where and when collisions have been recorded within {rng}.</p>
<h2>{'The roads around ' + nm if c else 'Driving to ' + nm}</h2>
<p>{main}</p>
<p>{extra}</p>
{f'<p>{stand}</p>' if stand else ''}
<h2>Streets within 400 metres</h2>
<p>Ordnance Survey lists {len(p['streets'])} named streets within 400 metres of {nm}{', including:' if len(p['streets']) > 30 else ':'}</p>
<p style="columns:2;column-gap:2em;font-size:.95em">{"<br>".join(p['streets'][:30])}</p>
{f'<h2>How busy the nearby roads are</h2><p>Department for Transport traffic counts within one kilometre, most recent year:</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Section</th><th>Vehicles a day</th></tr></thead><tbody>{pt_rows}</tbody></table></div>' if pt_rows else ''}
<h2>Reported collisions within {rng}, {yrs[0]} to {yrs[-1]}</h2>
<p>Police recorded <b>{f['n']}</b> injury collisions within {rng} of {nm} in these years, {f['serious']} of them involving a death or serious injury. {f['dark']:.0f}% were in darkness, {f['wet']:.0f}% on a wet or damp road and {f['weekend']:.0f}% at a weekend. Busy places record more collisions simply because more people pass through, so read this as where to take care, not as a rating of the place.</p>
{PS._bars(yrs, [f['cy'][y] for y in yrs], f"Reported injury collisions within {rng} of {nm} by year", f"Reported injury collisions within {rng} of {nm} by year. Source: Department for Transport road safety data.")}
{f'<h3>Which roads</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Road</th><th>Reported collisions</th><th>Share</th></tr></thead><tbody>{rd_rows}</tbody></table></div>' if rd_rows else ''}
{f'<h3>Which wards</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Ward</th><th>Council</th><th>Collisions</th></tr></thead><tbody>{ward_rows}</tbody></table></div>' if ward_rows else ''}
{f'<h3>Time of day</h3><p>The largest share was in the {peak.split(",")[0]}.</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Time</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{band_rows}</tbody></table></div>' if band_rows else ''}
<h3>Speed limits</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{lim_rows}</tbody></table></div>
<h2>What the figures mean for a learner</h2>
{"".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice) or '<p>Nothing in the figures marks these roads out. Plan ahead, keep a safe gap and read every sign.</p>'}
{f'<h2>How it compares</h2><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>{p["group"]}</th><th>Collisions within {rng}</th><th>Streets within 400 m</th><th>Busiest counted road, vehicles a day</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>' if len(same) > 1 else ''}
<h2>{'Other test centres nearby' if c else 'Nearest driving test centres'}</h2>
<ul>{"".join(f'<li><a href="../test-routes/{k}-driving-test-routes.html">{x}</a>: about {d:.1f} miles in a straight line</li>' for d, k, x in centres)}</ul>
<h2>Lessons {'around' if c else 'near'} {nm}</h2>
<p>{'Lessons in the weeks before your test cover the roads around the centre at the times tests run.' if c else f'We pick up from {nm} or any address nearby.'} Manual and automatic lessons are £35 an hour, and your progress is tracked in your free DriveSQ Student Portal.</p>
<div class="hero__badges">{f'<a class="chip chip--red" href="../test-routes/{p["centre"]}-driving-test-routes.html">{nm}: test guide</a>' if c else ''}{f'<a class="chip chip--red" href="../{twin}">Lessons for {"staff" if twin.startswith("nhs") else "students"} at {nm}</a>' if twin else ''}{f'<a class="chip" href="../postcodes/{p["dist"].lower()}.html">Driving lessons in {p["dist"]}</a>' if p['dist'] in district_codes else ''}{"".join(f'<a class="chip" href="../driving-lessons/{k}.html">{h}</a>' for _, k, h in hoods)}</div>
{'<h3>Nearby guides</h3><div class="hero__badges">' + "".join(f'<a class="chip" href="{os.path.basename(path_of(o))}">{o["name"]}</a>' for o in near) + '</div>' if near else ''}
<p class="mt-2"><a href="../driving-to.html">All driving-to guides →</a> · <a href="../places.html">Stations →</a></p>"""
    busy = (f"The busiest counted road within a kilometre is the {p['pts'][0]['road_name']} ({RD._link(p['pts'][0])}), with about {N(F(p['pts'][0]['all_motor_vehicles']))} vehicles a day." if p["pts"] else f"There is no Department for Transport count point within a kilometre; {f['n']} injury collisions were recorded within {rng} in five years.")
    top_road = f["roads"].most_common(1)[0][0] if f["roads"] else None
    faqs = [(f"How busy are the roads {'around' if c else 'near'} {nm}?", busy),
            (f"Where are collisions recorded near {nm}?", f"Police recorded {f['n']} injury collisions within {rng} between {yrs[0]} and {yrs[-1]}." + (f" The road with the most was the {top_road}." if top_road else "") + (f" The largest share was in the {peak.split(',')[0]}." if peak else "")),
            ((f"Do you teach the test routes for {nm}?", "No. Routes change and are not published. We practise every type of road around the centre so nothing on the day is new.") if c else
             (f"Can a driving lesson start or end at {nm}?", f"Yes. Lessons can start or end at {nm} or any address nearby, at £35 an hour for manual or automatic."))]
    stats = [(str(len(p["streets"])), "streets within 400 m"), (str(f["n"]), f"reported collisions within {rng}"), (f"{centres[0][0]:.1f} mi", f"to {centres[0][2]} test centre"), ("£35", "per hour")]
    keys = [f"{nm} is in {p['council']} ({p['dist']}).", f"{f['n']} reported collisions within {rng} in five years."] + ([stand] if stand else []) + [t for t, _ in advice[:2]]
    desc = (f"The roads around {nm}: {len(p['streets'])} streets, traffic counts, where and when collisions happen within a mile, and lessons from £35 an hour." if c else
            f"Driving to {nm}, {p['council']}: the roads around it, traffic counts, where and when collisions happen, and driving lessons from £35 an hour.")
    title = f"Roads Around {nm.replace(' driving test centre', '')} Driving Test Centre" if c else next(t for t in (f"Driving to {nm}: Roads, Traffic and Collisions", f"Driving to {nm}: Road Guide", f"Driving to {nm}") if len(t) <= 62 or t == f"Driving to {nm}")
    return path, shell(path, title, p["group"], [("Driving-to guides", "driving-to.html"), (nm, path)], f"{'The roads around' if c else 'Driving to'} {nm}.", desc, stats, keys, body, faqs, SRC,
                       [("driving-lessons-manchester.html", "Manchester", "Driving lessons in Manchester", "Prices, every area and the learner planner."),
                        ("discounts.html", "Offers", "NHS and student discounts", "10 hours for £320."),
                        ("driving-quiz.html", "Quiz", "Driving quizzes by topic", "A question, the answer and the rule.")],
                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


def all_pages(sector_index, district_codes, road_index, ward_index):
    sector_paths = {s: p for p, s, _ in sector_index}
    road_pages = {r: p for p, r, _ in road_index}
    ward_paths = {(council, ward): p for p, ward, council in ward_index}
    places = [p for p in _load() if EARNS(p)]
    out = dict(place_page(p, places, sector_paths, district_codes, road_pages, ward_paths) for p in places)
    groups = collections.defaultdict(list)
    for p in sorted(places, key=lambda p: p["name"]):
        groups[p["group"]].append(p)
    rows = lambda ps: "".join(f"<tr><td><b><a href=\"{path_of(p)}\">{p['name']}</a></b></td><td>{p['council']}</td><td>{len(p['cols'])}</td><td>{len(p['streets'])}</td></tr>" for p in ps)
    body = f"""<p class="lead">{len(places)} measured guides to the roads around Greater Manchester's hospitals, colleges, universities, airports and driving test centres. Each one is built from the place's own map position, so no two share figures.</p>
{"".join(f'<h2>{g}</h2><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Place</th><th>Council</th><th>Reported collisions in range</th><th>Streets within 400 m</th></tr></thead><tbody>{rows(ps)}</tbody></table></div>' for g, ps in groups.items())}
<h2>How these are measured</h2>
<p>Streets are the named roads within 400 metres in Ordnance Survey Open Names. Collisions are police-reported injury collisions from 2021 to 2025 in Department for Transport road safety data, within 500 metres of the place, or one mile for a test centre. Traffic counts are the Department for Transport's count points within one kilometre. A place needs at least 15 recorded collisions and 8 named streets to get a guide.</p>
<p><a href="places.html">Railway and bus station guides →</a> · <a href="roads.html">Road guides →</a></p>"""
    faqs = [("Why do some hospitals and colleges have no guide?", "A guide is only written when there are at least 15 recorded collisions and 8 named streets around the place. Below that there is too little to say that is specific to it."),
            ("Does a high collision count mean a place is dangerous?", "No. Busy places record more collisions because more people pass through. The figures show where to take extra care.")]
    out["driving-to.html"] = shell("driving-to.html", "Driving-To Guides: Hospitals, Colleges, Airports, Test Centres", "Places", [("Driving-to guides", "driving-to.html")],
                                   "Driving-to guides for Greater Manchester.", f"{len(places)} measured guides to the roads around Greater Manchester's hospitals, colleges, universities, airports and driving test centres.",
                                   [(str(len(places)), "guides"), (str(len(groups)), "kinds of place"), ("500 m", "collision range"), ("£35", "per hour")],
                                   [f"{len(places)} guides, each measured from the place's own position.", "Sources: Ordnance Survey and the Department for Transport."], body, faqs, SRC,
                                   [("places.html", "Places", "Station guides", "Railway and bus stations."), ("roads.html", "Roads", "Road guides", "Every numbered road."), ("wards.html", "Wards", "Ward guides", "Road guides by council ward.")],
                                   side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)
    return out, [(path_of(p), p["name"], p["kind"], p["e"], p["n"]) for p in places]
