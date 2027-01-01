"""Roads around secondary schools: the school-run guide.

One page per secondary school in Ordnance Survey Open Names that EARNS it: at least 15 police-reported injury
collisions within 500 m (DfT road safety data, 2021 to 2025) and 8 named streets within 400 m. What makes these pages
different from every other guide on the site is the school-run measure: the share of weekday collisions recorded
between 8 and 9 in the morning and 3 and 4.30 in the afternoon, set against the Greater Manchester figure.
Primary schools are left out on purpose: there are 871 and most have too little recorded around them to say
anything specific.
"""
import os, re, math, collections
from hub_shell import *
import pages_road_data as RD
import pages_road_sections as RS
import pages_sectors as PS
import pages_driving_to as DTO

N, F, SIDE, SRC = RD.N, RD.F, RD.SIDE, PS.SRC
_ord, slugify = DTO._ord, DTO.slugify
HC = [("Rule 208", "Drive slowly and be particularly aware of young cyclists and pedestrians near schools. In some places a flashing amber signal below the School warning sign tells you there may be children crossing ahead."),
      ("Rule 209", "Drive carefully and slowly when passing a stationary bus showing a School Bus sign, as children may be getting on or off."),
      ("Rule 210", "You must stop when a school crossing patrol shows a Stop for children sign."),
      ("Rule 243", "Do not stop or park near a school entrance. Rule 238 adds that you must not wait or park, or stop to set down and pick up passengers, on school entrance markings when upright signs show a prohibition of stopping.")]


def _mins(c):
    m = re.match(r"(\d\d?):(\d\d)", c.get("time") or "")
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def _run(cols):
    """(weekday collisions with a time, of those in the morning run, in the afternoon run)."""
    wk = [t for c in cols if c["day_of_week"] in ("2", "3", "4", "5", "6") for t in [_mins(c)] if t is not None]
    return len(wk), sum(480 <= t < 540 for t in wk), sum(900 <= t < 990 for t in wk)


def _load(taken):
    rows, measure = DTO._measurer()
    import csv
    allc = [c for c in csv.DictReader(open(os.path.join(RD.HERE, "gm_collisions.csv"), encoding="utf-8-sig"))]
    gm = _run(allc)
    out = []
    for r in rows:
        if "Secondary Education" not in r["local_type"] or "Further Education" in r["local_type"]:
            continue
        e, n = F(r["x"]), F(r["y"])
        nm = r["name"]
        if any(math.hypot(x - e, y - n) <= 250 for x, y in taken) or any(o["norm"] == re.sub(r"^the ", "", nm.lower()) or math.hypot(o["e"] - e, o["n"] - n) <= 250 for o in out):
            continue
        p = measure(nm, "school", "secondary school", r["district"], e, n, r["district"], r["postcode_district"], 500)
        if DTO.EARNS(p):
            p["run"] = _run(p["cols"])
            out.append(p)
    seen = collections.Counter(p["slug"] for p in out)
    for p in out:
        if seen[p["slug"]] > 1:
            p["slug"] += "-" + slugify(p["council"])
    assert len({p["slug"] for p in out}) == len(out)
    return out, gm


path_of = lambda p: f"schools/roads-around-{p['slug']}.html"


def school_page(p, places, gm, sector_paths, district_codes, road_pages, ward_paths):
    f = PS._facts(p)
    path, nm, boro = path_of(p), p["name"], p["council"]
    yrs = sorted(f["cy"])
    wk, am, pm = p["run"]
    share, gshare = 100 * (am + pm) / wk if wk else 0, 100 * (gm[1] + gm[2]) / gm[0]
    centres = sorted(((RS.MILES((p["e"], p["n"]), (x["e"], x["n"])), k, x["name"]) for k, x in RS.CENTRES.items()))[:3]
    hoods = sorted(((RS.MILES((p["e"], p["n"]), (h["e"], h["n"])), k, h["name"]) for k, h in RS.HOODS.items()))[:4]
    near = sorted((o for o in places if o is not p), key=lambda o: math.hypot(o["e"] - p["e"], o["n"] - p["n"]))[:5]
    inb = sorted((o for o in places if o["council"] == boro), key=lambda o: -len(o["cols"]))
    rank = inb.index(p) + 1
    rd_rows = "".join(f"<tr><td><b>{f'<a href=\"../{road_pages[r]}\">{r}</a>' if r in road_pages else r}</b></td><td>{k}</td><td>{100 * k / f['n']:.0f}%</td></tr>" for r, k in f["roads"].most_common(5))
    band_rows = "".join(f"<tr><td><b>{b}</b></td><td>{v}</td><td>{100 * v / f['hours']:.0f}%</td></tr>" for (b, _, _), v in zip(PS.BANDS, f["band"])) if f["hours"] else ""
    lim_rows = "".join(f"<tr><td><b>{k} mph</b></td><td>{v}</td><td>{100 * v / sum(f['limits'].values()):.0f}%</td></tr>" for k, v in sorted(f["limits"].items(), key=lambda x: int(x[0])))
    pt_rows = "".join(f"<tr><td><b>{(lambda t: f'<a href=\"../{RS.PID_PATH[r['count_point_id']]}\">{t}</a>' if r['count_point_id'] in RS.PID_PATH else t)(r['road_name'] + ': ' + RD._link(r))}</b></td><td>{N(F(r['all_motor_vehicles']))}</td></tr>" for r in p["pts"])
    ward_rows = "".join(f"<tr><td><b>{f'<a href=\"../{ward_paths[k]}\">{k[1]}</a>' if k in ward_paths else k[1]}</b></td><td>{k[0]}</td><td>{v}</td></tr>" for k, v in p["wards"].most_common(3) if v >= 2)
    sh = lambda o: f"{100 * (o['run'][1] + o['run'][2]) / o['run'][0]:.0f}%" if o["run"][0] else "n/a"
    cmp_rows = "".join(f"<tr><td><b>{o['name'] if o is p else '<a href=' + chr(34) + os.path.basename(path_of(o)) + chr(34) + '>' + o['name'] + '</a>'}</b></td><td>{RS.MILES((p['e'], p['n']), (o['e'], o['n'])):.1f} mi</td><td>{len(o['cols'])}</td><td>{sh(o)}</td></tr>" for o in [p] + near)
    advice = PS._advice(f"the roads around {nm}", f)
    dist_link = f'<a href="../postcodes/{p["dist"].lower()}.html">{p["dist"]}</a>' if p["dist"] in district_codes else p["dist"]
    where_link = (f'<a href="../{sector_paths[p["sector"]]}">{p["sector"]}</a>' if p["sector"] in sector_paths else p["sector"]) if p["sector"] else ""
    verdict = ("well above" if share >= gshare + 8 else "above" if share >= gshare + 3 else "well below" if share <= gshare - 8 else "below" if share <= gshare - 3 else "close to")
    reading = {"well above": "The school run stands out here. If you can choose, book early lessons outside those hours, then come back at school-run time once you are confident, because your test could fall then.",
               "above": "The school run shows in the figures here. Expect parked cars on both sides, children crossing between them and drivers stopping without warning.",
               "close to": "The school run here looks much like the rest of Greater Manchester: busier, slower and less predictable for about an hour each end of the school day.",
               "below": "The school-run hours are quieter in the records here than across Greater Manchester. That is no reason to relax: the road still fills with children twice a day.",
               "well below": "Most of what is recorded here happens outside school-run hours, which points to the main roads nearby, not the school gate, as the place to take most care."}[verdict]
    split = (f"Of those, {am} {'was' if am == 1 else 'were'} in the morning and {pm} in the afternoon." if am + pm else "")
    small = " With so few collisions, one or two either way moves the percentage a lot, so treat it as a pointer, not a measurement." if wk < 30 else ""
    stand = f"Of the {len(inb)} {boro} secondary schools with a guide here, it has the {'most' if rank == 1 else 'fewest' if rank == len(inb) else _ord(rank) + ' most'} recorded collisions within 500 metres." if len(inb) > 1 else ""
    body = f"""<p class="lead">{nm} is a secondary school in {boro}, in the {dist_link} postcode district{f' (sector {where_link})' if where_link else ''}. This guide is about the roads around it, for learners who drive past at school-run time and for sixth-formers starting lessons.</p>
<h2>The school run around {nm}</h2>
<p>On weekdays, police recorded {wk} injury collisions within 500 metres between {yrs[0]} and {yrs[-1]}. <b>{am + pm}</b> of them ({share:.0f}%) were between 8 and 9 in the morning or 3 and 4.30 in the afternoon. {split} Across Greater Manchester the weekday figure for those hours is {gshare:.0f}%, so the roads here are {verdict} it.{small}</p>
<p>{reading}</p>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Weekday collisions within 500 m</th><th>Here</th><th>Greater Manchester</th></tr></thead><tbody>
<tr><td><b>8 to 9 am</b></td><td>{100 * am / wk if wk else 0:.0f}%</td><td>{100 * gm[1] / gm[0]:.0f}%</td></tr>
<tr><td><b>3 to 4.30 pm</b></td><td>{100 * pm / wk if wk else 0:.0f}%</td><td>{100 * gm[2] / gm[0]:.0f}%</td></tr>
<tr><td><b>Both school-run periods</b></td><td>{share:.0f}%</td><td>{gshare:.0f}%</td></tr></tbody></table></div>
<h2>The rules for driving past a school</h2>
<ul>{"".join(f"<li><b>Highway Code {r}:</b> {t}</li>" for r, t in HC)}</ul>
<p>Yellow zigzag lines marked "School Keep Clear" are there so children can see and be seen. Do not stop on them, even to drop someone off. Many councils also close the street outside a school to traffic at the start and end of the day: look for the sign with the times before you turn in.</p>
<h2>Streets within 400 metres</h2>
<p>Ordnance Survey lists {len(p['streets'])} named streets within 400 metres of {nm}{', including:' if len(p['streets']) > 30 else ':'}</p>
<p style="columns:2;column-gap:2em;font-size:.95em">{"<br>".join(p['streets'][:30])}</p>
{f'<h2>How busy the nearby roads are</h2><p>Department for Transport traffic counts within one kilometre, most recent year:</p><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Section</th><th>Vehicles a day</th></tr></thead><tbody>{pt_rows}</tbody></table></div>' if pt_rows else ''}
<h2>All reported collisions within 500 metres, {yrs[0]} to {yrs[-1]}</h2>
<p>Across every day and hour, police recorded <b>{f['n']}</b> injury collisions within 500 metres of {nm}, {f['serious']} of them involving a death or serious injury. {f['dark']:.0f}% were in darkness and {f['wet']:.0f}% on a wet or damp road. {stand} These are collisions on the surrounding roads, involving all kinds of road user: they say nothing about the school itself.</p>
{PS._bars(yrs, [f['cy'][y] for y in yrs], f"Reported injury collisions within 500 metres of {nm} by year", f"Reported injury collisions within 500 metres of {nm} by year. Source: Department for Transport road safety data.")}
{f'<h3>Which roads</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Road</th><th>Reported collisions</th><th>Share</th></tr></thead><tbody>{rd_rows}</tbody></table></div>' if rd_rows else ''}
{f'<h3>Which wards</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Ward</th><th>Council</th><th>Collisions</th></tr></thead><tbody>{ward_rows}</tbody></table></div>' if ward_rows else ''}
{f'<h3>Time of day</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Time</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{band_rows}</tbody></table></div>' if band_rows else ''}
<h3>Speed limits</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{lim_rows}</tbody></table></div>
<h2>What the figures mean for a learner</h2>
{"".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice) or '<p>Nothing else in the figures marks these roads out. Plan ahead, keep a safe gap and read every sign.</p>'}
<h2>Compared with nearby schools</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>School</th><th>Distance</th><th>Collisions within 500 m</th><th>Weekday share in school-run hours</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>
<h2>Nearest driving test centres</h2>
<ul>{"".join(f'<li><a href="../test-routes/{k}-driving-test-routes.html">{x}</a>: about {d:.1f} miles in a straight line</li>' for d, k, x in centres)}</ul>
<h2>Driving lessons for sixth-formers near {nm}</h2>
<p>You can apply for a provisional licence at 15 years and 9 months and start lessons on your 17th birthday. Students get 10 hours for £320 with SQ Driving School, or £35 an hour, with pick-up from home or after school. Your progress is tracked in your free DriveSQ Student Portal, which a parent can follow too.</p>
<div class="hero__badges"><a class="chip chip--red" href="../discounts.html">Student discount</a>{f'<a class="chip" href="../postcodes/{p["dist"].lower()}.html">Driving lessons in {p["dist"]}</a>' if p['dist'] in district_codes else ''}{"".join(f'<a class="chip" href="../driving-lessons/{k}.html">{h}</a>' for _, k, h in hoods)}<a class="chip" href="../knowledge/parents-guide-to-learner-drivers.html">Parents' guide</a></div>
<p class="mt-2"><a href="../schools.html">All school road guides →</a></p>"""
    faqs = [(f"Is the school run busy around {nm}?", f"{share:.0f}% of weekday injury collisions within 500 metres were recorded between 8 and 9 am or 3 and 4.30 pm, against {gshare:.0f}% across Greater Manchester, so the roads here are {verdict} the regional figure."),
            ("Can I stop on the yellow zigzags outside a school to drop someone off?", "No. School Keep Clear markings are there so children can see and be seen. Where signs show the times, stopping on them is an offence."),
            (f"Do you give driving lessons near {nm}?", f"Yes. We pick up across {boro}, from home or after school, at £35 an hour or 10 hours for £320 for students."),
            ("When can a sixth-former start driving lessons?", "You can apply for a provisional licence at 15 years and 9 months and drive a car on the road from your 17th birthday.")]
    stats = [(f"{share:.0f}%", "of weekday collisions at school-run times"), (str(f["n"]), "reported collisions within 500 m"), (str(len(p["streets"])), "streets within 400 m"), ("£320", "10 hours for students")]
    keys = [f"{nm} is in {boro} ({p['dist']}).", f"{share:.0f}% of weekday collisions nearby were at school-run times; Greater Manchester: {gshare:.0f}%.", "Never stop on School Keep Clear zigzags.", f"Nearest test centre: {centres[0][2]}."]
    desc = f"The roads around {nm}, {boro}: school-run collision figures, streets, traffic counts, the rules for driving past a school, and lessons for sixth-formers."
    title = next(t for t in (f"Roads Around {nm}: School-Run Driving Guide", f"Roads Around {nm}: School Run", f"Roads Around {nm}") if len(t) <= 62 or t == f"Roads Around {nm}")
    return path, shell(path, title, "School road guide", [("School road guides", "schools.html"), (nm, path)], f"The roads around {nm}.", desc, stats, keys, body, faqs,
                       SRC + [("The Highway Code, rules 204 to 225: road users requiring extra care", "https://www.gov.uk/guidance/the-highway-code/road-users-requiring-extra-care-204-to-225")] if isinstance(SRC, list) else SRC,
                       [("knowledge/parents-guide-to-learner-drivers.html", "Guide", "Parents' guide to learner drivers", "What to expect and how to help."),
                        ("discounts.html", "Offers", "Student discount", "10 hours for £320."),
                        ("driving-quiz.html", "Quiz", "Driving quizzes by topic", "A question, the answer and the rule.")],
                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


def all_pages(sector_index, district_codes, road_index, ward_index, taken_xy):
    sector_paths = {s: p for p, s, _ in sector_index}
    road_pages = {r: p for p, r, _ in road_index}
    ward_paths = {(council, ward): p for p, ward, council in ward_index}
    places, gm = _load(taken_xy)
    out = dict(school_page(p, places, gm, sector_paths, district_codes, road_pages, ward_paths) for p in places)
    groups = collections.defaultdict(list)
    for p in sorted(places, key=lambda p: p["name"]):
        groups[p["council"]].append(p)
    sh = lambda o: f"{100 * (o['run'][1] + o['run'][2]) / o['run'][0]:.0f}%" if o["run"][0] else "n/a"
    gshare = 100 * (gm[1] + gm[2]) / gm[0]
    body = f"""<p class="lead">{len(places)} guides to the roads around Greater Manchester's secondary schools. Each gives the share of weekday collisions recorded at school-run times, set against the Greater Manchester figure of {gshare:.0f}%.</p>
{"".join(f'<h2>{g}</h2><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>School</th><th>Collisions within 500 m</th><th>Weekday share at school-run times</th></tr></thead><tbody>' + "".join(f'<tr><td><b><a href="{path_of(p)}">{p["name"]}</a></b></td><td>{len(p["cols"])}</td><td>{sh(p)}</td></tr>' for p in ps) + '</tbody></table></div>' for g, ps in sorted(groups.items()))}
<h2>How these are measured</h2>
<p>Collisions are police-reported injury collisions from 2021 to 2025 in Department for Transport road safety data, within 500 metres of the school's position in Ordnance Survey Open Names. School-run times are weekdays from 8 to 9 am and 3 to 4.30 pm; school holidays are not removed. A school needs at least 15 recorded collisions and 8 named streets nearby to get a guide. The figures describe the surrounding roads and every kind of road user, not the school.</p>
<p><a href="driving-to.html">Hospitals, colleges and test centres →</a> · <a href="neighbourhoods.html">Local road guides →</a></p>"""
    faqs = [("Why is a school missing?", "A guide is only written when at least 15 collisions were recorded within 500 metres in five years. Below that the percentages would mean little."),
            ("Do these figures rate the school?", "No. They describe traffic collisions on nearby public roads involving any road user. They say nothing about the school or its pupils.")]
    out["schools.html"] = shell("schools.html", "School-Run Road Guides: Greater Manchester Secondary Schools", "School road guide", [("School road guides", "schools.html")],
                                "School-run road guides for Greater Manchester.", f"{len(places)} guides to the roads around Greater Manchester secondary schools: school-run collision figures, streets, traffic and the rules for driving past a school.",
                                [(str(len(places)), "schools"), (f"{gshare:.0f}%", "of weekday collisions at school-run times"), ("500 m", "range"), ("£320", "10 hours for students")],
                                [f"{len(places)} schools, each measured from its own position.", "Never stop on School Keep Clear zigzags."], body, faqs, SRC,
                                [("knowledge/parents-guide-to-learner-drivers.html", "Guide", "Parents' guide", "What to expect and how to help."), ("discounts.html", "Offers", "Student discount", "10 hours for £320."), ("neighbourhoods.html", "Local", "Local road guides", "Suburbs and villages.")],
                                side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)
    return out, [(path_of(p), p["name"], p["council"]) for p in places]
