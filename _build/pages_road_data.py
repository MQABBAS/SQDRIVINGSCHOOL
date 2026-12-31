"""Numbered roads in Greater Manchester: one page per A, B or M road, built from Department for Transport figures.

Every number on these pages comes from two open datasets in _build/data/inventory/:
  gm_aadf.csv        DfT road traffic statistics: average daily flow at each count point, 2000 to 2025
  gm_collisions.csv  DfT road safety data: reported injury collisions, 2021 to 2025
A road only gets a page when it has enough of its own figures (see EARNS). Advice on the page is chosen from the
road's own numbers, so two roads with different figures read differently.
"""
import csv, os, collections
from hub_shell import *
import pages_roads as OLD

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "inventory")
SRC = [("Department for Transport — Road traffic statistics", "https://roadtraffic.dft.gov.uk/"),
       ("Department for Transport — Road safety data", "https://www.data.gov.uk/dataset/cb7ae6f0-4be6-4935-9277-47e5ce24a11f/road-accidents-safety-data"),
       ("GOV.UK — The Highway Code", "https://www.gov.uk/guidance/the-highway-code"),
       ("GOV.UK — Speed limits", "https://www.gov.uk/speed-limits")]
SIDE = OLD.SIDE
SKIP = {"M56", "M602", "A627(M)", "A555"}          # these already have a hand-written page under their own number
N = lambda x: f"{int(round(x)):,}"
F = lambda v: float(v) if v not in ("", "NA", None) else 0.0


def _load():
    flows = collections.defaultdict(list)
    with open(os.path.join(HERE, "gm_aadf.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["road_name"] not in ("U", "C"):
                flows[r["road_name"]].append(r)
    cols = collections.defaultdict(list)
    with open(os.path.join(HERE, "gm_collisions.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            c, n = r["first_road_class"], r["first_road_number"]
            if c in ("1", "2", "3", "4") and n not in ("0", "-1"):
                cols["M" + n if c == "1" else f"A{n}(M)" if c == "2" else ("A" if c == "3" else "B") + n].append(r)
    return flows, cols


def _link(r):
    a, b = r["start_junction_road_name"], r["end_junction_road_name"]
    return f"{a} to {b}" if a not in ("NA", "") and b not in ("NA", "") else f"count point in {r['local_authority_name']}"


def _chart(years, vals, road):
    """Bar chart drawn as SVG so it needs no script and prints properly."""
    w, h, pad, top = 640, 300, 70, 18
    mx = max(vals) or 1
    bw = (w - pad - 8) / len(vals)
    bars = "".join(f'<rect x="{pad + i * bw + 1:.1f}" y="{top + (h - top - 34) * (1 - v / mx):.1f}" width="{bw - 2:.1f}" height="{(h - top - 34) * v / mx:.1f}" rx="2" fill="var(--red)"><title>{y}: {N(v)} vehicles a day</title></rect>'
                   for i, (y, v) in enumerate(zip(years, vals)))
    labels = "".join(f'<text x="{pad + i * bw + bw / 2:.1f}" y="{h - 6}" text-anchor="middle" font-size="19" fill="currentColor">{y}</text>' for i, y in enumerate(years) if i % 5 == 0 or i == len(years) - 1)
    grid = "".join(f'<line x1="{pad}" x2="{w - 8}" y1="{top + (h - top - 34) * (1 - k):.1f}" y2="{top + (h - top - 34) * (1 - k):.1f}" stroke="currentColor" stroke-opacity=".15"/>'
                   f'<text x="{pad - 6}" y="{top + (h - top - 34) * (1 - k) + 4:.1f}" text-anchor="end" font-size="19" fill="currentColor">{N(mx * k / 1000)}k</text>' for k in (0, .5, 1))
    return (f'<figure data-reveal="up" style="margin:1.2em 0"><svg viewBox="0 0 {w} {h}" role="img" aria-label="Average vehicles a day on the {road} in Greater Manchester, {years[0]} to {years[-1]}" style="width:100%;height:auto;color:var(--grey)">'
            f'{grid}{bars}{labels}</svg><figcaption style="font-size:.85em;color:var(--grey)">Average vehicles a day on the sections of the {road} in Greater Manchester that were counted every year. Source: Department for Transport road traffic statistics. Some years are estimates.</figcaption></figure>')


def _build(road, rows, cols):
    all_years = sorted({int(r["year"]) for r in rows})
    seen = collections.defaultdict(set)
    for r in rows:
        seen[r["count_point_id"]].add(int(r["year"]))
    # compare like with like: only sections counted in every year go into the trend
    steady = {p for p, ys in seen.items() if len(ys) == len(all_years)}
    by_year = collections.defaultdict(list)
    for r in rows:
        if r["count_point_id"] in steady:
            by_year[int(r["year"])].append(F(r["all_motor_vehicles"]))
    years = sorted(by_year)
    vals = [sum(by_year[y]) / len(by_year[y]) for y in years]
    last = all_years[-1]
    latest = sorted((r for r in rows if int(r["year"]) == last), key=lambda r: -F(r["all_motor_vehicles"]))
    boroughs = sorted({r["local_authority_name"] for r in rows})
    miles = sum(F(r["link_length_miles"]) for r in latest)
    mix = {k: sum(F(r[c]) for r in latest) for k, c in (("Cars and taxis", "cars_and_taxis"), ("Vans", "LGVs"), ("Lorries", "all_HGVs"), ("Buses and coaches", "buses_and_coaches"),
                                                      ("Motorcycles", "two_wheeled_motor_vehicles"), ("Pedal cycles", "pedal_cycles"))}
    total = sum(mix.values()) or 1
    share = {k: 100 * v / total for k, v in mix.items()}
    n = len(cols)
    cy = collections.Counter(c["collision_year"] for c in cols)
    serious = sum(1 for c in cols if c["collision_severity"] in ("1", "2"))
    known = [c for c in cols if c["junction_detail"] not in ("-1", "99")]
    junc = 100 * sum(1 for c in known if c["junction_detail"] != "0") / len(known) if known else None
    wet = 100 * sum(1 for c in cols if c["road_surface_conditions"] == "2") / n if n else None
    dark = 100 * sum(1 for c in cols if c["light_conditions"] in ("4", "5", "6", "7")) / n if n else None
    limits = collections.Counter(c["speed_limit"] for c in cols if c["speed_limit"] not in ("-1", "99"))
    return dict(road=road, years=years, vals=vals, last=last, latest=latest, boroughs=boroughs, miles=miles, share=share, n=n, cy=cy, serious=serious,
                junc=junc, wet=wet, dark=dark, limits=limits, points=len(latest), steady=len(steady), now=sum(F(r["all_motor_vehicles"]) for r in latest) / len(latest), mway=road.startswith("M") or road.endswith("(M)"))


def EARNS(d):
    """A road earns a page with at least ten years of counts and either two counted sections or ten recorded collisions."""
    return len(d["years"]) >= 10 and d["steady"] >= 1 and (d["points"] >= 2 or d["n"] >= 10)


def _advice(d):
    out = []
    if d["mway"]:
        out.append(("Motorway rules for learners", "Learner drivers have been allowed on motorways in England since June 2018, but only with an approved driving instructor in a car with dual controls. You can't practise it with a friend or family member."))
    if d["junc"] is not None and d["n"] >= 10:
        if d["junc"] >= 55:
            out.append(("Junctions are where it goes wrong", f"{d['junc']:.0f}% of the recorded collisions on this road were at or near a junction. That points to observation, not speed: look early, check mirrors before you signal, and never assume a vehicle that is signalling will actually turn."))
        elif d["junc"] <= 40:
            out.append(("Between the junctions", f"Only {d['junc']:.0f}% of the recorded collisions here were at or near a junction, so most happened on the open road. That points to following distance, lane discipline and speed: keep a two-second gap and double it in the wet."))
        else:
            out.append(("Junctions and open road alike", f"{d['junc']:.0f}% of the recorded collisions here were at or near a junction and the rest on the road between. Neither part is the easy part: observation at junctions and a safe gap in between both matter."))
    if d["wet"] is not None and d["n"] >= 10 and d["wet"] >= 30:
        out.append(("Wet roads", f"{d['wet']:.0f}% of the recorded collisions were on a wet or damp surface. Stopping distances at least double in the wet, so leave four seconds, brake earlier and avoid harsh steering."))
    if d["dark"] is not None and d["n"] >= 10 and d["dark"] >= 30:
        out.append(("After dark", f"{d['dark']:.0f}% of the recorded collisions were in darkness. Use dipped headlights, slow down so you can stop within the distance you can see, and look for pedestrians and cyclists at the edge of the light."))
    if d["share"]["Lorries"] >= 6:
        out.append(("Lorries", f"Lorries are {d['share']['Lorries']:.1f}% of the traffic counted here, which is high. Stay out of their blind spots, never sit alongside one at a roundabout or left turn, and leave room for them to swing out."))
    if d["share"]["Buses and coaches"] >= 2:
        out.append(("Buses", f"Buses and coaches are {d['share']['Buses and coaches']:.1f}% of the traffic counted here. Expect them to pull out from stops: in town, give way to a bus signalling to move off when it is safe to do so, and check for bus lane signs and their hours."))
    if d["share"]["Pedal cycles"] >= 1.5:
        out.append(("Cyclists", f"Pedal cycles are {d['share']['Pedal cycles']:.1f}% of everything counted here. Leave at least 1.5 metres when overtaking at up to 30 mph and more at higher speeds, and check your left mirror and blind spot before every left turn."))
    if len(d["limits"]) >= 3:
        lim = ", ".join(f"{k} mph" for k in sorted(d["limits"], key=int))
        out.append(("Changing speed limits", f"Collisions on this road were recorded in {lim} limits, so the limit changes along its length. Read every sign: a missed change of limit is a common driving test fault."))
    return out


def road_page(d, named):
    road = d["road"]
    slug = road.lower().replace("(", "").replace(")", "")
    path = f"roads/{slug}-greater-manchester.html"
    top, low = d["latest"][0], d["latest"][-1]
    v_last, t_last, t_first = d["now"], d["vals"][-1], d["vals"][0]
    change = 100 * (t_last - t_first) / t_first if t_first else 0
    y19 = dict(zip(d["years"], d["vals"])).get(2019)
    since19 = f" They are {abs(100 * (t_last - y19) / y19):.0f}% {'above' if t_last >= y19 else 'below'} their 2019 level." if y19 else ""
    where = ", ".join(d["boroughs"][:-1]) + (" and " if len(d["boroughs"]) > 1 else "") + d["boroughs"][-1]
    kind = "motorway" if d["mway"] else ("A-road" if road.startswith("A") else "B-road")
    sections = "".join(f"<tr><td><b>{_link(r)}</b></td><td>{r['local_authority_name']}</td><td>{N(F(r['all_motor_vehicles']))}</td></tr>" for r in d["latest"][:8])
    mix = "".join(f"<tr><td><b>{k}</b></td><td>{v:.1f}%</td></tr>" for k, v in sorted(d["share"].items(), key=lambda x: -x[1]))
    advice = _advice(d)
    adv_html = "".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice)
    if d["n"] >= 5:
        yrs = sorted(d["cy"])
        col_html = (f'<h2>Reported collisions on the {road}, {yrs[0]} to {yrs[-1]}</h2><p>Police recorded <b>{d["n"]:,}</b> injury collisions on the {road} in Greater Manchester in these years. '
                    f'{d["serious"]:,} of them involved a death or serious injury. These are counts of reported collisions, published by the Department for Transport; they say where care is needed, not that the road is unsafe to learn on.</p>'
                    f'<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Year</th>{"".join(f"<th>{y}</th>" for y in yrs)}</tr></thead><tbody><tr><td><b>Reported collisions</b></td>{"".join(f"<td>{d["cy"][y]}</td>" for y in yrs)}</tr></tbody></table></div>')
    else:
        col_html = ""
    named_html = ("<h2>Guides to named stretches of this road</h2><ul>" + "".join(f'<li><a href="{s}.html">{nm}</a></li>' for s, nm in named) + "</ul>") if named else ""
    body = f"""<p class="lead">The {road} is {'a' if kind != 'A-road' else 'an'} {kind} running through {where}. On an average day in {d['last']} its counted sections carried about {N(v_last)} vehicles each. This page sets out how busy it is, where, what uses it, and what that means for a learner.</p>
<h2>How busy is the {road}?</h2>
<p>Across {d['points']} counted section{'s' if d['points'] != 1 else ''} in Greater Manchester, the average flow was <b>{N(v_last)} vehicles a day</b> in {d['last']}. On the {d['steady']} section{'s' if d['steady'] != 1 else ''} counted in every year since {d['years'][0]}, traffic is {'up' if change >= 0 else 'down'} {abs(change):.0f}%.{since19}</p>
{_chart(d['years'], d['vals'], road)}
<h2>The busiest and quietest sections</h2>
<p>The busiest counted section is <b>{_link(top)}</b> in {top['local_authority_name']}, with {N(F(top['all_motor_vehicles']))} vehicles a day.{f" The quietest is <b>{_link(low)}</b> in {low['local_authority_name']}, with {N(F(low['all_motor_vehicles']))}." if d['points'] > 1 else ''}</p>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Section</th><th>Borough</th><th>Vehicles a day, {d['last']}</th></tr></thead><tbody>{sections}</tbody></table></div>
<h2>What uses it</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Type</th><th>Share of traffic, {d['last']}</th></tr></thead><tbody>{mix}</tbody></table></div>
{col_html}
<h2>What this means for a learner</h2>
{adv_html or '<p>Nothing in the figures marks this road out. Treat it as you would any road of its type: plan ahead, keep a safe gap and read every sign.</p>'}
<h2>How we teach it</h2>
<p>We build up to a road like this in steps: quiet streets first, then its quieter sections outside peak times, then the busy sections. Each skill it needs is marked in your free DriveSQ Student Portal, so you and your instructor can both see when you are ready for it.</p>
{named_html}
<p class="mt-2"><a href="../roads.html">All Greater Manchester road guides →</a></p>"""
    faqs = [(f"How busy is the {road} in Greater Manchester?", f"Its counted sections carried an average of about {N(v_last)} vehicles a day in {d['last']}. The busiest, {_link(top)}, carried {N(F(top['all_motor_vehicles']))}."),
            (f"Which boroughs does the {road} run through?", f"In Greater Manchester it has traffic count points in {where}."),
            ("Can learner drivers use this road?", "Learners can use motorways only with an approved driving instructor in a dual-controlled car." if d["mway"] else "Yes. Any learner with a provisional licence, L plates and a qualified supervisor can drive on it.")]
    if d["n"] >= 5:
        faqs.append((f"How many collisions are recorded on the {road}?", f"Police recorded {d['n']:,} injury collisions on it in Greater Manchester between {min(d['cy'])} and {max(d['cy'])}, according to Department for Transport data."))
    stats = [(N(v_last), f"vehicles a day, {d['last']}"), (str(d["points"]), "counted sections"), (f"{d['n']:,}" if d["n"] >= 5 else f"{d['miles']:.0f} mi", "reported collisions, 5 years" if d["n"] >= 5 else "counted length"), ("£35", "per hour")]
    keys = [f"About {N(v_last)} vehicles a day on its counted sections in {d['last']}.", f"Busiest section: {_link(top)}.", f"Runs through {where}."] + [t for t, _ in advice[:2]]
    desc = f"The {road} in Greater Manchester: about {N(v_last)} vehicles a day in {d['last']}, its busiest sections, what uses it" + (f", {d['n']:,} reported collisions in five years" if d["n"] >= 5 else "") + " and advice for learners."
    return path, shell(path, f"{road} Greater Manchester: Traffic, Collisions & Learner Guide", "Road data", [("Road guides", "roads.html"), (road, path)], f"The {road} in Greater Manchester: traffic, collisions and what learners should know.",
                       desc, stats, keys, body, faqs, SRC,
                       [("driving-lessons-manchester.html", "Manchester", "Driving lessons in Manchester", "Prices, every area and the learner planner."),
                        ("knowledge/how-many-driving-lessons-do-i-need.html", "Guide", "How many lessons do I need?", "What the research found and what it costs."),
                        ("knowledge/m60-ring-road-guide.html", "Guide", "The M60 ring road", "Junctions and lanes explained.")],
                       side_title="Lessons on these roads", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


def all_pages():
    flows, cols = _load()
    named = collections.defaultdict(list)
    for r in OLD.R:
        if r[2]:
            named[r[2].split("/")[0].strip()].append((r[0], r[1]))
    out, index = {}, []
    for road, rows in sorted(flows.items()):
        if road in SKIP:
            continue
        d = _build(road, rows, cols.get(road, []))
        if EARNS(d):
            path, html = road_page(d, named.get(road, []))
            out[path] = html
            index.append((path, road, d))
    return out, index
