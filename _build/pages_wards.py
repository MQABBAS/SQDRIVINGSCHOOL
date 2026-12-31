"""Council wards: one road guide per ward that has enough recorded data of its own, compared with the rest of its council.

Sources, all open data held in _build/data/inventory/:
  gm_collisions.csv        DfT road safety data, 2021 to 2025
  gm_aadf.csv              DfT road traffic counts
  gm_point_sectors.csv     the postcode sector, ward and council of each collision and count point (looked up on postcodes.io)
A ward only gets a page when it passes EARNS. Advice is chosen from the ward's own figures.
"""
import csv, os, re, math, collections
from hub_shell import *
import pages_road_data as RD
import pages_road_sections as RS
import pages_sectors as SECT

HERE = RD.HERE
N, F, SIDE = RD.N, RD.F, RD.SIDE
SRC = [("Department for Transport — Road safety data", "https://www.data.gov.uk/dataset/cb7ae6f0-4be6-4935-9277-47e5ce24a11f/road-accidents-safety-data"),
       ("Department for Transport — Road traffic statistics", "https://roadtraffic.dft.gov.uk/"),
       ("Office for National Statistics — ward names and boundaries, via postcodes.io", "https://postcodes.io/"),
       ("GOV.UK — The Highway Code", "https://www.gov.uk/guidance/the-highway-code")]
BANDS = SECT.BANDS
sl = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and").replace("'", "")).strip("-")
slug = lambda w: f"{sl(w['council'])}-{sl(w['ward'])}"


def _load():
    where = {r["key"]: r for r in csv.DictReader(open(os.path.join(HERE, "gm_point_sectors.csv"), encoding="utf-8"))}
    W = collections.defaultdict(lambda: dict(cols=[], pts=[], sectors=collections.Counter(), xy=[]))
    for c in csv.DictReader(open(os.path.join(HERE, "gm_collisions.csv"), encoding="utf-8-sig")):
        w = where.get("c:" + c["collision_index"])
        if w and w["ward"] and w["council"]:
            s = W[(w["council"], w["ward"])]
            s["cols"].append(c); s["sectors"][w["sector"]] += 1
            s["xy"].append((F(c["location_easting_osgr"]), F(c["location_northing_osgr"])))
    latest = {}
    for r in csv.DictReader(open(os.path.join(HERE, "gm_aadf.csv"), encoding="utf-8-sig")):
        if r["count_point_id"] not in latest or int(r["year"]) > int(latest[r["count_point_id"]]["year"]):
            latest[r["count_point_id"]] = r
    for pid, r in latest.items():
        w = where.get("p:" + pid)
        if w and r["road_name"] not in ("U", "C") and (w["council"], w["ward"]) in W:
            W[(w["council"], w["ward"])]["pts"].append(r)
    for (council, ward), s in W.items():
        s["council"], s["ward"] = council, ward
        s["e"] = sum(x for x, _ in s["xy"]) / len(s["xy"]); s["n"] = sum(y for _, y in s["xy"]) / len(s["xy"])
        s["f"] = SECT._facts(s)
    return list(W.values())


def EARNS(w):
    """Thirty or more recorded collisions: enough for the shares on the page to mean something."""
    return len(w["cols"]) >= 30


def _vs(mine, theirs, unit="%"):
    d = mine - theirs
    if abs(d) < 3:
        return "about the same as"
    return f"{abs(d):.0f} points {'above' if d > 0 else 'below'}"


def ward_page(w, wards, cavg, sector_paths, road_pages):
    ward, council, f = w["ward"], w["council"], w["f"]
    nm = f"{ward} ward"
    path = f"wards/{slug(w)}.html"
    yrs = sorted(f["cy"])
    same = sorted((x for x in wards if x["council"] == council), key=lambda x: -x["f"]["n"])
    rank = [x["ward"] for x in same].index(ward) + 1
    avg = cavg[council]
    centres = sorted(((RS.MILES((w["e"], w["n"]), (c["e"], c["n"])), k, c["name"]) for k, c in RS.CENTRES.items()))[:3]
    hoods = sorted(((RS.MILES((w["e"], w["n"]), (h["e"], h["n"])), k, h["name"]) for k, h in RS.HOODS.items()))[:4]
    near = sorted((x for x in wards if x is not w), key=lambda x: math.hypot(x["e"] - w["e"], x["n"] - w["n"]))[:6]
    secs = [(s, k) for s, k in w["sectors"].most_common(8) if k >= max(2, 0.04 * f["n"])]
    sec_rows = "".join(f"<tr><td><b>{f'<a href=\"../{sector_paths[s]}\">{s}</a>' if s in sector_paths else s}</b></td><td>{k}</td><td>{100 * k / f['n']:.0f}%</td></tr>" for s, k in secs)
    rd_rows = "".join(f"<tr><td><b>{f'<a href=\"../{road_pages[r]}\">{r}</a>' if r in road_pages else r}</b></td><td>{k}</td></tr>" for r, k in f["roads"].most_common(6))
    other = f["n"] - sum(f["roads"].values())
    lim_rows = "".join(f"<tr><td><b>{k} mph</b></td><td>{v}</td><td>{100 * v / sum(f['limits'].values()):.0f}%</td></tr>" for k, v in sorted(f["limits"].items(), key=lambda x: int(x[0])))
    band_rows = "".join(f"<tr><td><b>{b[0]}</b></td><td>{v}</td><td>{100 * v / f['hours']:.0f}%</td></tr>" for b, v in zip(BANDS, f["band"])) if f["hours"] else ""
    pts = sorted((r for r in w["pts"] if int(r["year"]) >= 2021), key=lambda r: -F(r["all_motor_vehicles"]))[:6]
    pt_rows = "".join(f"<tr><td><b>{(lambda t: f'<a href=\"../{RS.PID_PATH[r['count_point_id']]}\">{t}</a>' if r['count_point_id'] in RS.PID_PATH else t)(r['road_name'] + ': ' + RD._link(r))}</b></td><td>{N(F(r['all_motor_vehicles']))}</td><td>{r['year']}</td></tr>" for r in pts)
    advice = SECT._advice(nm, f)
    cmp_rows = "".join(f"<tr><td><b>{lab}</b></td><td>{a:.0f}%</td><td>{b:.0f}%</td></tr>" for lab, a, b in
                       [("At or near a junction", f["junc"] or 0, avg["junc"]), ("On a numbered A or B road", f["numbered"], avg["numbered"]), ("In darkness", f["dark"], avg["dark"]),
                        ("On a wet or damp road", f["wet"], avg["wet"]), ("At a weekend", f["weekend"], avg["weekend"]), ("Death or serious injury", 100 * f["serious"] / f["n"], avg["serious"])])
    big = max([("at or near a junction", (f["junc"] or 0) - avg["junc"]), ("on numbered A or B roads", f["numbered"] - avg["numbered"]), ("in darkness", f["dark"] - avg["dark"]),
               ("on wet or damp roads", f["wet"] - avg["wet"]), ("at weekends", f["weekend"] - avg["weekend"])], key=lambda x: abs(x[1]))
    stand = (f"The widest gap from the {council} average is the share {big[0]}: {abs(big[1]):.0f} points {'higher' if big[1] > 0 else 'lower'} here." if abs(big[1]) >= 5
             else f"No share here is more than a few points from the {council} average, so {nm} is typical of the borough.")
    peak = max(zip(f["band"], BANDS))[1][0].lower() if f["hours"] else ""
    body = f"""<p class="lead">{ward} is a council ward in {council}. This guide sets out where and when collisions have been recorded on its roads, how that compares with the rest of {council}, and what it means if you are learning to drive here.</p>
<h2>Reported collisions in {nm}, {yrs[0]} to {yrs[-1]}</h2>
<p>Police recorded <b>{f['n']}</b> injury collisions in {nm} in these years, {f['serious']} of them involving a death or serious injury. That is the {'highest' if rank == 1 else f'{rank}{"th" if 4 <= rank % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(rank % 10, "th")} highest'} count of the {len(same)} {council} wards on this site. Wards with main roads, a town centre or a motorway junction always record more, so the count shows where care is needed, not that the ward is unsafe.</p>
{SECT._bars(yrs, [f['cy'][y] for y in yrs], f"Reported injury collisions in {nm} by year", f"Reported injury collisions in {nm}, {council}, by year. Source: Department for Transport road safety data.")}
<h2>{ward} compared with {council}</h2>
<p>{stand}</p>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Share of collisions</th><th>{ward}</th><th>{council} average</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>
<h2>Which roads</h2>
<p>{sum(f['roads'].values())} of the {f['n']} were on a numbered road and {other} on other streets.</p>
{f'<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Road</th><th>Reported collisions</th></tr></thead><tbody>{rd_rows}</tbody></table></div>' if rd_rows else ''}
{f'<h2>Postcode sectors in {nm}</h2><p>The collisions fell in these postcode sectors. Each linked sector has its own street list.</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Sector</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{sec_rows}</tbody></table></div>' if sec_rows else ''}
<h2>When they happen</h2>
<p>{f"The largest share was in the {peak.split(',')[0]}. " if peak else ""}{f['weekend']:.0f}% were at a weekend, {f['dark']:.0f}% in darkness and {f['wet']:.0f}% on a wet or damp road.</p>
{f'<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Time of day</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{band_rows}</tbody></table></div>' if band_rows else ''}
<h2>Speed limits where they happened</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{lim_rows}</tbody></table></div>
{f'<h2>Traffic counts in {nm}</h2><p>The Department for Transport counts traffic at these points in the ward.</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Section</th><th>Vehicles a day</th><th>Year</th></tr></thead><tbody>{pt_rows}</tbody></table></div>' if pt_rows else ''}
<h2>What this means for a learner in {ward}</h2>
{"".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice) or '<p>Nothing in the figures marks this ward out. Plan ahead, keep a safe gap and read every sign.</p>'}
<h2>Nearest driving test centres</h2>
<ul>{"".join(f'<li><a href="../test-routes/{k}-driving-test-routes.html">{c}</a>: about {d:.1f} miles in a straight line from the middle of the ward</li>' for d, k, c in centres)}</ul>
<h2>Driving lessons in {ward}</h2>
<p>We pick up from any address in {nm}. Lessons start on quieter streets and build up to the roads above, and each skill is marked in your free DriveSQ Student Portal so you can see your progress.</p>
<div class="hero__badges">{"".join(f'<a class="chip{" chip--red" if i == 0 else ""}" href="../driving-lessons/{k}.html">Lessons in {h}</a>' for i, (_, k, h) in enumerate(hoods))}</div>
<h3>Neighbouring wards</h3><div class="hero__badges">{"".join(f'<a class="chip" href="{slug(x)}.html">{x["ward"]}{"" if x["council"] == council else ", " + x["council"]}</a>' for x in near)}</div>
<p class="mt-2"><a href="../wards.html">All Greater Manchester wards →</a></p>"""
    top_road = f["roads"].most_common(1)
    faqs = [(f"Do you give driving lessons in {nm}?", f"Yes. SQ Driving School picks up from any address in {ward}, {council}, for manual and automatic lessons at £35 an hour."),
            (f"Which driving test centre is nearest to {ward}?", f"{centres[0][2]}, about {centres[0][0]:.1f} miles from the middle of the ward in a straight line, then {centres[1][2]}."),
            (f"How many collisions are recorded in {nm}?", f"Police recorded {f['n']} injury collisions between {yrs[0]} and {yrs[-1]}" + (f", {top_road[0][1]} of them on the {top_road[0][0]}" if top_road else "") + ", according to Department for Transport data."),
            (f"How does {ward} compare with the rest of {council}?", stand)]
    stats = [(str(f["n"]), f"reported collisions, {yrs[0]} to {yrs[-1]}"), (f"{rank} of {len(same)}", f"among {council} wards"), (f"{centres[0][0]:.1f} mi", f"to {centres[0][2]} test centre"), ("£35", "per hour")]
    keys = [f"{ward} is a council ward in {council}.", f"{f['n']} reported collisions in five years, {f['numbered']:.0f}% on numbered roads.", stand, f"Nearest test centre: {centres[0][2]}."] + [t for t, _ in advice[:1]]
    desc = f"Road guide to {nm}, {council}: where and when its {f['n']} reported collisions happened, how it compares with the borough, and driving lessons from £35 an hour."
    title = f"{ward} Ward, {council}: Road Guide for Learners"
    return path, shell(path, title if len(title) <= 60 else f"{ward} Ward Road Guide for Learners", "Council ward", [("Wards", "wards.html"), (ward, path)],
                       f"Learning to drive in {nm}, {council}.", desc, stats, keys, body, faqs, SRC,
                       [("driving-lessons-manchester.html", "Manchester", "Driving lessons in Manchester", "Prices, every area and the learner planner."),
                        ("knowledge/how-many-driving-lessons-do-i-need.html", "Guide", "How many lessons do I need?", "What the research found and what it costs."),
                        ("postcode-checker.html", "Tool", "Postcode checker", "Check your full postcode for offers.")],
                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


def all_pages(sector_index, road_index):
    sector_paths = {s: p for p, s, _ in sector_index}
    road_pages = {r: p for p, r, _ in road_index}
    wards = [w for w in _load() if EARNS(w)]
    cavg = {}
    for council in {w["council"] for w in wards}:
        ws = [w for w in wards if w["council"] == council]
        tot = sum(w["f"]["n"] for w in ws)
        mean = lambda k: sum((w["f"][k] or 0) * w["f"]["n"] for w in ws) / tot
        cavg[council] = dict(junc=mean("junc"), numbered=mean("numbered"), dark=mean("dark"), wet=mean("wet"), weekend=mean("weekend"), serious=100 * sum(w["f"]["serious"] for w in ws) / tot)
    out, index = {}, []
    for w in sorted(wards, key=lambda w: (w["council"], w["ward"])):
        path, html = ward_page(w, wards, cavg, sector_paths, road_pages)
        out[path] = html
        index.append((path, w["ward"], w["council"]))
    groups = collections.defaultdict(list)
    for p, ward, council in index:
        groups[council].append((p, ward))
    secs = "".join(f'<section class="section--tight"><div class="container"><h2>{g} wards</h2><div class="hero__badges">' + "".join(f'<a class="chip" href="{p}">{wd}</a>' for p, wd in ps) + "</div></div></section>" for g, ps in sorted(groups.items()))
    desc = f"Road guides to {len(index)} council wards across the ten boroughs of Greater Manchester: where and when collisions are recorded, compared with each borough's average."
    body = page_hero("Wards", "Road guides to every Greater Manchester ward.", desc, ["Wards"], "",
                     f'<div class="article-meta" data-reveal="up"><span class="rx-badge"><i></i>Wards</span><span>Updated {UPDATED}</span><span>By SQ Driving School · part of DriveSQ</span></div>')
    body += secs + booking_block().replace('href="../', 'href="') + cta("") + '<link rel="stylesheet" href="assets/css/research.css"><script src="assets/js/research.js" defer></script>'
    sch = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Road guides to Greater Manchester council wards", "description": desc, "url": f"{SITE}/wards.html"}]
    out["wards.html"] = page("wards.html", "Greater Manchester Ward Road Guides for Learners | SQ", desc, body, "", active="areas.html", schema=sch)
    return out, index
