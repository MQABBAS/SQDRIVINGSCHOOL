"""Road sections: one page for each counted stretch of a major road, between the two junctions that bound it.

Every figure is the section's own, from the same two Department for Transport datasets as pages_road_data.py.
Collisions are those recorded on the same numbered road within the section's length of its count point, so the
figure is approximate and the page says so. A section only gets a page when it passes EARNS.
"""
import csv, json, os, re, math, collections
from hub_shell import *
import pages_road_data as RD

HERE = RD.HERE
N, F, SRC, SIDE = RD.N, RD.F, RD.SRC, RD.SIDE
CENTRES = {k: v for k, v in json.load(open(os.path.join(HERE, "test_centres.json"))).items() if v}
HOODS = json.load(open(os.path.join(HERE, "neighbourhood_points.json")))
MILES = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]) / 1609.344
ORD = lambda n: f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _end(name, borough):
    name = name.strip()
    if name.lower() in ("la boundary", "boundary"):
        return f"the {borough} boundary"
    if name.isupper() and not re.fullmatch(r"[ABM]\d+(\(M\))?( J\d+\w?)?([/ ,&]+[ABM]\d+(\(M\))?)*", name):
        name = name.title()
    return re.sub(r"\bRd\b", "Road", re.sub(r"\bSt\b(?!\.)", "Street", re.sub(r"\bLn\b", "Lane", name)))


def _slug(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")


def _sections():
    flows, cols = RD._load()
    out = []
    for road, rows in flows.items():
        pts = collections.defaultdict(list)
        for r in rows:
            pts[r["count_point_id"]].append(r)
        latest_year = max(int(r["year"]) for r in rows)
        now = {p: next((r for r in rs if int(r["year"]) == latest_year), None) for p, rs in pts.items()}
        ranked = sorted((p for p in pts if now[p]), key=lambda p: -F(now[p]["all_motor_vehicles"]))
        for p, rs in pts.items():
            cur = now[p]
            if not cur or cur["road_type"] != "Major" or "NA" in (cur["start_junction_road_name"], cur["end_junction_road_name"]):
                continue
            rs = sorted(rs, key=lambda r: int(r["year"]))
            e, n = F(cur["easting"]), F(cur["northing"])
            reach = max(300.0, F(cur["link_length_km"]) * 500 + 150)       # half the section's length plus a margin, in metres
            near = [c for c in cols.get(road, []) if c["location_easting_osgr"] not in ("", "NULL") and math.hypot(F(c["location_easting_osgr"]) - e, F(c["location_northing_osgr"]) - n) <= reach]
            out.append(dict(road=road, pid=p, rows=rs, cur=cur, e=e, n=n, reach=reach, cols=near, rank=ranked.index(p) + 1, of=len(ranked), last=latest_year,
                            mway=road.startswith("M") or road.endswith("(M)")))
    return out


def EARNS(s):
    """Twenty or more years of counts for this section, and at least five collisions recorded on it."""
    return len(s["rows"]) >= 20 and len(s["cols"]) >= 5


def _facts(s):
    cols, n = s["cols"], len(s["cols"])
    cur = s["cur"]
    mix = {k: F(cur[c]) for k, c in (("Cars and taxis", "cars_and_taxis"), ("Vans", "LGVs"), ("Lorries", "all_HGVs"), ("Buses and coaches", "buses_and_coaches"),
                                     ("Motorcycles", "two_wheeled_motor_vehicles"), ("Pedal cycles", "pedal_cycles"))}
    tot = sum(mix.values()) or 1
    known = [c for c in cols if c["junction_detail"] not in ("-1", "99")]
    return dict(road=s["road"], mway=s["mway"], n=n, share={k: 100 * v / tot for k, v in mix.items()},
                junc=100 * sum(1 for c in known if c["junction_detail"] != "0") / len(known) if known else None,
                wet=100 * sum(1 for c in cols if c["road_surface_conditions"] == "2") / n, dark=100 * sum(1 for c in cols if c["light_conditions"] in ("4", "5", "6", "7")) / n,
                limits=collections.Counter(c["speed_limit"] for c in cols if c["speed_limit"] not in ("-1", "99")), cy=collections.Counter(c["collision_year"] for c in cols),
                serious=sum(1 for c in cols if c["collision_severity"] in ("1", "2")))


def section_page(s, slug, road_pages, siblings):
    road, cur, f = s["road"], s["cur"], _facts(s)
    boro = cur["local_authority_name"]
    a, b = _end(cur["start_junction_road_name"], boro), _end(cur["end_junction_road_name"], boro)
    path = f"roads/{slug}.html"
    years = [int(r["year"]) for r in s["rows"]]
    vals = [F(r["all_motor_vehicles"]) for r in s["rows"]]
    v, v0 = vals[-1], vals[0]
    ch = 100 * (v - v0) / v0 if v0 else 0
    y19 = dict(zip(years, vals)).get(2019)
    since19 = f" It is {abs(100 * (v - y19) / y19):.0f}% {'above' if v >= y19 else 'below'} its 2019 level." if y19 else ""
    miles = F(cur["link_length_miles"])
    lim = f["limits"].most_common()
    main_lim = lim[0][0] if lim else None
    centres = sorted(((MILES((s["e"], s["n"]), (c["e"], c["n"])), k, c["name"]) for k, c in CENTRES.items()))[:3]
    hoods = sorted(((MILES((s["e"], s["n"]), (h["e"], h["n"])), k, h["name"]) for k, h in HOODS.items()))[:4]
    mix = "".join(f"<tr><td><b>{k}</b></td><td>{x:.1f}%</td></tr>" for k, x in sorted(f["share"].items(), key=lambda x: -x[1]))
    yrs = sorted(f["cy"])
    advice = RD._advice(f)
    busy = "the busiest" if s["rank"] == 1 else "the quietest" if s["rank"] == s["of"] else f"the {ORD(s['rank'])} busiest"
    road_link = f'<a href="{road_pages[road]}">the {road} in Greater Manchester</a>' if road in road_pages else f"the {road}"
    sib = "".join(f'<li><a href="{p}.html">{road}: {x} to {y}</a>, {N(q)} vehicles a day</li>' for p, x, y, q in siblings)
    body = f"""<p class="lead">This is the stretch of the {road} between {a} and {b} in {boro}, about {miles:.1f} mile{'s' if round(miles, 1) != 1 else ''} long. In {s['last']} it carried an average of {N(v)} vehicles a day, which makes it {busy} of the {s['of']} counted sections of the {road} in Greater Manchester.</p>
<h2>How busy is this section?</h2>
<p><b>{N(v)} vehicles a day</b> in {s['last']}, {'up' if ch >= 0 else 'down'} {abs(ch):.0f}% on {years[0]}.{since19}</p>
{RD._chart(years, vals, f"{road} between {a} and {b}").replace("on the sections of the", "on the").replace(" in Greater Manchester that were counted every year.", ".")}
<h2>What uses it</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Type</th><th>Share of traffic, {s['last']}</th></tr></thead><tbody>{mix}</tbody></table></div>
<h2>Reported collisions, {yrs[0]} to {yrs[-1]}</h2>
<p>Police recorded <b>{f['n']}</b> injury collisions on the {road} within about {N(s['reach'])} metres of this section's count point in these years, {f['serious']} of them involving a death or serious injury.{f" Most were in a {main_lim} mph limit." if main_lim else ""} The match is by distance, so it is approximate. These are counts of reported collisions from the Department for Transport; they show where care is needed, not that the road is unsafe to learn on.</p>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Year</th>{"".join(f"<th>{y}</th>" for y in yrs)}</tr></thead><tbody><tr><td><b>Reported collisions</b></td>{"".join(f"<td>{f['cy'][y]}</td>" for y in yrs)}</tr></tbody></table></div>
<h2>What this means for a learner</h2>
{"".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice) or '<p>Nothing in the figures marks this section out. Plan ahead, keep a safe gap and read every sign.</p>'}
<h2>Nearest driving test centres</h2>
<ul>{"".join(f'<li><a href="../test-routes/{k}-driving-test-routes.html">{nm}</a>: about {d:.1f} miles in a straight line</li>' for d, k, nm in centres)}</ul>
<h2>Lessons near this section</h2>
<div class="hero__badges">{"".join(f'<a class="chip" href="../driving-lessons/{k}.html">{nm}</a>' for _, k, nm in hoods)}</div>
<p>We build up to a section like this in steps: quiet streets first, then this road outside peak times, then at its busiest. Each skill is marked in your free DriveSQ Student Portal, so you can see when you are ready for it.</p>
{f"<h2>Other sections of the {road}</h2><ul>{sib}</ul>" if sib else ""}
<p class="mt-2">See the whole road: {road_link}. <a href="../roads.html">All Greater Manchester road guides →</a></p>"""
    faqs = [(f"How busy is the {road} between {a} and {b}?", f"It carried an average of {N(v)} vehicles a day in {s['last']}, according to Department for Transport traffic counts."),
            (f"What is the speed limit on the {road} between {a} and {b}?", (f"Most collisions recorded here were in a {main_lim} mph limit. Limits can change along a road, so follow the signs.") if main_lim else "Follow the signs: limits can change along a road."),
            ("Which driving test centre is nearest?", f"{centres[0][2]}, about {centres[0][0]:.1f} miles away in a straight line.")]
    stats = [(N(v), f"vehicles a day, {s['last']}"), (f"{miles:.1f} mi", "section length"), (str(f["n"]), "reported collisions, 5 years"), ("£35", "per hour")]
    keys = [f"{N(v)} vehicles a day in {s['last']}.", f"{busy.capitalize()} of {s['of']} counted sections of the {road}.", f"Nearest test centre: {centres[0][2]}."] + [t for t, _ in advice[:2]]
    desc = f"The {road} between {a} and {b} in {boro}: {N(v)} vehicles a day in {s['last']}, {f['n']} reported collisions in five years, nearest test centres and advice for learners."
    return path, shell(path, f"{road} between {a} and {b}, {boro} | Traffic Guide", "Road section", [("Road guides", "roads.html"), (f"{road}: {a} to {b}", path)],
                       f"The {road} between {a} and {b}, {boro}.", desc, stats, keys, body, faqs, SRC,
                       [("driving-lessons-manchester.html", "Manchester", "Driving lessons in Manchester", "Prices, every area and the learner planner."),
                        ("knowledge/how-many-driving-lessons-do-i-need.html", "Guide", "How many lessons do I need?", "What the research found and what it costs."),
                        ("knowledge/independent-driving-and-sat-nav-on-the-driving-test.html", "Guide", "Independent driving on the test", "Sat nav, signs and wrong turns.")],
                       side_title="Lessons on these roads", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


PID_PATH = {}        # count point id -> page path, filled by all_pages


def all_pages(road_index):
    road_pages = {r: os.path.basename(p) for p, r, _ in road_index}
    secs = [s for s in _sections() if EARNS(s)]
    used, named = set(), []
    for s in sorted(secs, key=lambda s: (s["road"], s["pid"])):
        boro = s["cur"]["local_authority_name"]
        base = _slug(f"{s['road']}-{_end(s['cur']['start_junction_road_name'], boro)}-to-{_end(s['cur']['end_junction_road_name'], boro)}-{boro}")
        if base in used:            # a second count point between the same two junctions would repeat the title: keep one
            continue
        used.add(base)
        named.append((s, base))
    by_road = collections.defaultdict(list)
    for s, slug in named:
        by_road[s["road"]].append((s, slug))
    out, index = {}, []
    for s, slug in named:
        boro = s["cur"]["local_authority_name"]
        others = sorted(((math.hypot(o["e"] - s["e"], o["n"] - s["n"]), g, o) for o, g in by_road[s["road"]] if g != slug), key=lambda x: x[0])[:4]
        sibs = [(g, _end(o["cur"]["start_junction_road_name"], o["cur"]["local_authority_name"]), _end(o["cur"]["end_junction_road_name"], o["cur"]["local_authority_name"]), F(o["rows"][-1]["all_motor_vehicles"])) for _, g, o in others]
        path, html = section_page(s, slug, road_pages, sibs)
        out[path] = html
        PID_PATH[s["pid"]] = path
        index.append((path, s["road"], _end(s["cur"]["start_junction_road_name"], boro), _end(s["cur"]["end_junction_road_name"], boro), boro))
    return out, index
