"""Local road guides for suburbs and villages that have no lessons page of their own.

Ordnance Survey Open Names lists 861 settlements in Greater Manchester. About 190 already have a page under
driving-lessons/. This module writes a measured guide for each of the others that EARNS one: reported collisions within
800 m (DfT road safety data, 2021 to 2025), named streets within 500 m (OS Open Names) and traffic counts within 1 km
(DfT road traffic statistics). Towns and cities are left out: they have their own pages. Nothing here is a copy of a
neighbouring page: every figure is measured from the place's own map position, and each page compares itself with
the measured places nearest to it.
"""
import os, re, math, glob, collections
from hub_shell import *
import pages_road_data as RD
import pages_road_sections as RS
import pages_sectors as PS
import pages_driving_to as DTO

N, F, SIDE, SRC = RD.N, RD.F, RD.SIDE, PS.SRC
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = {"Suburban Area": "suburb", "Village": "village", "Hamlet": "hamlet", "Other Settlement": "settlement"}
SKIP = {"University", "Infirmary"}                      # OS names for parts of the city that are not places people search for
RAD, MIN_COLS, MIN_STREETS = 800, 20, 12
slugify = DTO.slugify
_ord = DTO._ord
bare = lambda t: re.sub(r"[^a-z]", "", t.lower())


def _load():
    rows, measure = DTO._measurer()
    taken = {bare(h["name"]) for h in RS.HOODS.values()} | {bare(os.path.basename(f)[:-5]) for f in glob.glob(os.path.join(ROOT, "driving-lessons", "*.html"))}
    hxy = [(h["e"], h["n"]) for h in RS.HOODS.values()]
    roads = [(F(r["x"]), F(r["y"]), r["name"]) for r in rows if r["local_type"] == "Named Road"]
    out = []
    for r in rows:
        if r["local_type"] not in TYPES or r["name"] in SKIP or bare(r["name"]) in taken:
            continue
        e, n = F(r["x"]), F(r["y"])
        if any(math.hypot(e - x, n - y) <= 500 for x, y in hxy):
            continue                                    # an existing lessons page already covers this spot
        p = measure(re.sub(r"\bHI(?=[a-z])", "Hi", r["name"]), "hood", TYPES[r["local_type"]], r["district"], e, n, r["district"], r["postcode_district"], RAD)
        p["streets"] = sorted({nm for x, y, nm in roads if abs(x - e) <= 500 and abs(y - n) <= 500 and math.hypot(x - e, y - n) <= 500})
        if len(p["cols"]) >= MIN_COLS and len(p["streets"]) >= MIN_STREETS:
            out.append(p)
    out.sort(key=lambda p: -len(p["cols"]))
    keep = []
    for p in out:                                       # two names for one spot: keep the one with more data
        if not any(math.hypot(p["e"] - o["e"], p["n"] - o["n"]) <= 400 for o in keep):
            keep.append(p)
    seen = collections.Counter(slugify(p["name"]) for p in keep)
    for p in keep:
        p["slug"] = slugify(p["name"]) + ("-" + slugify(p["council"]) if seen[slugify(p["name"])] > 1 else "")
    assert len({p["slug"] for p in keep}) == len(keep)
    return keep


path_of = lambda p: f"neighbourhoods/driving-lessons-{p['slug']}.html"


def place_page(p, places, sector_paths, district_codes, road_pages, ward_paths):
    f = PS._facts(p)
    path, nm, boro = path_of(p), p["name"], p["council"]
    full = f"{nm}, {boro}"
    yrs = sorted(f["cy"])
    centres = sorted(((RS.MILES((p["e"], p["n"]), (x["e"], x["n"])), k, x["name"]) for k, x in RS.CENTRES.items()))[:3]
    hoods = sorted(((RS.MILES((p["e"], p["n"]), (h["e"], h["n"])), k, h["name"]) for k, h in RS.HOODS.items()))[:4]
    near = sorted((o for o in places if o is not p), key=lambda o: math.hypot(o["e"] - p["e"], o["n"] - p["n"]))[:5]
    inb = sorted((o for o in places if o["council"] == boro), key=lambda o: -len(o["cols"]))
    rank = inb.index(p) + 1
    rd_rows = "".join(f"<tr><td><b>{f'<a href=\"../{road_pages[r]}\">{r}</a>' if r in road_pages else r}</b></td><td>{k}</td><td>{100 * k / f['n']:.0f}%</td></tr>" for r, k in f["roads"].most_common(5))
    band_rows = "".join(f"<tr><td><b>{b}</b></td><td>{v}</td><td>{100 * v / f['hours']:.0f}%</td></tr>" for (b, _, _), v in zip(PS.BANDS, f["band"])) if f["hours"] else ""
    lim_rows = "".join(f"<tr><td><b>{k} mph</b></td><td>{v}</td><td>{100 * v / sum(f['limits'].values()):.0f}%</td></tr>" for k, v in sorted(f["limits"].items(), key=lambda x: int(x[0])))
    pt_rows = "".join(f"<tr><td><b>{(lambda t: f'<a href=\"../{RS.PID_PATH[r['count_point_id']]}\">{t}</a>' if r['count_point_id'] in RS.PID_PATH else t)(r['road_name'] + ': ' + RD._link(r))}</b></td><td>{N(F(r['all_motor_vehicles']))}</td></tr>" for r in p["pts"])
    ward_rows = "".join(f"<tr><td><b>{f'<a href=\"../{ward_paths[k]}\">{k[1]}</a>' if k in ward_paths else k[1]}</b></td><td>{k[0]}</td><td>{v}</td></tr>" for k, v in p["wards"].most_common(4) if v >= 2)
    cmp_rows = "".join(f"<tr><td><b>{o['name'] if o is p else '<a href=' + chr(34) + os.path.basename(path_of(o)) + chr(34) + '>' + o['name'] + '</a>'}</b></td><td>{RS.MILES((p['e'], p['n']), (o['e'], o['n'])):.1f} mi</td><td>{len(o['cols'])}</td><td>{100 * PS._facts(o)['serious'] / len(o['cols']):.0f}%</td><td>{len(o['streets'])}</td></tr>" for o in [p] + near)
    advice = PS._advice(nm, f)
    dist_link = f'<a href="../postcodes/{p["dist"].lower()}.html">{p["dist"]}</a>' if p["dist"] in district_codes else p["dist"]
    where_link = (f'<a href="../{sector_paths[p["sector"]]}">{p["sector"]}</a>' if p["sector"] in sector_paths else p["sector"]) if p["sector"] else ""
    peak = max(zip(f["band"], PS.BANDS))[1][0].lower().split(",")[0] if f["hours"] else ""
    top = f["roads"].most_common(1)[0] if f["roads"] else None
    lim = max(f["limits"].items(), key=lambda x: x[1])
    lim_share = 100 * lim[1] / sum(f["limits"].values())
    mine_s = 100 * f["serious"] / f["n"]
    # an opening built from this place's own figures, so no two read alike
    shape = (f"Its roads are mostly {lim[0]} mph: {lim_share:.0f}% of the recorded collisions were on a road with that limit." if lim_share >= 60 else
             f"It has a mix of limits: the most common where collisions were recorded is {lim[0]} mph ({lim_share:.0f}%).")
    main = (f"The road that shapes driving here is the {top[0]}, where {top[1]} of the {f['n']} recorded collisions happened." if top and top[1] >= 0.3 * f["n"] and not top[0].startswith("U") else
            f"No single main road dominates: the recorded collisions are spread across {len(f['roads'])} roads." if len(f["roads"]) > 1 else "Most of what is recorded here is on local streets rather than a numbered road.")
    busy = (f"The busiest counted road within a kilometre is the {p['pts'][0]['road_name']} ({RD._link(p['pts'][0])}), carrying about {N(F(p['pts'][0]['all_motor_vehicles']))} vehicles a day." if p["pts"] else "There is no Department for Transport count point within a kilometre, which usually means quieter local roads.")
    stand = f"Of the {len(inb)} {boro} neighbourhoods with a guide here, {nm} has the {'most' if rank == 1 else 'fewest' if rank == len(inb) else _ord(rank) + ' most'} recorded collisions within {RAD} metres." if len(inb) > 1 else ""
    body = f"""<p class="lead">{nm} is a {p['label']} in {boro}, in the {dist_link} postcode district{f' (sector {where_link})' if where_link else ''}. {shape} {main}</p>
<h2>Learning to drive in {nm}</h2>
<p>{busy} {stand}</p>
<p>Lessons start on the quieter streets listed below and build up to the busier roads nearby once the basics are steady. Manual and automatic lessons are £35 an hour with door-to-door pick-up, and each skill is marked in your free DriveSQ Student Portal.</p>
<h2>Streets within 500 metres</h2>
<p>Ordnance Survey lists {len(p['streets'])} named streets within 500 metres of the centre of {nm}{', including:' if len(p['streets']) > 30 else ':'}</p>
<p style="columns:2;column-gap:2em;font-size:.95em">{"<br>".join(p['streets'][:30])}</p>
{f'<h2>How busy the nearby roads are</h2><p>Department for Transport traffic counts within one kilometre, most recent year:</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Section</th><th>Vehicles a day</th></tr></thead><tbody>{pt_rows}</tbody></table></div>' if pt_rows else ''}
<h2>Reported collisions within {RAD} metres, {yrs[0]} to {yrs[-1]}</h2>
<p>Police recorded <b>{f['n']}</b> injury collisions within {RAD} metres of {nm} in these years, {f['serious']} of them ({mine_s:.0f}%) involving a death or serious injury. {f['dark']:.0f}% were in darkness, {f['wet']:.0f}% on a wet or damp road and {f['weekend']:.0f}% at a weekend{f', and the largest share was in the {peak}' if peak else ''}. Busier places record more, so read this as where to take care, not as a rating of {nm}.</p>
{PS._bars(yrs, [f['cy'][y] for y in yrs], f"Reported injury collisions within {RAD} metres of {full} by year", f"Reported injury collisions within {RAD} metres of {full} by year. Source: Department for Transport road safety data.")}
{f'<h3>Which roads</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Road</th><th>Reported collisions</th><th>Share</th></tr></thead><tbody>{rd_rows}</tbody></table></div>' if rd_rows else ''}
{f'<h3>Which wards</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Ward</th><th>Council</th><th>Collisions</th></tr></thead><tbody>{ward_rows}</tbody></table></div>' if ward_rows else ''}
{f'<h3>Time of day</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Time</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{band_rows}</tbody></table></div>' if band_rows else ''}
<h3>Speed limits</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{lim_rows}</tbody></table></div>
<h2>What the figures mean for a learner in {nm}</h2>
{"".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice) or '<p>Nothing in the figures marks these roads out. Plan ahead, keep a safe gap and read every sign.</p>'}
<h2>{nm} and the places around it</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Place</th><th>Distance</th><th>Collisions within {RAD} m</th><th>Death or serious injury</th><th>Streets within 500 m</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>
<h2>Nearest driving test centres</h2>
<ul>{"".join(f'<li><a href="../test-routes/{k}-driving-test-routes.html">{x}</a>: about {d:.1f} miles in a straight line</li>' for d, k, x in centres)}</ul>
<h2>Driving lessons in and around {nm}</h2>
<div class="hero__badges">{f'<a class="chip chip--red" href="../postcodes/{p["dist"].lower()}.html">Driving lessons in {p["dist"]}</a>' if p['dist'] in district_codes else ''}{"".join(f'<a class="chip" href="../driving-lessons/{k}.html">{h}</a>' for _, k, h in hoods)}</div>
<p class="mt-2"><a href="../neighbourhoods.html">All local road guides →</a></p>"""
    faqs = [(f"Do you give driving lessons in {nm}?", f"Yes. SQ Driving School picks up in {nm} and across {boro}, for manual and automatic lessons at £35 an hour."),
            (f"Which driving test centre is nearest to {nm}?", f"{centres[0][2]}, about {centres[0][0]:.1f} miles away in a straight line, then {centres[1][2]} at about {centres[1][0]:.1f} miles."),
            (f"How busy are the roads in {nm}?", busy),
            (f"Where are collisions recorded in {nm}?", f"Police recorded {f['n']} injury collisions within {RAD} metres between {yrs[0]} and {yrs[-1]}." + (f" The road with the most was the {top[0]}." if top and not top[0].startswith('U') else "") + (f" The largest share was in the {peak}." if peak else ""))]
    stats = [(str(len(p["streets"])), "streets within 500 m"), (str(f["n"]), f"reported collisions within {RAD} m"), (f"{centres[0][0]:.1f} mi", f"to {centres[0][2]} test centre"), ("£35", "per hour")]
    keys = [f"{nm} is in {boro} ({p['dist']}).", f"{f['n']} reported collisions within {RAD} metres in five years.", f"Nearest test centre: {centres[0][2]}."] + ([stand] if stand else []) + [t for t, _ in advice[:1]]
    desc = f"Driving lessons in {full} from £35 an hour. Local road guide: {len(p['streets'])} streets, traffic counts, where collisions happen and the nearest test centres."
    title = next(t for t in (f"Driving Lessons in {full}: Local Road Guide", f"Driving Lessons in {full}", f"Driving Lessons in {nm}") if len(t) <= 62 or t == f"Driving Lessons in {nm}")
    return path, shell(path, title, "Local road guide", [("Local road guides", "neighbourhoods.html"), (nm, path)], f"Driving lessons in {full}: the roads around you.", desc, stats, keys, body, faqs, SRC,
                       [("driving-lessons-manchester.html", "Manchester", "Driving lessons in Manchester", "Prices, every area and the learner planner."),
                        ("knowledge/how-many-driving-lessons-do-i-need.html", "Guide", "How many lessons do I need?", "What the research found and what it costs."),
                        ("driving-quiz.html", "Quiz", "Driving quizzes by topic", "A question, the answer and the rule.")],
                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


def all_pages(sector_index, district_codes, road_index, ward_index):
    sector_paths = {s: p for p, s, _ in sector_index}
    road_pages = {r: p for p, r, _ in road_index}
    ward_paths = {(council, ward): p for p, ward, council in ward_index}
    places = _load()
    out = dict(place_page(p, places, sector_paths, district_codes, road_pages, ward_paths) for p in places)
    groups = collections.defaultdict(list)
    for p in sorted(places, key=lambda p: p["name"]):
        groups[p["council"]].append(p)
    body = f"""<p class="lead">{len(places)} local road guides for the suburbs and villages of Greater Manchester, each measured from the place's own map position: its streets, its traffic counts and where collisions have been recorded.</p>
{"".join(f'<h2>{g}</h2><div class="hero__badges">' + "".join(f'<a class="chip" href="{path_of(p)}">{p["name"]}</a>' for p in ps) + '</div>' for g, ps in sorted(groups.items()))}
<h2>How these are measured</h2>
<p>Streets are the named roads within 500 metres in Ordnance Survey Open Names. Collisions are police-reported injury collisions from 2021 to 2025 in Department for Transport road safety data, within {RAD} metres. Traffic counts are the Department for Transport's count points within one kilometre. A place needs at least {MIN_COLS} recorded collisions and {MIN_STREETS} named streets to get a guide, and places that already have a lessons page are not repeated here.</p>
<p><a href="areas.html">All areas →</a> · <a href="wards.html">Ward guides →</a> · <a href="postcodes.html">Postcode guides →</a></p>"""
    faqs = [("Why is my neighbourhood not listed?", f"Either it already has its own lessons page under the areas list, or fewer than {MIN_COLS} collisions were recorded around it in five years, which leaves too little to say that is specific to it. We still teach there."),
            ("Does a high collision count mean a place is dangerous?", "No. Busier places record more collisions because more people pass through. The figures show where to take extra care.")]
    out["neighbourhoods.html"] = shell("neighbourhoods.html", "Local Road Guides: Greater Manchester Suburbs and Villages", "Local road guide", [("Local road guides", "neighbourhoods.html")],
                                       "Local road guides for Greater Manchester.", f"{len(places)} measured road guides for Greater Manchester suburbs and villages: streets, traffic counts, collision records and nearest test centres.",
                                       [(str(len(places)), "guides"), (str(len(groups)), "boroughs"), (f"{RAD} m", "collision range"), ("£35", "per hour")],
                                       [f"{len(places)} guides, each measured from the place's own position.", "Sources: Ordnance Survey and the Department for Transport."], body, faqs, SRC,
                                       [("areas.html", "Areas", "All areas", "Every town and neighbourhood."), ("wards.html", "Wards", "Ward guides", "Road guides by council ward."), ("roads.html", "Roads", "Road guides", "Every numbered road.")],
                                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)
    return out, [(path_of(p), p["name"], p["council"]) for p in places]
