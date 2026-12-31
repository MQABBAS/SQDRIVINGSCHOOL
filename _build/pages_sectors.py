"""Postcode sectors (M14 5, BL3 2 ...): one page per sector that has enough recorded data of its own.

Sources, all open data held in _build/data/inventory/:
  gm_collisions.csv        DfT road safety data, 2021 to 2025
  gm_aadf.csv              DfT road traffic counts
  gm_point_sectors.csv     the postcode, ward and council of each collision and count point (looked up on postcodes.io)
  gm_sector_streets.json   named streets in each sector (OS Open Names, matched to the nearest postcode)
A sector only gets a page when it passes EARNS. Advice is chosen from the sector's own figures.
"""
import csv, json, os, math, collections
from hub_shell import *
import pages_road_data as RD
import pages_road_sections as RS

HERE = RD.HERE
N, F, SIDE = RD.N, RD.F, RD.SIDE
SRC = [("Department for Transport — Road safety data", "https://www.data.gov.uk/dataset/cb7ae6f0-4be6-4935-9277-47e5ce24a11f/road-accidents-safety-data"),
       ("Department for Transport — Road traffic statistics", "https://roadtraffic.dft.gov.uk/"),
       ("Ordnance Survey — OS Open Names", "https://www.ordnancesurvey.co.uk/products/os-open-names"),
       ("GOV.UK — The Highway Code", "https://www.gov.uk/guidance/the-highway-code")]
BANDS = [("Morning peak, 7am to 10am", 7, 10), ("Daytime, 10am to 3pm", 10, 15), ("Afternoon and evening peak, 3pm to 7pm", 15, 19), ("Evening and night, 7pm to 7am", 19, 31)]
slug = lambda sec: sec.lower().replace(" ", "-")


def _road(c):
    k, n = c["first_road_class"], c["first_road_number"]
    if k in ("1", "2", "3", "4") and n not in ("0", "-1"):
        return "M" + n if k == "1" else f"A{n}(M)" if k == "2" else ("A" if k == "3" else "B") + n
    return None


def _bars(labels, vals, aria, caption):
    w, h, pad, top = 640, 260, 60, 18
    mx = max(vals) or 1
    bw = (w - pad - 8) / len(vals)
    H = h - top - 34
    bars = "".join(f'<rect x="{pad + i * bw + 12:.1f}" y="{top + H * (1 - v / mx):.1f}" width="{bw - 24:.1f}" height="{H * v / mx:.1f}" rx="3" fill="var(--red)"><title>{l}: {v}</title></rect>'
                   f'<text x="{pad + i * bw + bw / 2:.1f}" y="{top + H * (1 - v / mx) - 5:.1f}" text-anchor="middle" font-size="19" fill="currentColor">{v}</text>'
                   f'<text x="{pad + i * bw + bw / 2:.1f}" y="{h - 8}" text-anchor="middle" font-size="19" fill="currentColor">{l}</text>' for i, (l, v) in enumerate(zip(labels, vals)))
    return (f'<figure data-reveal="up" style="margin:1.2em 0"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{aria}" style="width:100%;height:auto;color:var(--grey)">'
            f'<line x1="{pad}" x2="{w - 8}" y1="{top + H}" y2="{top + H}" stroke="currentColor" stroke-opacity=".3"/>{bars}</svg><figcaption style="font-size:.85em;color:var(--grey)">{caption}</figcaption></figure>')


def _load(districts):
    where = {r["key"]: r for r in csv.DictReader(open(os.path.join(HERE, "gm_point_sectors.csv"), encoding="utf-8"))}
    streets = json.load(open(os.path.join(HERE, "gm_sector_streets.json")))
    S = collections.defaultdict(lambda: dict(cols=[], pts=[], wards=collections.Counter(), councils=collections.Counter(), xy=[]))
    for c in csv.DictReader(open(os.path.join(HERE, "gm_collisions.csv"), encoding="utf-8-sig")):
        w = where.get("c:" + c["collision_index"])
        if w:
            s = S[w["sector"]]
            s["cols"].append(c); s["wards"][w["ward"]] += 1; s["councils"][w["council"]] += 1
            s["xy"].append((F(c["location_easting_osgr"]), F(c["location_northing_osgr"])))
    latest = {}
    for r in csv.DictReader(open(os.path.join(HERE, "gm_aadf.csv"), encoding="utf-8-sig")):
        if r["count_point_id"] not in latest or int(r["year"]) > int(latest[r["count_point_id"]]["year"]):
            latest[r["count_point_id"]] = r
    for pid, r in latest.items():
        w = where.get("p:" + pid)
        if w and r["road_name"] not in ("U", "C"):
            S[w["sector"]]["pts"].append(r)
    out = {}
    for sec, s in S.items():
        if sec.split()[0] in districts and s["xy"]:
            s["sector"], s["district"] = sec, sec.split()[0]
            s["streets"] = streets.get(sec, [])
            s["e"] = sum(x for x, _ in s["xy"]) / len(s["xy"]); s["n"] = sum(y for _, y in s["xy"]) / len(s["xy"])
            out[sec] = s
    return out


def EARNS(s):
    """Twenty or more recorded collisions and at least ten named streets: enough to say something specific."""
    return len(s["cols"]) >= 20 and len(s["streets"]) >= 10


def _facts(s):
    cols, n = s["cols"], len(s["cols"])
    known = [c for c in cols if c["junction_detail"] not in ("-1", "99")]
    hours = [int(c["time"][:2]) for c in cols if c["time"][:2].isdigit()]
    band = [sum(1 for h in hours if a <= h < b or a <= h + 24 < b) for _, a, b in BANDS]
    roads = collections.Counter(filter(None, (_road(c) for c in cols)))
    return dict(n=n, cy=collections.Counter(c["collision_year"] for c in cols), serious=sum(1 for c in cols if c["collision_severity"] in ("1", "2")),
                junc=100 * sum(1 for c in known if c["junction_detail"] != "0") / len(known) if known else None,
                wet=100 * sum(1 for c in cols if c["road_surface_conditions"] == "2") / n, dark=100 * sum(1 for c in cols if c["light_conditions"] in ("4", "5", "6", "7")) / n,
                limits=collections.Counter(c["speed_limit"] for c in cols if c["speed_limit"] not in ("-1", "99")), band=band, hours=len(hours),
                weekend=100 * sum(1 for c in cols if c["day_of_week"] in ("1", "7")) / n, roads=roads, numbered=100 * sum(roads.values()) / n)


def _advice(sec, f):
    out = []
    lim = f["limits"]
    tot = sum(lim.values()) or 1
    if f["numbered"] <= 35:
        out.append(("Side streets, not main roads", f"Only {f['numbered']:.0f}% of the recorded collisions in {sec} were on a numbered A or B road. Most were on ordinary streets, where the risks are parked cars, tight gaps and people stepping out. Keep your speed down and leave a door's width from parked cars."))
    elif f["numbered"] >= 65:
        out.append(("The main roads carry the risk", f"{f['numbered']:.0f}% of the recorded collisions in {sec} were on numbered A or B roads. The side streets here are the place to build skills, and the main roads are where you need them: early lane choice, mirrors before every change of speed, and a safe gap."))
    if f["junc"] is not None:
        if f["junc"] >= 60:
            out.append(("Junctions", f"{f['junc']:.0f}% of the recorded collisions here were at or near a junction. Slow early, look right, left and right again, and wait until you are sure. Emerging too soon is also one of the most common driving test faults."))
        elif f["junc"] <= 40:
            out.append(("Between junctions", f"Only {f['junc']:.0f}% of the recorded collisions here were at or near a junction, so most happened on the road between. Keep a two-second gap, watch your speed and scan well ahead."))
    if lim.get("20", 0) / tot >= 0.25:
        out.append(("20 mph streets", f"{100 * lim['20'] / tot:.0f}% of the recorded collisions here were in a 20 mph limit. A 20 limit is there because people are about. Check your speedometer often: creeping to 25 is easy and is a test fault."))
    if (lim.get("40", 0) + lim.get("50", 0) + lim.get("60", 0) + lim.get("70", 0)) / tot >= 0.25:
        fast = 100 * (lim.get("40", 0) + lim.get("50", 0) + lim.get("60", 0) + lim.get("70", 0)) / tot
        out.append(("Faster roads", f"{fast:.0f}% of the recorded collisions here were in limits of 40 mph or more. At these speeds, look further ahead, build speed on slip roads to match the traffic, and leave at least a two-second gap."))
    if f["dark"] >= 30:
        out.append(("After dark", f"{f['dark']:.0f}% of the recorded collisions here were in darkness. Book at least one lesson after dark before your test: judging speed and distance at night is a separate skill."))
    if f["wet"] >= 35:
        out.append(("Wet roads", f"{f['wet']:.0f}% of the recorded collisions here were on a wet or damp road. Stopping distances at least double in the wet, so double your gap to four seconds."))
    if f["hours"] and f["band"][2] / f["hours"] >= 0.38:
        out.append(("The afternoon peak", f"{100 * f['band'][2] / f['hours']:.0f}% of the recorded collisions here happened between 3pm and 7pm, when school traffic and commuters overlap. Early lessons are better taken outside those hours, and later ones inside them."))
    if f["weekend"] >= 33:
        out.append(("Weekends", f"{f['weekend']:.0f}% of the recorded collisions here were on a Saturday or Sunday, more than the two-in-seven you would expect by chance. Weekend roads are quieter but faster and less predictable."))
    return out


def sector_page(s, all_secs, hood_names, road_pages):
    sec, dist, f = s["sector"], s["district"], _facts(s)
    path = f"postcodes/{slug(sec)}.html"
    council = s["councils"].most_common(1)[0][0]
    wards = [w for w, k in s["wards"].most_common(3) if k >= max(2, 0.1 * f["n"])] or [s["wards"].most_common(1)[0][0]]
    ward_txt = ", ".join(wards[:-1]) + (" and " if len(wards) > 1 else "") + wards[-1]
    yrs = sorted(f["cy"])
    streets = sorted(set(s["streets"]))
    centres = sorted(((RS.MILES((s["e"], s["n"]), (c["e"], c["n"])), k, c["name"]) for k, c in RS.CENTRES.items()))[:3]
    hoods = sorted(((RS.MILES((s["e"], s["n"]), (h["e"], h["n"])), k, h["name"]) for k, h in RS.HOODS.items()))[:4]
    sibs = sorted((x for x in all_secs if x["district"] == dist and x["sector"] != sec), key=lambda x: x["sector"])
    near = sorted((x for x in all_secs if x["district"] != dist), key=lambda x: math.hypot(x["e"] - s["e"], x["n"] - s["n"]))[:4]
    rd_rows = "".join(f"<tr><td><b>{f'<a href=\"../{road_pages[r]}\">{r}</a>' if r in road_pages else r}</b></td><td>{k}</td></tr>" for r, k in f["roads"].most_common(6))
    other = f["n"] - sum(f["roads"].values())
    lim_rows = "".join(f"<tr><td><b>{k} mph</b></td><td>{v}</td><td>{100 * v / sum(f['limits'].values()):.0f}%</td></tr>" for k, v in sorted(f["limits"].items(), key=lambda x: int(x[0])))
    band_rows = "".join(f"<tr><td><b>{nm}</b></td><td>{v}</td><td>{100 * v / f['hours']:.0f}%</td></tr>" for (nm, _, _), v in zip(BANDS, f["band"])) if f["hours"] else ""
    pts = sorted((r for r in s["pts"] if int(r["year"]) >= 2021), key=lambda r: -F(r["all_motor_vehicles"]))[:6]
    pt_rows = "".join(f"<tr><td><b>{(lambda t: f'<a href=\"../{RS.PID_PATH[r['count_point_id']]}\">{t}</a>' if r['count_point_id'] in RS.PID_PATH else t)(r['road_name'] + ': ' + RD._link(r))}</b></td><td>{N(F(r['all_motor_vehicles']))}</td><td>{r['year']}</td></tr>" for r in pts)
    advice = _advice(sec, f)
    peak = max(zip(f["band"], BANDS))[1][0].lower() if f["hours"] else ""
    body = f"""<p class="lead">{sec} is a postcode sector within <a href="{dist.lower()}.html">{dist}</a>, in {council}. It falls mostly in the {ward_txt} ward{'s' if len(wards) > 1 else ''}. This page lists its streets and sets out where and when collisions have been recorded here, so you know what to expect on lessons.</p>
<h2>Streets in {sec}</h2>
<p>Ordnance Survey lists {len(streets)} named streets nearest to {sec} postcodes{', including:' if len(streets) > 36 else ':'}</p>
<p style="columns:2;column-gap:2em;font-size:.95em">{"<br>".join(streets[:36])}</p>
<h2>Reported collisions in {sec}, {yrs[0]} to {yrs[-1]}</h2>
<p>Police recorded <b>{f['n']}</b> injury collisions in {sec} in these years, {f['serious']} of them involving a death or serious injury. These are counts published by the Department for Transport. A busy sector with main roads will always record more than a quiet one, so the figure shows where care is needed, not that the area is unsafe to learn in.</p>
{_bars(yrs, [f['cy'][y] for y in yrs], f"Reported injury collisions in {sec} by year", f"Reported injury collisions in {sec} by year. Source: Department for Transport road safety data.")}
<h2>Which roads</h2>
<p>{sum(f['roads'].values())} of the {f['n']} were on a numbered road and {other} on other streets.</p>
{f'<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Road</th><th>Reported collisions</th></tr></thead><tbody>{rd_rows}</tbody></table></div>' if rd_rows else ''}
<h2>When they happen</h2>
<p>{f"The largest share was in the {peak.split(',')[0]}. " if peak else ""}{f['weekend']:.0f}% were at a weekend, {f['dark']:.0f}% in darkness and {f['wet']:.0f}% on a wet or damp road.</p>
{f'<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Time of day</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{band_rows}</tbody></table></div>' if band_rows else ''}
<h2>Speed limits where they happened</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{lim_rows}</tbody></table></div>
{f'<h2>Traffic counts in {sec}</h2><p>The Department for Transport counts traffic at these points in the sector.</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Section</th><th>Vehicles a day</th><th>Year</th></tr></thead><tbody>{pt_rows}</tbody></table></div>' if pt_rows else ''}
<h2>What this means for a learner in {sec}</h2>
{"".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice) or '<p>Nothing in the figures marks this sector out. Plan ahead, keep a safe gap and read every sign.</p>'}
<h2>Nearest driving test centres</h2>
<ul>{"".join(f'<li><a href="../test-routes/{k}-driving-test-routes.html">{nm}</a>: about {d:.1f} miles in a straight line</li>' for d, k, nm in centres)}</ul>
<h2>Lessons in and around {sec}</h2>
<p>We pick up from any address in {sec}. Lessons start on its quieter streets and build up to the roads above, and each skill is marked in your free DriveSQ Student Portal so you can see your progress.</p>
<div class="hero__badges"><a class="chip chip--red" href="{dist.lower()}.html">Driving lessons in {dist}</a>{"".join(f'<a class="chip" href="../driving-lessons/{k}.html">{nm}</a>' for _, k, nm in hoods)}</div>
{f'<h3>Other sectors in {dist}</h3><div class="hero__badges">' + "".join(f'<a class="chip" href="{slug(x["sector"])}.html">{x["sector"]}</a>' for x in sibs) + '</div>' if sibs else ''}
{'<h3>Neighbouring sectors</h3><div class="hero__badges">' + "".join(f'<a class="chip" href="{slug(x["sector"])}.html">{x["sector"]}</a>' for x in near) + '</div>' if near else ''}
<p class="mt-2"><a href="../postcodes.html">All Greater Manchester postcodes →</a></p>"""
    top_road = f["roads"].most_common(1)
    faqs = [(f"Do you give driving lessons in {sec}?", f"Yes. SQ Driving School picks up from any address in {sec} and the rest of {dist}, for manual and automatic lessons at £35 an hour."),
            (f"Which driving test centre is nearest to {sec}?", f"{centres[0][2]}, about {centres[0][0]:.1f} miles away in a straight line, then {centres[1][2]}."),
            (f"Where is {sec}?", f"It is a postcode sector of {dist} in {council}, mostly in the {ward_txt} ward{'s' if len(wards) > 1 else ''}."),
            (f"How many collisions are recorded in {sec}?", f"Police recorded {f['n']} injury collisions between {yrs[0]} and {yrs[-1]}" + (f", {top_road[0][1]} of them on the {top_road[0][0]}" if top_road else "") + ", according to Department for Transport data.")]
    stats = [(str(len(streets)), "named streets"), (str(f["n"]), f"reported collisions, {yrs[0]} to {yrs[-1]}"), (f"{centres[0][0]:.1f} mi", f"to {centres[0][2]} test centre"), ("£35", "per hour")]
    keys = [f"{sec} is part of {dist} in {council}.", f"{f['n']} reported collisions in five years, {f['numbered']:.0f}% on numbered roads.", f"Nearest test centre: {centres[0][2]}."] + [t for t, _ in advice[:2]]
    desc = f"Driving lessons in {sec} ({wards[0]}, {council}) from £35 an hour. {len(streets)} streets, where and when its {f['n']} reported collisions happened, and the nearest test centres."
    return path, shell(path, f"Driving Lessons {sec}, {wards[0]} | Streets & Roads" if len(wards[0]) <= 20 else f"Driving Lessons {sec} | Streets & Road Guide", "Postcode sector", [("Postcodes", "postcodes.html"), (dist, f"postcodes/{dist.lower()}.html"), (sec, path)],
                       f"Driving lessons in {sec}: its streets, roads and what to expect.", desc, stats, keys, body, faqs, SRC,
                       [("driving-lessons-manchester.html", "Manchester", "Driving lessons in Manchester", "Prices, every area and the learner planner."),
                        ("knowledge/how-many-driving-lessons-do-i-need.html", "Guide", "How many lessons do I need?", "What the research found and what it costs."),
                        ("postcode-checker.html", "Tool", "Postcode checker", "Check your full postcode for offers.")],
                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


def all_pages(districts, road_index):
    road_pages = {r: p for p, r, _ in road_index}
    secs = [s for s in _load(districts).values() if EARNS(s)]
    out, index = {}, []
    for s in sorted(secs, key=lambda s: s["sector"]):
        path, html = sector_page(s, secs, None, road_pages)
        out[path] = html
        index.append((path, s["sector"], s["district"]))
    return out, index
