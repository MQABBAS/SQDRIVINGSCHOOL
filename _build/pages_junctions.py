"""Junction collisions in Greater Manchester: one research page.

Junctions were planned as a page each. The data does not support that: no junction of two numbered roads has more than
a dozen recorded injury collisions in five years, so a page per junction would be thin. Instead this one page gives the
regional picture by junction type and control, and lists every junction of two numbered roads with six or more.
"""
import csv, os, math, collections
from hub_shell import *
import pages_road_data as RD
import pages_sectors as PS

F, N, SIDE, SRC = RD.F, RD.N, RD.SIDE, PS.SRC
CLS = {"1": "M", "3": "A", "4": "B"}
TYPES = [("R", "Roundabout", "Give way to traffic from the right, pick your lane from the sign before you arrive, and signal left after the exit before yours. A common roundabout collision is at the entry: a driver looks right, sees a gap and goes without checking the car in front has actually moved."),
         ("13", "T or staggered junction", "Emerging from the side road is where it goes wrong. Stop where you can see, look right, left and right again, and look specifically for bikes and motorbikes: they are narrow and easy to miss against the background."),
         ("16", "Crossroads", "Four directions to check instead of two. At an unmarked crossroads nobody has priority. Turning right when an oncoming driver is also turning right, agree by position whether you pass offside to offside or nearside to nearside, and do not cut the corner."),
         ("19", "Other junction", "This covers layouts that do not fit a neat label. Read the signs and road markings early and choose your lane before you arrive, not at the line."),
         ("17", "Junction with more than four arms", "Count the exits from the sign before you get there and know yours by number. Keep your speed low enough to check every arm."),
         ("18", "Private drive or entrance", "Drivers reversing out cannot see you and pedestrians on the pavement have priority over anyone crossing it. Pass driveways and car park entrances ready to stop.")]
PATH = "research/greater-manchester-junction-collisions.html"


def _name(c, n):
    return CLS[c] + n if c in CLS and n not in ("0", "-1", "") else None


def all_pages(road_index):
    road_pages = {r: p for p, r, _ in road_index}
    cols = [c for c in csv.DictReader(open(os.path.join(RD.HERE, "gm_collisions.csv"), encoding="utf-8-sig")) if c["location_easting_osgr"] not in ("", "NULL")]
    where = {r["key"]: r for r in csv.DictReader(open(os.path.join(RD.HERE, "gm_point_sectors.csv"), encoding="utf-8"))}
    yrs = sorted({c["collision_year"] for c in cols})
    for c in cols:                                     # roundabouts are recorded under road type, not junction detail
        c["jt"] = "R" if c["road_type"] == "1" else c["junction_detail"]
    atj = [c for c in cols if c["jt"] not in ("0", "-1")]
    known = [c for c in cols if c["jt"] != "-1"]
    ser = lambda v: sum(c["collision_severity"] in ("1", "2") for c in v)
    by = collections.Counter(c["jt"] for c in atj)
    type_rows = "".join(f"<tr><td><b>{lab}</b></td><td>{N(by[k])}</td><td>{100 * by[k] / len(atj):.0f}%</td><td>{100 * ser([c for c in atj if c['jt'] == k]) / by[k]:.0f}%</td></tr>" for k, lab, _ in TYPES if by[k])
    ctl = collections.Counter(c["junction_control"] for c in atj if c["junction_control"] in ("2", "4"))
    sig, gw = [c for c in atj if c["junction_control"] == "2"], [c for c in atj if c["junction_control"] == "4"]
    dark = lambda v: 100 * sum(c["light_conditions"] not in ("1", "-1") for c in v) / len(v)
    pairs = collections.defaultdict(list)
    for c in atj:
        a, b = _name(c["first_road_class"], c["first_road_number"]), _name(c["second_road_class"], c["second_road_number"])
        if a and b and a != b:
            pairs[tuple(sorted((a, b), key=lambda r: (r[0], int(r[1:]))))].append(c)
    js = []
    for k, v in pairs.items():
        groups = []
        for c in v:                                    # the same two roads can meet in more than one place
            x, y = F(c["location_easting_osgr"]), F(c["location_northing_osgr"])
            for g in groups:
                if math.hypot(g[0] - x, g[1] - y) <= 150:
                    g[2].append(c); g[0] += (x - g[0]) / len(g[2]); g[1] += (y - g[1]) / len(g[2]); break
            else:
                groups.append([x, y, [c]])
        js += [(k, g[2]) for g in groups if len(g[2]) >= 6]
    js.sort(key=lambda j: (-len(j[1]), j[0]))
    link = lambda r: f'<a href="../{road_pages[r]}">{r}</a>' if r in road_pages else r

    def row(k, v):
        w = collections.Counter(where["c:" + c["collision_index"]]["council"] for c in v if "c:" + c["collision_index"] in where).most_common(1)
        s = sum(c["junction_control"] == "2" for c in v)
        return f"<tr><td><b>{link(k[0])} and {link(k[1])}</b></td><td>{w[0][0] if w else ''}</td><td>{len(v)}</td><td>{ser(v)}</td><td>{'Signals' if s > len(v) / 2 else 'Give way' if sum(c['junction_control'] == '4' for c in v) > len(v) / 2 else 'Mixed'}</td></tr>"
    j_rows = "".join(row(k, v) for k, v in js)
    share = 100 * len(atj) / len(known)
    body = f"""<p class="lead">Between {yrs[0]} and {yrs[-1]}, police recorded {N(len(known))} injury collisions in Greater Manchester where the location type is known. <b>{N(len(atj))}</b> of them ({share:.0f}%) were at or within 20 metres of a junction or on a roundabout. This page breaks that down by the kind of junction, how it is controlled, and where numbered roads meet.</p>
<h2>By type of junction</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Junction</th><th>Collisions</th><th>Share of junction collisions</th><th>Death or serious injury</th></tr></thead><tbody>{type_rows}</tbody></table></div>
{PS._bars([lab.split(' or ')[0].replace('Junction with more than four arms', '5+ arms').replace('Private drive', 'Drive') for k, lab, _ in TYPES if by[k]], [by[k] for k, _, _ in TYPES if by[k]], "Reported injury collisions at junctions in Greater Manchester by junction type", f"Reported injury collisions at junctions in Greater Manchester by junction type, {yrs[0]} to {yrs[-1]}. Source: Department for Transport road safety data.")}
{"".join(f"<h3>{lab}</h3><p>{adv}</p>" for k, lab, adv in TYPES if by[k])}
<h2>Traffic lights or give way?</h2>
<p>Of the junction collisions where the control is recorded, {N(ctl['4'])} were at a give way or uncontrolled junction and {N(ctl['2'])} at traffic signals. {100 * ser(gw) / len(gw):.0f}% of the give-way collisions and {100 * ser(sig) / len(sig):.0f}% of the signal collisions involved a death or serious injury. {dark(sig):.0f}% of the collisions at signals were in darkness, against {dark(gw):.0f}% at give-way junctions.</p>
<p>The lesson is not that lights are safe or unsafe. At a give way line the decision is yours, so the skill is judging a gap. At signals the risk moves to the change of lights: amber means stop unless you have crossed the line or are so close that stopping might cause a collision, and a green light means go only if the way is clear.</p>
<h2>Where numbered roads meet</h2>
<p>These are the junctions of two numbered roads with six or more recorded injury collisions in the five years. None has more than {len(js[0][1])}: serious collisions are spread thinly across thousands of junctions, which is why we teach junction routine as a habit, not a list of places to fear.</p>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Junction</th><th>Council</th><th>Collisions</th><th>Death or serious injury</th><th>Control</th></tr></thead><tbody>{j_rows}</tbody></table></div>
<p>A junction is counted when police recorded both road numbers and the collisions fall within 150 metres of each other. Junctions with an unnumbered side street are not listed, because the data does not name the street.</p>
<h2>The junction routine we teach</h2>
<ol><li><b>Mirrors</b>: centre and the side you are turning towards, early.</li><li><b>Signal</b>: in good time, and not so early it could mean a different turning.</li><li><b>Position</b>: left for left; just left of the centre line for right.</li><li><b>Speed</b>: slow enough to stop at the line, in a gear that will pull away.</li><li><b>Look</b>: right, left, right again, and into the new road for people crossing. Highway Code Rule 170 says to give way to pedestrians crossing or waiting to cross a road you are turning into.</li></ol>
<p>Junction observation has been the most common serious fault on the driving test for years. See <a href="../knowledge/why-learners-fail-the-driving-test.html">why learners fail the driving test</a>, the <a href="../driving-quiz.html">driving quizzes</a> and the <a href="../roads.html">road guides</a> for each road in the table.</p>"""
    faqs = [("What share of collisions in Greater Manchester happen at junctions?", f"{share:.0f}% of police-reported injury collisions between {yrs[0]} and {yrs[-1]} where the location type is known were at or within 20 metres of a junction or on a roundabout."),
            ("Which type of junction has the most collisions?", f"T and staggered junctions, with {N(by['13'])} recorded, followed by crossroads with {N(by['16'])}."),
            ("Why is there no page for each junction?", f"No junction of two numbered roads has more than {len(js[0][1])} recorded injury collisions in five years, which is too few to say anything reliable about one place.")]
    page = shell(PATH, "Junction Collisions in Greater Manchester: The Data", "Research", [("Research", "research.html"), ("Junction collisions", PATH)], "Junction collisions in Greater Manchester.",
                 f"{share:.0f}% of injury collisions in Greater Manchester happen at junctions. The figures by junction type and control, where numbered roads meet, and the routine that keeps learners safe.",
                 [(f"{share:.0f}%", "of collisions are at junctions"), (N(by["13"]), "at T junctions"), (N(by["16"]), "at crossroads"), (str(len(js)), "numbered-road junctions listed")],
                 [f"{share:.0f}% of injury collisions are at junctions.", "T junctions account for the most.", "Mirrors, signal, position, speed, look: every time."], body, faqs,
                 SRC + [("The Highway Code, rules 170 to 183: road junctions", "https://www.gov.uk/guidance/the-highway-code/using-the-road-159-to-203")],
                 [("knowledge/why-learners-fail-the-driving-test.html", "Guide", "Why learners fail the test", "The most common serious faults."), ("roads.html", "Roads", "Road guides", "Every numbered road."), ("driving-quiz.html", "Quiz", "Driving quizzes", "By topic.")],
                 side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)
    return {PATH: page}
