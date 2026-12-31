"""A numbered road within one borough ("A6 in Stockport"), for roads that cross two or more boroughs.

Sources, all open data held in _build/data/inventory/:
  gm_collisions.csv        DfT road safety data, 2021 to 2025
  gm_aadf.csv              DfT road traffic counts
  gm_point_sectors.csv     the ward and council of each collision and count point (looked up on postcodes.io)
A page is only written when the road has EARNS collisions in this borough and in at least one other, so it
always has something to compare. Advice is chosen from the figures for this stretch.
"""
import csv, os, re, collections
from hub_shell import *
import pages_road_data as RD
import pages_road_sections as RS
import pages_sectors as SECT

HERE = RD.HERE
N, F, SIDE = RD.N, RD.F, RD.SIDE
SRC = [("Department for Transport — Road safety data", "https://www.data.gov.uk/dataset/cb7ae6f0-4be6-4935-9277-47e5ce24a11f/road-accidents-safety-data"),
       ("Department for Transport — Road traffic statistics", "https://roadtraffic.dft.gov.uk/"),
       ("Office for National Statistics — ward and council boundaries, via postcodes.io", "https://postcodes.io/"),
       ("GOV.UK — The Highway Code", "https://www.gov.uk/guidance/the-highway-code")]
BANDS = SECT.BANDS
MIN = 20
sl = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and")).strip("-")
path_of = lambda road, council: f"roads/{sl(road)}-in-{sl(council)}.html"


def _load():
    where = {r["key"]: r for r in csv.DictReader(open(os.path.join(HERE, "gm_point_sectors.csv"), encoding="utf-8"))}
    S = collections.defaultdict(lambda: dict(cols=[], pts=[], wards=collections.Counter(), xy=[]))
    for c in csv.DictReader(open(os.path.join(HERE, "gm_collisions.csv"), encoding="utf-8-sig")):
        w, road = where.get("c:" + c["collision_index"]), SECT._road(c)
        if w and road and w["council"]:
            s = S[(road, w["council"])]
            s["cols"].append(c); s["wards"][w["ward"]] += 1
            s["xy"].append((F(c["location_easting_osgr"]), F(c["location_northing_osgr"])))
    latest = {}
    for r in csv.DictReader(open(os.path.join(HERE, "gm_aadf.csv"), encoding="utf-8-sig")):
        if r["count_point_id"] not in latest or int(r["year"]) > int(latest[r["count_point_id"]]["year"]):
            latest[r["count_point_id"]] = r
    for pid, r in latest.items():
        w = where.get("p:" + pid)
        if w and (r["road_name"], w["council"]) in S:
            S[(r["road_name"], w["council"])]["pts"].append(r)
    out = {}
    for (road, council), s in S.items():
        if len(s["cols"]) >= MIN:
            s["road"], s["council"] = road, council
            s["e"] = sum(x for x, _ in s["xy"]) / len(s["xy"]); s["n"] = sum(y for _, y in s["xy"]) / len(s["xy"])
            s["f"] = SECT._facts(s)
            out[(road, council)] = s
    return {k: s for k, s in out.items() if sum(1 for r, _ in out if r == k[0]) >= 2}


def stretch_page(s, allp, road_pages, ward_paths, sections):
    road, council, f = s["road"], s["council"], s["f"]
    nm = f"the {road} in {council}"
    path = path_of(road, council)
    yrs = sorted(f["cy"])
    others = sorted((x for x in allp.values() if x["road"] == road), key=lambda x: -x["f"]["n"])
    total = sum(x["f"]["n"] for x in others)
    rank = [x["council"] for x in others].index(council) + 1
    share = 100 * f["n"] / total
    centres = sorted(((RS.MILES((s["e"], s["n"]), (c["e"], c["n"])), k, c["name"]) for k, c in RS.CENTRES.items()))[:3]
    hoods = sorted(((RS.MILES((s["e"], s["n"]), (h["e"], h["n"])), k, h["name"]) for k, h in RS.HOODS.items()))[:4]
    cmp_rows = "".join(f"<tr><td><b>{x['council'] if x is s else '<a href=' + chr(34) + os.path.basename(path_of(road, x['council'])) + chr(34) + '>' + x['council'] + '</a>'}</b></td><td>{x['f']['n']}</td><td>{100 * x['f']['serious'] / x['f']['n']:.0f}%</td>"
                       f"<td>{(x['f']['junc'] or 0):.0f}%</td><td>{x['f']['dark']:.0f}%</td></tr>" for x in others)
    wards = [(w, k) for w, k in s["wards"].most_common(8) if k >= 2]
    ward_rows = "".join(f"<tr><td><b>{f'<a href=\"../{ward_paths[(council, w)]}\">{w}</a>' if (council, w) in ward_paths else w}</b></td><td>{k}</td><td>{100 * k / f['n']:.0f}%</td></tr>" for w, k in wards)
    lim_rows = "".join(f"<tr><td><b>{k} mph</b></td><td>{v}</td><td>{100 * v / sum(f['limits'].values()):.0f}%</td></tr>" for k, v in sorted(f["limits"].items(), key=lambda x: int(x[0])))
    band_rows = "".join(f"<tr><td><b>{b[0]}</b></td><td>{v}</td><td>{100 * v / f['hours']:.0f}%</td></tr>" for b, v in zip(BANDS, f["band"])) if f["hours"] else ""
    pts = sorted((r for r in s["pts"] if int(r["year"]) >= 2021), key=lambda r: -F(r["all_motor_vehicles"]))[:6]
    pt_rows = "".join(f"<tr><td><b>{(lambda t: f'<a href=\"../{RS.PID_PATH[r['count_point_id']]}\">{t}</a>' if r['count_point_id'] in RS.PID_PATH else t)(RD._link(r))}</b></td><td>{N(F(r['all_motor_vehicles']))}</td><td>{r['year']}</td></tr>" for r in pts)
    secs = sections.get((road, council), [])
    advice = [a for a in SECT._advice(nm, f) if a[0] not in ("Side streets, not main roads", "The main roads carry the risk")]
    mine_s, all_s = 100 * f["serious"] / f["n"], 100 * sum(x["f"]["serious"] for x in others) / total
    stand = (f"{mine_s:.0f}% of the collisions on this stretch involved a death or serious injury, against {all_s:.0f}% for the {road} across all the boroughs compared here."
             if abs(mine_s - all_s) >= 4 else f"The share involving a death or serious injury here, {mine_s:.0f}%, is close to the {road}'s {all_s:.0f}% across the boroughs compared here.")
    busiest = wards[0][0] if wards else None
    peak = max(zip(f["band"], BANDS))[1][0].lower() if f["hours"] else ""
    road_link = f'<a href="{os.path.basename(road_pages[road])}">{road} across Greater Manchester</a>' if road in road_pages else f"{road} across Greater Manchester"
    body = f"""<p class="lead">The {road} runs through {len(others)} Greater Manchester boroughs with enough recorded data to compare. This guide covers the part inside {council}: where and when collisions have been recorded on it, how it compares with the same road in the other boroughs, and what it means if you are learning to drive here.</p>
<h2>Reported collisions on {nm}, {yrs[0]} to {yrs[-1]}</h2>
<p>Police recorded <b>{f['n']}</b> injury collisions on {nm} in these years, {f['serious']} of them involving a death or serious injury. That is {share:.0f}% of the {total} recorded on the {road} in the boroughs compared here, the {'most' if rank == 1 else 'fewest' if rank == len(others) else 'number ' + str(rank) + ' count'} of the {len(others)}. A longer or busier stretch will always record more, so the count shows where care is needed, not that the road is unsafe.</p>
{SECT._bars(yrs, [f['cy'][y] for y in yrs], f"Reported injury collisions on {nm} by year", f"Reported injury collisions on {nm} by year. Source: Department for Transport road safety data.")}
<h2>The {road} borough by borough</h2>
<p>{stand}</p>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Borough</th><th>Collisions</th><th>Death or serious injury</th><th>At a junction</th><th>In darkness</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>
{f'<h2>Which wards it passes through</h2><p>{"Most were recorded in " + busiest + " ward. " if busiest else ""}Each linked ward has its own road guide.</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Ward</th><th>Collisions on the {road}</th><th>Share</th></tr></thead><tbody>{ward_rows}</tbody></table></div>' if ward_rows else ''}
<h2>When they happen</h2>
<p>{f"The largest share was in the {peak.split(',')[0]}. " if peak else ""}{f['weekend']:.0f}% were at a weekend, {f['dark']:.0f}% in darkness and {f['wet']:.0f}% on a wet or damp road.</p>
{f'<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Time of day</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{band_rows}</tbody></table></div>' if band_rows else ''}
<h2>Speed limits where they happened</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{lim_rows}</tbody></table></div>
{f'<h2>How busy it is</h2><p>The Department for Transport counts traffic at these points on {nm}.</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Section</th><th>Vehicles a day</th><th>Year</th></tr></thead><tbody>{pt_rows}</tbody></table></div>' if pt_rows else ''}
{f'<h2>Section by section</h2><ul>' + "".join(f'<li><a href="{os.path.basename(p)}">{a} to {b}</a></li>' for p, a, b in secs) + '</ul>' if secs else ''}
<h2>What this means for a learner on {nm}</h2>
{"".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice) or f'<p>Nothing in the figures marks this stretch out from the rest of the {road}. Choose your lane early, keep a safe gap and read every sign.</p>'}
<h2>Nearest driving test centres</h2>
<ul>{"".join(f'<li><a href="../test-routes/{k}-driving-test-routes.html">{c}</a>: about {d:.1f} miles in a straight line from the middle of this stretch</li>' for d, k, c in centres)}</ul>
<h2>Driving lessons near {nm}</h2>
<p>Lessons start on quieter streets nearby and build up to the {road} once you are ready for it. Each skill is marked in your free DriveSQ Student Portal so you can see your progress.</p>
<div class="hero__badges">{"".join(f'<a class="chip{" chip--red" if i == 0 else ""}" href="../driving-lessons/{k}.html">Lessons in {h}</a>' for i, (_, k, h) in enumerate(hoods))}</div>
<p class="mt-2">{road_link} · <a href="../roads.html">All Greater Manchester road guides →</a></p>"""
    faqs = [(f"How many collisions are recorded on {nm}?", f"Police recorded {f['n']} injury collisions between {yrs[0]} and {yrs[-1]}, {f['serious']} involving a death or serious injury, according to Department for Transport data."),
            (f"How does {nm} compare with the rest of the road?", stand),
            (f"Do you give driving lessons near {nm}?", f"Yes. SQ Driving School covers {council} and the areas along the {road}, for manual and automatic lessons at £35 an hour."),
            (f"Which driving test centre is nearest to {nm}?", f"{centres[0][2]}, about {centres[0][0]:.1f} miles from the middle of this stretch in a straight line, then {centres[1][2]}.")]
    stats = [(str(f["n"]), f"reported collisions, {yrs[0]} to {yrs[-1]}"), (f"{share:.0f}%", f"of the {road}'s total in the boroughs compared"), (f"{centres[0][0]:.1f} mi", f"to {centres[0][2]} test centre"), ("£35", "per hour")]
    keys = [f"{f['n']} reported collisions on {nm} in five years.", stand, f"Nearest test centre: {centres[0][2]}."] + ([f"Most were recorded in {busiest} ward."] if busiest else []) + [t for t, _ in advice[:1]]
    desc = f"The {road} in {council}: where and when its {f['n']} reported collisions happened, how it compares with other boroughs, and driving lessons from £35 an hour."
    return path, shell(path, f"{road} in {council}: Road Guide for Learner Drivers", "Road by borough", [("Roads", "roads.html"), (road, road_pages.get(road, "roads.html")), (council, path)],
                       f"The {road} in {council}: what a learner should know.", desc, stats, keys, body, faqs, SRC,
                       [("driving-lessons-manchester.html", "Manchester", "Driving lessons in Manchester", "Prices, every area and the learner planner."),
                        ("knowledge/how-many-driving-lessons-do-i-need.html", "Guide", "How many lessons do I need?", "What the research found and what it costs."),
                        ("postcode-checker.html", "Tool", "Postcode checker", "Check your full postcode for offers.")],
                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


def all_pages(road_index, section_index, ward_index):
    road_pages = {r: p for p, r, _ in road_index}
    ward_paths = {(council, ward): p for p, ward, council in ward_index}
    sections = collections.defaultdict(list)
    for p, r, a, b, boro in section_index:
        sections[(r, boro)].append((p, a, b))
    allp = _load()
    out, index = {}, []
    for key in sorted(allp):
        path, html = stretch_page(allp[key], allp, road_pages, ward_paths, sections)
        out[path] = html
        index.append((path, key[0], key[1]))
    return out, index
