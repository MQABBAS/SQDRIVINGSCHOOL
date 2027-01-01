"""Speed limits by borough: ten research pages and a Greater Manchester overview.

Built from the same street inventory as the street guides (OpenStreetMap limits on named main streets, by length),
set beside the speed limit police recorded at each injury collision (DfT road safety data, 2021 to 2025). The point
of the pages is the comparison: how much of a borough's main-street length is 20, 30, 40 mph and above, against where
its collisions happen.
"""
import csv, os, json, collections
from hub_shell import *
import pages_road_data as RD
import pages_sectors as PS
import pages_destinations as DEST
import pages_streets as ST

N, SIDE, SRC = RD.N, RD.SIDE, DEST.SRC
slugify = DEST.slugify
LIMS = ["20", "30", "40", "50", "60", "70"]
path_of = lambda b: f"research/speed-limits-{slugify(b)}.html"
ALL = "research/speed-limits-greater-manchester.html"
ADVICE = {"20": "20 mph is now the normal limit on many residential streets and around schools. It feels slow in a modern car: use second or third gear and check the speedometer often, because creeping to 26 or 27 is a fault on a test and a fine on the road.",
          "30": "30 mph applies wherever there are street lights and no signs saying otherwise. It is a limit, not a target: on a narrow street lined with parked cars, 20 may be the safe speed.",
          "40": "40 mph roads are usually wider urban main roads. Expect the limit to drop to 30 at the next shopping parade or school, and look for the repeater signs: a 40 limit must be signed.",
          "50": "50 mph limits are often on dual carriageways through built-up areas and on rural roads with a poor collision record. Hold a two-second gap, and four seconds in the wet.",
          "60": "60 mph is the national limit on single carriageways. On a country road it is rarely a safe speed: bends, farm entrances and hidden dips decide your speed, not the sign.",
          "70": "70 mph applies on dual carriageways and motorways unless signs show less. Look much further ahead, use mirrors before any change of speed or lane, and keep left unless overtaking."}


def all_pages(street_index_paths):
    where = {r["key"]: r for r in csv.DictReader(open(os.path.join(RD.HERE, "gm_point_sectors.csv"), encoding="utf-8"))}
    cols = [c for c in csv.DictReader(open(os.path.join(RD.HERE, "gm_collisions.csv"), encoding="utf-8-sig"))]
    streets = ST._load()
    length, feats, count = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), collections.Counter()
    for s in streets:
        count[s["council"]] += 1
        for k, v in s["limits"].items():
            length[s["council"]][k] += v
        feats[s["council"]].update(s["feat"])
    cl, ser = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for c in cols:
        w = where.get("c:" + c["collision_index"])
        if w and w["council"] and c["speed_limit"] in LIMS:
            cl[w["council"]][c["speed_limit"]] += 1
            ser[w["council"]][c["speed_limit"]] += c["collision_severity"] in ("1", "2")
    boros = sorted(b for b in length if sum(cl[b].values()) >= 100)
    yrs = sorted({c["collision_year"] for c in cols})
    tot_len, tot_cl, tot_ser = sum((length[b] for b in boros), collections.Counter()), sum((cl[b] for b in boros), collections.Counter()), sum((ser[b] for b in boros), collections.Counter())
    pct = lambda cnt, k: 100 * cnt[k] / (sum(cnt[x] for x in LIMS) or 1)
    out = {}

    def page(b, ln, c, sv, n_streets, ft, path, others):
        name = b or "Greater Manchester"
        rows = "".join(f"<tr><td><b>{k} mph</b></td><td>{pct(ln, k):.0f}%</td><td>{N(c[k])}</td><td>{pct(c, k):.0f}%</td><td>{100 * sv[k] / c[k]:.0f}%</td></tr>" for k in LIMS if c[k] >= 5 or pct(ln, k) >= 1)
        top_len = max(LIMS, key=lambda k: ln[k])
        top_col = max(LIMS, key=lambda k: c[k])
        fast = sum(c[k] for k in ("50", "60", "70")); fast_s = sum(sv[k] for k in ("50", "60", "70"))
        slow = c["20"] + c["30"]; slow_s = sv["20"] + sv["30"]
        km = sum(ln[k] for k in LIMS) / 1000
        fp, sp = (100 * fast_s / fast if fast else 0), (100 * slow_s / slow if slow else 0)
        mine = [s for s in streets if s["council"] == b] if b else streets
        best = sorted(mine, key=lambda s: -len(s["cols"]))[:12]
        lim = lambda s: (lambda x: f"{max(x, key=lambda y: y[1])[0]} mph" if x else "n/a")(ST._limits(s)[0])
        st_rows = "".join(f"<tr><td><b><a href=\"../{ST.path_of(s)}\">{s['label']}</a></b></td><td>{s['council']}</td><td>{lim(s)}</td><td>{s['km']:.1f} km</td><td>{len(s['cols'])}</td></tr>" for s in best if ST.path_of(s) in street_index_paths)
        cmp_rows = "".join(f"<tr><td><b>{o if o == b else '<a href=' + chr(34) + os.path.basename(path_of(o)) + chr(34) + '>' + o + '</a>'}</b></td><td>{pct(length[o], '20'):.0f}%</td><td>{pct(length[o], '30'):.0f}%</td><td>{pct(length[o], '40') + pct(length[o], '50') + pct(length[o], '60') + pct(length[o], '70'):.0f}%</td><td>{pct(cl[o], '20'):.0f}%</td><td>{pct(cl[o], '30'):.0f}%</td></tr>" for o in boros)
        body = f"""<p class="lead">On the {n_streets} main streets of {name} with a guide on this site, about {km:.0f} km in all, the most common mapped limit is <b>{top_len} mph</b> ({pct(ln, top_len):.0f}% of the length). Police recorded {N(sum(c[k] for k in LIMS))} injury collisions in {name} between {yrs[0]} and {yrs[-1]}, and {pct(c, top_col):.0f}% of them were on a road with a {top_col} mph limit.</p>
<h2>Limits on the road and limits where collisions happen</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Share of main-street length</th><th>Collisions</th><th>Share of collisions</th><th>Death or serious injury</th></tr></thead><tbody>{rows}</tbody></table></div>
<p style="font-size:.9em">Street length is from OpenStreetMap for the main named streets that have a guide here, so it leaves out motorways and most residential streets. Collision figures cover every road in {name}, and the limit is the one police recorded at the scene.</p>
{PS._bars([k + " mph" for k in LIMS if c[k]], [c[k] for k in LIMS if c[k]], f"Reported injury collisions in {name} by speed limit", f"Reported injury collisions in {name} by speed limit, {yrs[0]} to {yrs[-1]}. Source: Department for Transport road safety data.")}
<h2>What the figures show</h2>
<p>Most collisions happen at low limits because that is where most driving, walking and cycling happens. On roads limited to 50 mph or more in {name}, {fp:.0f}% of the {N(fast)} recorded collisions involved a death or serious injury, against {sp:.0f}% of the {N(slow)} on 20 and 30 mph roads. {'Fewer collisions, but worse ones: speed decides how hard the impact is.' if fp >= sp + 3 else 'The shares are close here. Much of the 70 mph figure is motorway, where everyone travels the same way, and the numbers on faster roads are small enough that a few collisions move the percentage.'}</p>
<p>The limit is a maximum. Highway Code Rule 125 says to drive at a speed that lets you stop well within the distance you can see to be clear, and to slow down where the road, the weather or people nearby call for it.</p>
{"".join(f"<h3>{k} mph</h3><p>{ADVICE[k]}</p>" for k in LIMS if c[k] >= 20)}
<h2>Signals and crossings on the main streets</h2>
<p>Along those {n_streets} streets, OpenStreetMap and the national stop register show {N(ft['signals'])} traffic signal points, {N(ft['crossing_signals'])} signal-controlled crossings, {N(ft['crossing_zebra'])} zebra crossings, {N(ft['hump'])} speed humps or tables, {N(ft['speed_camera'])} speed cameras and {N(ft['bus'])} bus stops. That is about {ft['signals'] / km:.1f} signal points and {(ft['crossing_signals'] + ft['crossing_zebra']) / km:.1f} crossings for every kilometre.</p>
{f'<h2>Streets with the most recorded collisions</h2><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Street</th><th>Council</th><th>Main limit</th><th>Length</th><th>Collisions</th></tr></thead><tbody>{st_rows}</tbody></table></div><p>Longer and busier streets record more. See the <a href="../streets.html">street guides</a> for collisions per kilometre.</p>' if st_rows else ''}
<h2>Borough by borough</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Borough</th><th>20 mph, length</th><th>30 mph, length</th><th>40 mph and over, length</th><th>Collisions at 20 mph</th><th>Collisions at 30 mph</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>
<p>{'<a href="speed-limits-greater-manchester.html">Greater Manchester overview →</a> · ' if b else ''}<a href="../streets.html">Street guides →</a> · <a href="greater-manchester-junction-collisions.html">Junction collisions →</a></p>"""
        faqs = [(f"What is the most common speed limit on main streets in {name}?", f"{top_len} mph, on about {pct(ln, top_len):.0f}% of the mapped length of the {n_streets} main streets with a guide here."),
                (f"At what speed limit do most collisions happen in {name}?", f"{pct(c, top_col):.0f}% of police-reported injury collisions between {yrs[0]} and {yrs[-1]} were on roads with a {top_col} mph limit."),
                ("What is the speed limit where there are street lights and no signs?", "30 mph, unless signs show otherwise. In Wales the default is 20 mph; in England it remains 30.")]
        out[path] = shell(path, f"Speed Limits in {name}: Streets and Collision Data", "Research", [("Research", "research.html"), (f"Speed limits in {name}", path)], f"Speed limits in {name}.",
                          f"Speed limits in {name}: how much of the main-street network is 20, 30 or 40 mph, where collisions happen by limit, and what each limit means for a learner.",
                          [(f"{top_len} mph", "most common main-street limit"), (f"{pct(c, top_col):.0f}%", f"of collisions at {top_col} mph"), (str(n_streets), "streets measured"), ("£35", "per hour")],
                          [f"Most common main-street limit: {top_len} mph.", f"{pct(c, top_col):.0f}% of collisions were at {top_col} mph.", "A limit is a maximum, not a target."], body, faqs, SRC,
                          [("streets.html", "Streets", "Street guides", "Speed limits street by street."), ("research/greater-manchester-junction-collisions.html", "Research", "Junction collisions", "Where and how they happen."), ("driving-quiz.html", "Quiz", "Driving quizzes", "By topic.")],
                          side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)
    for b in boros:
        page(b, length[b], cl[b], ser[b], count[b], feats[b], path_of(b), boros)
    page("", tot_len, tot_cl, tot_ser, sum(count[b] for b in boros), sum((feats[b] for b in boros), collections.Counter()), ALL, boros)
    return out
