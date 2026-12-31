"""Stations: railway, bus and coach stations in Greater Manchester (hospitals and colleges already have pages under nhs/ and students/).

One page per place that has enough recorded data around it (see EARNS). Everything on a page is measured from the
place's own map position: streets within 400 m (OS Open Names), reported collisions within 500 m (DfT road safety
data, 2021 to 2025) and traffic counts within 1 km (DfT road traffic statistics).
"""
import csv, os, re, math, collections
from hub_shell import *
import pages_road_data as RD
import pages_road_sections as RS
import pages_sectors as PS

HERE, N, F, SIDE = RD.HERE, RD.N, RD.F, RD.SIDE
SRC = PS.SRC
KINDS = {  # local_type -> (key, label, plural heading, name filter)
    "Railway Station": ("station", "railway station", "Railway stations", None),
    "Bus Station": ("bus", "bus station", "Bus stations and interchanges", None),
    "Bus Station,Coach Station": ("bus", "bus station", "Bus stations and interchanges", None),
    "Coach Station": ("bus", "coach station", "Bus stations and interchanges", None),
}
TEXT = {
    "station": ("Station approaches are short, busy roads: taxis pulling out, cars stopping to drop off, buses, and people crossing with their eyes on a departure board. Keep to a walking-pace crawl in the drop-off area, expect doors to open, and never stop on zigzags or double yellow lines to let someone out.",
                "Many learners first drive to a station to collect someone. It is good practice for slow-speed control, reversing out of a bay and reading parking signs."),
    "bus": ("Around a bus station the road belongs to the buses. Give way to one signalling to pull out when it is safe to do so, never follow one into a bus-only road, and check every sign for bus lane hours. Expect people to cross between stopped buses where you cannot see them.",
            "Lessons here teach sign reading and patience: bus gates and bus lanes are among the most common fines new drivers pick up."),
    "airport": ("Airport roads mix fast dual carriageways with sudden lane splits for terminals, car parks and drop-off zones. Read the overhead signs early, pick your lane well before the split, and never stop on the approach roads. If you miss your turn, carry on and come back round.",
                "It is a useful late-stage lesson: lane discipline, signs at speed and multi-storey car parks in one trip."),
    "hospital": ("Hospital roads carry ambulances at any hour. When you hear a siren, stay calm, check your mirrors, and pull in only where it is safe and legal: do not cross a red light or mount the kerb. Expect slow drivers looking for parking, people crossing who may be frail or distracted, and tight car parks.",
                 "NHS staff get 10 hours for £320 with SQ Driving School, and we fit lessons around shift patterns, starting and ending at the hospital if that suits you."),
    "college": ("Roads around a campus fill with people on foot and on bikes at the start and end of the day, many wearing headphones. Keep your speed down, look for people stepping out between parked cars and buses, and give cyclists at least 1.5 metres.",
                "Students get 10 hours for £320 with SQ Driving School. Lessons can start or end at campus, between lectures or after your last class."),
}
slugify = lambda s: re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")


def _full(name, label):
    low = name.lower()
    if label == "railway station":
        return name if "station" in low else f"{name} station"
    if label in ("bus station", "coach station"):
        return name if ("station" in low or "interchange" in low) else f"{name} bus station"
    return name


def _load():
    rows = list(csv.DictReader(open(os.path.join(HERE, "gm_names.csv"), encoding="utf-8-sig")))
    roads = [(F(r["x"]), F(r["y"]), r["name"]) for r in rows if r["local_type"] == "Named Road"]
    cols = [c for c in csv.DictReader(open(os.path.join(HERE, "gm_collisions.csv"), encoding="utf-8-sig")) if c["location_easting_osgr"] not in ("", "NULL")]
    cxy = [(F(c["location_easting_osgr"]), F(c["location_northing_osgr"])) for c in cols]
    where = {r["key"]: r["sector"] for r in csv.DictReader(open(os.path.join(HERE, "gm_point_sectors.csv"), encoding="utf-8"))}
    latest = {}
    for r in csv.DictReader(open(os.path.join(HERE, "gm_aadf.csv"), encoding="utf-8-sig")):
        if r["road_name"] not in ("U", "C") and (r["count_point_id"] not in latest or int(r["year"]) > int(latest[r["count_point_id"]]["year"])):
            latest[r["count_point_id"]] = r
    pts = [r for r in latest.values() if int(r["year"]) >= 2021]
    out, seen = [], set()
    for r in rows:
        k = KINDS.get(r["local_type"])
        if not k or (k[3] and not re.search(k[3], r["name"])):
            continue
        full = _full(r["name"], k[1])
        sl = slugify(full)
        if sl in seen:
            continue
        seen.add(sl)
        e, n = F(r["x"]), F(r["y"])
        norm = re.sub(r"^the ", "", full.lower())
        if full == "University of Bolton" or any(o["kind"] == k[0] and (o["norm"] == norm or math.hypot(o["e"] - e, o["n"] - n) <= 300) for o in out):
            continue                      # the same place listed twice, or two entries for one site
        near = [c for c, (x, y) in zip(cols, cxy) if abs(x - e) <= 500 and abs(y - n) <= 500 and math.hypot(x - e, y - n) <= 500]
        secs = collections.Counter(where.get("c:" + c["collision_index"]) for c in near if where.get("c:" + c["collision_index"]))
        out.append(dict(name=full, norm=norm, slug=sl, kind=k[0], label=k[1], group=k[2], e=e, n=n, council=r["district"], dist=(secs.most_common(1)[0][0].split()[0] if secs else r["postcode_district"]), cols=near,
                        sector=secs.most_common(1)[0][0] if secs else None,
                        streets=sorted({nm for x, y, nm in roads if abs(x - e) <= 400 and abs(y - n) <= 400 and math.hypot(x - e, y - n) <= 400}),
                        pts=sorted((p for p in pts if math.hypot(F(p["easting"]) - e, F(p["northing"]) - n) <= 1000), key=lambda p: -F(p["all_motor_vehicles"]))[:6]))
    return out


def EARNS(p):
    """At least fifteen recorded collisions within 500 m and eight named streets within 400 m."""
    return len(p["cols"]) >= 15 and len(p["streets"]) >= 8


def place_page(p, others, sector_paths, district_codes, road_pages):
    f = PS._facts(p)
    path = f"places/driving-lessons-near-{p['slug']}.html"
    nm = p["name"]
    yrs = sorted(f["cy"])
    centres = sorted(((RS.MILES((p["e"], p["n"]), (c["e"], c["n"])), k, c["name"]) for k, c in RS.CENTRES.items()))[:3]
    hoods = sorted(((RS.MILES((p["e"], p["n"]), (h["e"], h["n"])), k, h["name"]) for k, h in RS.HOODS.items()))[:4]
    near = sorted((o for o in others if o["slug"] != p["slug"]), key=lambda o: math.hypot(o["e"] - p["e"], o["n"] - p["n"]))[:5]
    rd_rows = "".join(f"<tr><td><b>{f'<a href=\"../{road_pages[r]}\">{r}</a>' if r in road_pages else r}</b></td><td>{k}</td></tr>" for r, k in f["roads"].most_common(5))
    band_rows = "".join(f"<tr><td><b>{b}</b></td><td>{v}</td><td>{100 * v / f['hours']:.0f}%</td></tr>" for (b, _, _), v in zip(PS.BANDS, f["band"])) if f["hours"] else ""
    lim_rows = "".join(f"<tr><td><b>{k} mph</b></td><td>{v}</td></tr>" for k, v in sorted(f["limits"].items(), key=lambda x: int(x[0])))
    pt_rows = "".join(f"<tr><td><b>{(lambda t: f'<a href=\"../{RS.PID_PATH[r['count_point_id']]}\">{t}</a>' if r['count_point_id'] in RS.PID_PATH else t)(r['road_name'] + ': ' + RD._link(r))}</b></td><td>{N(F(r['all_motor_vehicles']))}</td></tr>" for r in p["pts"])
    advice = PS._advice(f"the area around {nm}", f)
    where_link = (f'<a href="../{sector_paths[p["sector"]]}">{p["sector"]}</a>' if p["sector"] in sector_paths else p["sector"]) if p["sector"] else ""
    dist_link = f'<a href="../postcodes/{p["dist"].lower()}.html">{p["dist"]}</a>' if p["dist"] in district_codes else p["dist"]
    main, extra = TEXT[p["kind"]]
    body = f"""<p class="lead">{nm} is {'an' if p['label'][0] in 'aeiou' else 'a'} {p['label']} in {p['council']}, in the {dist_link} postcode district{f' (sector {where_link})' if where_link else ''}. This page covers the roads around it: the streets, how busy they are, and where collisions have been recorded within 500 metres.</p>
<h2>Driving around {nm}</h2>
<p>{main}</p>
<p>{extra}</p>
<h2>Streets within 400 metres</h2>
<p>Ordnance Survey lists {len(p['streets'])} named streets within 400 metres of {nm}{', including:' if len(p['streets']) > 30 else ':'}</p>
<p style="columns:2;column-gap:2em;font-size:.95em">{"<br>".join(p['streets'][:30])}</p>
{f'<h2>How busy the nearby roads are</h2><p>Department for Transport traffic counts within one kilometre, most recent year:</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Section</th><th>Vehicles a day</th></tr></thead><tbody>{pt_rows}</tbody></table></div>' if pt_rows else ''}
<h2>Reported collisions within 500 metres, {yrs[0]} to {yrs[-1]}</h2>
<p>Police recorded <b>{f['n']}</b> injury collisions within 500 metres of {nm} in these years, {f['serious']} of them involving a death or serious injury. {f['dark']:.0f}% were in darkness, {f['wet']:.0f}% on a wet or damp road and {f['weekend']:.0f}% at a weekend. Busy places record more collisions simply because more people pass through, so read this as where to take care, not as a rating of the place.</p>
{PS._bars(yrs, [f['cy'][y] for y in yrs], f"Reported injury collisions within 500 metres of {nm} by year", f"Reported injury collisions within 500 metres of {nm} by year. Source: Department for Transport road safety data.")}
{f'<h3>Which roads</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Road</th><th>Reported collisions</th></tr></thead><tbody>{rd_rows}</tbody></table></div>' if rd_rows else ''}
{f'<h3>Time of day</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Time</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{band_rows}</tbody></table></div>' if band_rows else ''}
<h3>Speed limits</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Collisions</th></tr></thead><tbody>{lim_rows}</tbody></table></div>
<h2>What the figures mean for a learner</h2>
{"".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice) or '<p>Nothing in the figures marks these roads out. Plan ahead, keep a safe gap and read every sign.</p>'}
<h2>Nearest driving test centres</h2>
<ul>{"".join(f'<li><a href="../test-routes/{k}-driving-test-routes.html">{c}</a>: about {d:.1f} miles in a straight line</li>' for d, k, c in centres)}</ul>
<h2>Lessons near {nm}</h2>
<p>We pick up from {nm} or any address nearby, for manual and automatic lessons at £35 an hour. Your progress is tracked in your free DriveSQ Student Portal.</p>
<div class="hero__badges">{f'<a class="chip chip--red" href="../postcodes/{p["dist"].lower()}.html">Driving lessons in {p["dist"]}</a>' if p['dist'] in district_codes else ''}{"".join(f'<a class="chip" href="../driving-lessons/{k}.html">{h}</a>' for _, k, h in hoods)}{'<a class="chip" href="../discounts.html">NHS and student discounts</a>' if p['kind'] in ('hospital', 'college') else ''}</div>
{'<h3>Nearby places</h3><div class="hero__badges">' + "".join(f'<a class="chip" href="driving-lessons-near-{o["slug"]}.html">{o["name"]}</a>' for o in near) + '</div>' if near else ''}
<p class="mt-2"><a href="../places.html">All Greater Manchester stations →</a></p>"""
    faqs = [(f"Can you pick me up from {nm} for a driving lesson?", f"Yes. Lessons can start or end at {nm} or any address nearby, at £35 an hour for manual or automatic."),
            (f"Which driving test centre is nearest to {nm}?", f"{centres[0][2]}, about {centres[0][0]:.1f} miles away in a straight line, then {centres[1][2]}."),
            (f"How busy are the roads near {nm}?", (f"The busiest counted road within a kilometre is the {p['pts'][0]['road_name']} ({RD._link(p['pts'][0])}), with about {N(F(p['pts'][0]['all_motor_vehicles']))} vehicles a day." if p["pts"] else f"There is no Department for Transport count point within a kilometre; {f['n']} injury collisions were recorded within 500 metres in five years."))]
    stats = [(str(len(p["streets"])), "streets within 400 m"), (str(f["n"]), "reported collisions within 500 m"), (f"{centres[0][0]:.1f} mi", f"to {centres[0][2]} test centre"), ("£35", "per hour")]
    keys = [f"{nm} is in {p['council']} ({p['dist']}).", f"{f['n']} reported collisions within 500 metres in five years.", f"Nearest test centre: {centres[0][2]}."] + [t for t, _ in advice[:2]]
    desc = f"Driving lessons near {nm}, {p['council']}, from £35 an hour. The roads around it: {len(p['streets'])} streets, traffic counts, where collisions happen and the nearest test centres."
    return path, shell(path, f"Driving Lessons near {nm} | Roads & Traffic", p["group"], [("Places", "places.html"), (nm, path)], f"Driving lessons near {nm}: the roads around it.", desc, stats, keys, body, faqs, SRC,
                       [("driving-lessons-manchester.html", "Manchester", "Driving lessons in Manchester", "Prices, every area and the learner planner."),
                        ("discounts.html", "Offers", "NHS and student discounts", "10 hours for £320."),
                        ("videos.html", "Videos", "Short driving videos", "A question, the answer and the rule.")],
                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


def all_pages(sector_index, district_codes, road_index):
    sector_paths = {s: p for p, s, _ in sector_index}
    road_pages = {r: p for p, r, _ in road_index}
    places = [p for p in _load() if EARNS(p)]
    out = {}
    for p in places:
        path, html = place_page(p, places, sector_paths, district_codes, road_pages)
        out[path] = html
    groups = collections.defaultdict(list)
    for p in sorted(places, key=lambda p: p["name"]):
        groups[p["group"]].append(p)
    secs = "".join(f'<section class="section--tight"><div class="container"><h2>{g}</h2><div class="hero__badges">' + "".join(f'<a class="chip" href="places/driving-lessons-near-{p["slug"]}.html">{p["name"]}</a>' for p in ps) + "</div></div></section>" for g, ps in groups.items())
    desc = f"Driving lessons near {len(places)} railway and bus stations in Greater Manchester, each with the streets, traffic counts and collision figures for the roads around it."
    body = page_hero("Places", "Driving lessons near railway and bus stations.", desc, ["Places"], "",
                     f'<div class="article-meta" data-reveal="up"><span class="rx-badge"><i></i>Places</span><span>Updated {UPDATED}</span><span>By SQ Driving School · part of DriveSQ</span></div>')
    body += secs + booking_block().replace('href="../', 'href="') + cta("") + '<link rel="stylesheet" href="assets/css/research.css"><script src="assets/js/research.js" defer></script>'
    sch = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Driving lessons near places in Greater Manchester", "description": desc, "url": f"{SITE}/places.html"}]
    out["places.html"] = page("places.html", "Driving Lessons near Stations in Greater Manchester | SQ", desc, body, "", active="areas.html", schema=sch)
    return out, places
