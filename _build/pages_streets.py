"""Street guides: one page per named main street with at least 10 police-reported collisions along it.

The street's line, speed limits, one-way sections, bus and cycle lanes, signals, crossings and humps come from
OpenStreetMap (built by osm_streets.py into gm_streets.json). Collisions are those recorded within 20 m of the street's
centre line (DfT road safety data, 2021 to 2025), which is a different measure from the numbered-road pages: a street
here is the named road people actually use, such as Wilmslow Road, whatever its number.

Data: (c) OpenStreetMap contributors (Open Database Licence); Department for Transport (OGL v3.0).
"""
import csv, os, re, json, math, collections, statistics
from hub_shell import *
import pages_road_data as RD
import pages_road_sections as RS
import pages_sectors as PS
import pages_destinations as DEST

N, F, SIDE, SRC = RD.N, RD.F, RD.SIDE, DEST.SRC
slugify, _ord = DEST.slugify, DEST._ord
MIN = 10
CLS = {"trunk": "a main A road", "primary": "a main A road", "secondary": "a B road", "tertiary": "a local through road", "unclassified": "a local road"}
FEATS = [("signals", "Traffic signal points"), ("crossing_signals", "Signal-controlled crossings"), ("crossing_zebra", "Zebra crossings"), ("mini_roundabout", "Mini roundabouts"),
         ("hump", "Speed humps, cushions and tables"), ("narrowing", "Road narrowings and islands"), ("speed_camera", "Speed cameras"), ("bus", "Bus stops")]


def _load():
    byid = {c["collision_index"]: c for c in csv.DictReader(open(os.path.join(RD.HERE, "gm_collisions.csv"), encoding="utf-8-sig"))}
    where = {r["key"]: r for r in csv.DictReader(open(os.path.join(RD.HERE, "gm_point_sectors.csv"), encoding="utf-8"))}
    raw = json.load(open(os.path.join(RD.HERE, "gm_streets.json")))
    gap = lambda a, b: math.hypot(max(0, a["box"][0] - b["box"][2], b["box"][0] - a["box"][2]), max(0, a["box"][1] - b["box"][3], b["box"][1] - a["box"][3]))
    merged = []
    for s in sorted(raw, key=lambda s: -len(s["cols"])):      # one road drawn in pieces, e.g. either side of a roundabout
        m = next((o for o in merged if o["name"] == s["name"] and o["refs"] and s["refs"] and o["refs"][0] == s["refs"][0] and gap(o, s) <= 800), None)
        if not m:
            merged.append(s); continue
        w = len(s["cols"]) / (len(s["cols"]) + len(m["cols"]))
        m["e"], m["n"] = round(m["e"] * (1 - w) + s["e"] * w), round(m["n"] * (1 - w) + s["n"] * w)
        for k in ("oneway", "buslane", "cycle"):
            m[k] = round((m[k] * m["length"] + s[k] * s["length"]) / (m["length"] + s["length"]))
        m["length"] += s["length"]
        m["limits"] = dict(collections.Counter(m["limits"]) + collections.Counter(s["limits"]))
        m["feat"] = dict(collections.Counter(m["feat"]) + collections.Counter(s["feat"]))
        m["cols"] = sorted(set(m["cols"]) | set(s["cols"]))
        m["box"] = [min(m["box"][0], s["box"][0]), min(m["box"][1], s["box"][1]), max(m["box"][2], s["box"][2]), max(m["box"][3], s["box"][3])]
    out = []
    for s in merged:
        known = 1 - s["limits"].get("unknown", 0) / (sum(s["limits"].values()) or 1)
        second = len(s["cols"]) >= 5 and s["length"] >= 500 and known >= 0.8 and sum(s["feat"].values()) >= 5    # fewer collisions, but the limit and features are well mapped
        if (len(s["cols"]) < MIN and not second) or s["length"] < 300 or not re.match(r"^[A-Za-z0-9 .,'&\-]+$", s["name"]):
            continue
        s["cols"] = [byid[i] for i in s["cols"]]
        w = [where["c:" + c["collision_index"]] for c in s["cols"] if "c:" + c["collision_index"] in where]
        cn = collections.Counter(x["council"] for x in w if x["council"])
        if not cn:
            continue
        s["councils"] = [c for c, v in cn.most_common() if v >= 0.2 * len(w)] or [cn.most_common(1)[0][0]]
        s["council"] = s["councils"][0]
        s["wards"] = collections.Counter((x["council"], x["ward"]) for x in w if x["ward"])
        s["dists"] = [d for d, _ in collections.Counter(x["sector"].split()[0] for x in w if x["sector"]).most_common(4)]
        s["sectors"] = collections.Counter(x["sector"] for x in w if x["sector"])
        s["feat"] = collections.Counter(s["feat"])
        s["km"] = s["length"] / 1000
        s["rate"] = len(s["cols"]) / s["km"]
        out.append(s)
    # Addresses already published must not move. street_slugs.json records every published slug with the street's
    # name and centre at the time; a street whose line still covers that point keeps the slug, whatever has since been
    # merged into it. New streets are named by the rule below and never take a published slug.
    reg_path = os.path.join(os.path.dirname(RD.HERE), "street_slugs.json")
    reg = json.load(open(reg_path)) if os.path.exists(reg_path) else {}
    out.sort(key=lambda s: -len(s["cols"]))
    for slug, (name, e, n) in sorted(reg.items()):
        c = [s for s in out if s["name"] == name and "slug" not in s and s["box"][0] - 150 <= e <= s["box"][2] + 150 and s["box"][1] - 150 <= n <= s["box"][3] + 150]
        if c:
            min(c, key=lambda s: math.hypot(s["e"] - e, s["n"] - n))["slug"] = slug
    taken = set(reg)
    for s in out:
        if "slug" not in s:
            base = slugify(f"{s['name']} {s['council']}")
            s["slug"] = base if base not in taken else f"{base}-{s['dists'][0].lower()}" if s["dists"] else base + "-2"
            taken.add(s["slug"]) if s["slug"] not in taken else s.__setitem__("slug", None)
    out = [s for s in out if s["slug"]]
    names = collections.Counter((s["name"], s["council"]) for s in out)
    for s in out:
        s["label"] = f"{s['name']} ({s['dists'][0]})" if names[(s["name"], s["council"])] > 1 and s["dists"] else s["name"]
    labels = collections.Counter((s["label"], s["council"]) for s in out)
    for s in out:                                       # same name, same district: tell them apart by postcode sector
        if labels[(s["label"], s["council"])] > 1 and s["sectors"]:
            s["label"] = f"{s['name']} ({s['sectors'].most_common(1)[0][0]})"
    last, uniq = set(), []
    for s in out:                                       # still the same: keep the one with more collisions
        if (s["label"], s["council"]) not in last:
            last.add((s["label"], s["council"])); uniq.append(s)
    out = uniq
    keep, got = [], set()
    for s in sorted(out, key=lambda s: -len(s["cols"])):
        if s["slug"] not in got:
            got.add(s["slug"]); keep.append(s)
    return keep


path_of = lambda s: f"streets/{s['slug']}.html"


def _limits(s):
    known = {k: v for k, v in s["limits"].items() if k != "unknown"}
    tot = sum(s["limits"].values()) or 1
    rows = sorted(((int(k), 100 * v / tot) for k, v in known.items() if 100 * v / tot >= 1), key=lambda x: x[0])
    return rows, 100 * s["limits"].get("unknown", 0) / tot


def street_page(s, streets, med, sector_paths, district_codes, road_pages, ward_paths):
    f = PS._facts(s)
    nm, boro, ft = s["name"], s["council"], s["feat"]
    path = path_of(s)
    full = f"{s['label']}, {boro}"
    yrs = sorted(f["cy"])
    lims, unk = _limits(s)
    main_lim = max(lims, key=lambda x: x[1]) if lims else None
    ref = s["refs"][0] if s["refs"] else None
    rl = lambda r: f'<a href="../{road_pages[r]}">{r}</a>' if r in road_pages else r
    centres = sorted(((RS.MILES((s["e"], s["n"]), (x["e"], x["n"])), c, x["name"]) for c, x in RS.CENTRES.items()))[:3]
    hoods = sorted(((RS.MILES((s["e"], s["n"]), (h["e"], h["n"])), c, h["name"]) for c, h in RS.HOODS.items()))[:4]
    near = sorted((o for o in streets if o is not s), key=lambda o: math.hypot(o["e"] - s["e"], o["n"] - s["n"]))[:5]
    ranked = sorted(streets, key=lambda o: -o["rate"])
    rank = ranked.index(s) + 1
    third = "upper" if rank <= len(streets) / 3 else "lower" if rank > 2 * len(streets) / 3 else "middle"
    lim_txt = (f"{main_lim[0]} mph along {'all' if main_lim[1] >= 97 else f'about {main_lim[1]:.0f}%'} of its mapped length" if main_lim else "not recorded in the map data")
    other = [f"{l} mph on about {p:.0f}%" for l, p in lims if main_lim and l != main_lim[0] and p >= 3]
    lim_rows = "".join(f"<tr><td><b>{l} mph</b></td><td>{p:.0f}%</td></tr>" for l, p in lims) + (f"<tr><td><b>Not mapped</b></td><td>{unk:.0f}%</td></tr>" if unk >= 3 else "")
    ft_rows = "".join(f"<tr><td><b>{lab}</b></td><td>{ft[k]}</td><td>{ft[k] / s['km']:.1f}</td><td>{med[k]:.1f}</td></tr>" for k, lab in FEATS if ft[k])
    band_rows = "".join(f"<tr><td><b>{b}</b></td><td>{v}</td><td>{100 * v / f['hours']:.0f}%</td></tr>" for (b, _, _), v in zip(PS.BANDS, f["band"])) if f["hours"] else ""
    ward_rows = "".join(f"<tr><td><b>{f'<a href=\"../{ward_paths[w]}\">{w[1]}</a>' if w in ward_paths else w[1]}</b></td><td>{w[0]}</td><td>{v}</td></tr>" for w, v in s["wards"].most_common(5) if v >= 2)
    climit_rows = "".join(f"<tr><td><b>{l} mph</b></td><td>{v}</td><td>{100 * v / sum(f['limits'].values()):.0f}%</td></tr>" for l, v in sorted(f["limits"].items(), key=lambda x: int(x[0])))
    cmp_rows = "".join(f"<tr><td><b>{o['label'] if o is s else '<a href=' + chr(34) + os.path.basename(path_of(o)) + chr(34) + '>' + o['label'] + '</a>'}</b></td><td>{o['km']:.1f} km</td><td>{len(o['cols'])}</td><td>{o['rate']:.1f}</td><td>{(lambda x: str(max(x, key=lambda y: y[1])[0]) + ' mph' if x else 'n/a')(_limits(o)[0])}</td></tr>" for o in [s] + near)
    advice = []
    if ft["crossing_signals"] / s["km"] >= 3:
        advice.append(("Signal crossings", f"{ft['crossing_signals']} signal-controlled crossings are mapped along {nm}, about {ft['crossing_signals'] / s['km']:.0f} per kilometre. At a pelican crossing a flashing amber light means give way to anyone still on the crossing; puffin and toucan crossings have no flashing phase. Look at the pavement, not just the lights."))
    if ft["crossing_zebra"] >= 2:
        advice.append(("Zebra crossings", f"{ft['crossing_zebra']} zebra crossings are mapped on {nm}. Highway Code Rule 195 says you must give way when someone has moved onto the crossing, and should give way to people waiting to cross. Scan both pavements as you approach."))
    if ft["signals"] / s["km"] >= 4:
        advice.append(("Traffic lights", f"With {ft['signals']} traffic signal points along {nm}, expect to stop and start often. Look beyond the first set to the next, choose your lane from the road markings early, and do not enter a yellow box unless your exit is clear."))
    if ft["bus"] / s["km"] >= 7:
        advice.append(("Buses", f"{ft['bus']} bus stops line {nm}. Highway Code Rule 223 asks you to give priority to a bus signalling to pull out when you can do so safely, and to look for people stepping out from behind one."))
    if ft["speed_camera"]:
        advice.append(("Speed cameras", f"{ft['speed_camera']} speed camera{'s are' if ft['speed_camera'] > 1 else ' is'} mapped on {nm}. Drive to the limit for the whole street, not just past the camera: braking hard at one is a hazard to the driver behind."))
    if ft["hump"] >= 5:
        advice.append(("Speed humps", f"{ft['hump']} speed humps, cushions or raised tables are mapped along {nm}. Hold a steady low speed instead of racing between them and braking."))
    advice = advice[:3] + ([(t, x.replace(f"in {nm} ", f"along {nm} ")) for t, x in PS._advice(nm, f) if t not in ("The main roads carry the risk", "Side streets, not main roads")][:3] if f["n"] >= MIN else [])
    if s["oneway"] >= 40 and s["length"] > 1500:
        advice.insert(0, ("Dual carriageway sections", f"About {s['oneway']}% of {nm} is mapped as one-way carriageway, which on a road this long means dual carriageway. Keep left unless overtaking, check mirrors before every lane change, and watch for side roads and gaps in the central reservation where traffic crosses."))
    elif s["oneway"] >= 40:
        advice.insert(0, ("One-way sections", f"About {s['oneway']}% of {nm} is mapped as one-way. Read the blue arrow signs before you turn in, choose the correct lane early, and remember that traffic may pass on either side of you."))
    if s["buslane"] >= 10:
        advice.append(("Bus lanes", f"OpenStreetMap shows bus lanes on about {s['buslane']}% of {nm}. Read the blue sign at the start for the hours: outside them you may use the lane, and on a test you are expected to. Inside them, stay out."))
    dist_links = ", ".join(f'<a href="../postcodes/{d.lower()}.html">{d}</a>' if d in district_codes else d for d in s["dists"][:3])
    sec_links = "".join(f'<a class="chip" href="../{sector_paths[x]}">{x}</a>' for x, _ in s["sectors"].most_common(4) if x in sector_paths)
    also = f" and {s['councils'][1]}" if len(s["councils"]) > 1 else ""
    length_txt = f"{s['km']:.1f} km ({s['km'] * 0.621:.1f} miles)" if s["km"] >= 1 else f"{s['length']} metres"
    body = f"""<p class="lead">{nm} is {CLS[s['cls']]} in {boro}{also}{f', signed as the {rl(ref)}' if ref else ''}, running for about {length_txt} through {dist_links}. The limit is {lim_txt}. Police recorded <b>{f['n']}</b> injury collisions along it between {yrs[0]} and {yrs[-1]}.</p>
<h2>{nm} at a glance</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><tbody>
<tr><td><b>Length</b></td><td>{length_txt}</td></tr>
<tr><td><b>Road number</b></td><td>{" and ".join(rl(r) for r in s['refs']) if s['refs'] else 'Unnumbered'}</td></tr>
<tr><td><b>Main speed limit</b></td><td>{f'{main_lim[0]} mph' if main_lim else 'Not mapped'}{f' ({", ".join(other)})' if other else ''}</td></tr>
<tr><td><b>One-way or dual carriageway</b></td><td>{f'About {s["oneway"]}% of its length' if s['oneway'] >= 3 else 'Two-way throughout'}</td></tr>
<tr><td><b>Bus lanes</b></td><td>{f'Mapped on about {s["buslane"]}%' if s['buslane'] >= 3 else 'None mapped'}</td></tr>
<tr><td><b>Cycle lanes or tracks</b></td><td>{f'Mapped on about {s["cycle"]}%' if s['cycle'] >= 3 else 'None mapped'}</td></tr>
<tr><td><b>Reported collisions per kilometre, five years</b></td><td>{s['rate']:.1f}</td></tr></tbody></table></div>
<p style="font-size:.9em">Speed limits and lanes are as mapped in OpenStreetMap and can be out of date. The signs on the road are what count.</p>
<h2>Speed limits on {nm}</h2>
{f'<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Share of mapped length</th></tr></thead><tbody>{lim_rows}</tbody></table></div>' if lim_rows else '<p>No speed limit is recorded for this street in the map data.</p>'}
<p>{'The limit changes along the street, so watch for the repeater signs and the change points: a limit change is one of the easiest places to pick up a speeding fault on a driving test.' if len([1 for l, p in lims if p >= 5]) > 1 else f'With one limit for nearly the whole street, the skill is holding it steadily: at {main_lim[0]} mph, glance at the speedometer every few seconds, and ease off before hazards instead of braking at them.' if main_lim else 'Where there are street lights and no signs, the limit is 30 mph unless signs say otherwise.'}</p>
{f'<h2>Signals, crossings and stops along {nm}</h2><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Feature</th><th>On this street</th><th>Per km</th><th>Typical per km</th></tr></thead><tbody>{ft_rows}</tbody></table></div><p style="font-size:.9em">Counted within a few metres of the street line. "Typical" is the middle value for the {len(streets)} streets with a guide here.</p>' if ft_rows else ''}
<h2>Reported collisions along {nm}, {yrs[0]} to {yrs[-1]}</h2>
<p>Of the {f['n']} injury collisions recorded within 20 metres of the street, {f['serious']} involved a death or serious injury. {f['dark']:.0f}% were in darkness, {f['wet']:.0f}% on a wet or damp road and {f['weekend']:.0f}% at a weekend{f", and {f['junc']:.0f}% were at or near a junction" if f['junc'] is not None else ''}. That is {s['rate']:.1f} per kilometre over five years, which puts {nm} {_ord(rank)} of the {len(streets)} streets measured here, in the {third} third. Busy streets record more collisions because more people use them.</p>
{PS._bars(yrs, [f['cy'][y] for y in yrs], f"Reported injury collisions along {full} by year", f"Reported injury collisions along {full} by year. Source: Department for Transport road safety data.")}
{f'<h3>Which wards</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Ward</th><th>Council</th><th>Collisions</th></tr></thead><tbody>{ward_rows}</tbody></table></div>' if ward_rows else ''}
{f'<h3>Time of day</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Time</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{band_rows}</tbody></table></div>' if band_rows and f['n'] >= MIN else ''}
{f'<h3>Speed limit where each collision happened</h3><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Limit</th><th>Collisions</th><th>Share</th></tr></thead><tbody>{climit_rows}</tbody></table></div>' if climit_rows and f['n'] >= MIN else ''}
{'<p>With fewer than ten collisions in five years, the numbers are too small to break down by time of day.</p>' if f['n'] < MIN else ''}
<h2>Driving {nm} as a learner</h2>
{"".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in advice) or '<p>Nothing in the figures marks this street out. Plan ahead, keep a safe gap and read every sign.</p>'}
<h2>Compared with nearby streets</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Street</th><th>Length</th><th>Collisions</th><th>Per km</th><th>Main limit</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>
<h2>Nearest driving test centres</h2>
<ul>{"".join(f'<li><a href="../test-routes/{c}-driving-test-routes.html">{x}</a>: about {d:.1f} miles in a straight line from the middle of the street</li>' for d, c, x in centres)}</ul>
<h2>Driving lessons on and around {nm}</h2>
<p>We pick up from any address on or near {nm}, for manual and automatic lessons at £35 an hour. Each skill you cover is marked in your free DriveSQ Student Portal.</p>
<div class="hero__badges">{f'<a class="chip chip--red" href="../{road_pages[ref]}">{ref} road guide</a>' if ref in road_pages else ''}{"".join(f'<a class="chip" href="../driving-lessons/{c}.html">{h}</a>' for _, c, h in hoods)}{sec_links}</div>
<p class="mt-2"><a href="../streets.html">All street guides →</a></p>"""
    faqs = [(f"What is the speed limit on {nm}?", (f"OpenStreetMap shows {main_lim[0]} mph on {'all' if main_lim[1] >= 97 else f'about {main_lim[1]:.0f}%'} of {full}" + (f", with {' and '.join(other)}" if other else "") + ". Limits change, so always go by the signs on the road.") if main_lim else f"The limit for {full} is not recorded in the map data. Go by the signs: where there are street lights and no signs, it is 30 mph."),
            (f"How long is {nm}?", f"About {length_txt} as mapped within Greater Manchester."),
            (f"How many collisions have there been on {nm}?", f"Police recorded {f['n']} injury collisions within 20 metres of the street between {yrs[0]} and {yrs[-1]}, {f['serious']} of them involving a death or serious injury."),
            (f"Do you give driving lessons near {nm}?", f"Yes. We pick up across {boro}, at £35 an hour for manual or automatic.")]
    stats = [(f"{main_lim[0]} mph" if main_lim else "n/a", "main speed limit"), (f"{s['km']:.1f} km", "length"), (str(f["n"]), "reported collisions, 5 years"), ("£35", "per hour")]
    keys = [f"{nm} runs about {length_txt} through {boro}{also}.", f"Main limit: {main_lim[0]} mph." if main_lim else "Limit not mapped: go by the signs.", f"{f['n']} reported collisions along it in five years ({s['rate']:.1f} per km)."] + [t for t, _ in advice[:2]]
    desc = f"{full}{f' ({ref})' if ref else ''}: speed limits, length, signals and crossings, where and when collisions happen, and driving lessons from £35 an hour."
    title = next((t for t in (f"{full}: Speed Limits, Crossings and Collisions", f"{full}: Speed Limit and Road Guide", f"{full}: Road Guide") if len(t) <= 62), f"{s['label']}: Road Guide")
    return path, shell(path, title, "Street guide", [("Street guides", "streets.html"), (s["label"], path)], f"{full}: the street guide.", desc, stats, keys, body, faqs, SRC,
                       [("roads.html", "Roads", "Road guides by number", "Every A and B road."), ("research/greater-manchester-junction-collisions.html", "Research", "Junction collisions", "Where and how they happen."),
                        ("driving-quiz.html", "Quiz", "Driving quizzes by topic", "A question, the answer and the rule.")],
                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)


def all_pages(sector_index, district_codes, road_index, ward_index):
    sector_paths = {s: p for p, s, _ in sector_index}
    road_pages = {r: p for p, r, _ in road_index}
    ward_paths = {(council, ward): p for p, ward, council in ward_index}
    streets = _load()
    med = {k: statistics.median([o["feat"][k] / o["km"] for o in streets]) for k, _ in FEATS}
    out = dict(street_page(s, streets, med, sector_paths, district_codes, road_pages, ward_paths) for s in streets)
    groups = collections.defaultdict(list)
    for s in sorted(streets, key=lambda s: s["name"]):
        groups[s["council"]].append(s)
    lim = lambda s: (lambda x: f"{max(x, key=lambda y: y[1])[0]} mph" if x else "n/a")(_limits(s)[0])
    body = f"""<p class="lead">{len(streets)} street guides for Greater Manchester's main named streets. Each gives the speed limits along the street, its length, the signals and crossings on it, and the collisions police recorded along it in five years.</p>
{"".join(f'<h2>{g}</h2><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Street</th><th>Length</th><th>Main limit</th><th>Collisions</th><th>Per km</th></tr></thead><tbody>' + "".join(f'<tr><td><b><a href="{path_of(s)}">{s["label"]}</a></b></td><td>{s["km"]:.1f} km</td><td>{lim(s)}</td><td>{len(s["cols"])}</td><td>{s["rate"]:.1f}</td></tr>' for s in ss) + '</tbody></table></div>' for g, ss in sorted(groups.items()))}
<h2>How these are measured</h2>
<p>A street is the named road as drawn in OpenStreetMap, joined where its pieces touch, and clipped to Greater Manchester. Speed limits, one-way sections and lanes are as mapped there. Collisions are police-reported injury collisions from 2021 to 2025 in Department for Transport road safety data that fall within 20 metres of the street's line, so a collision at a junction counts for both streets. A street gets a guide with at least {MIN}, or with 5 to 9 when its speed limit is mapped for at least 80% of its length and at least five road features are mapped along it. Streets are listed under the council where most of those collisions were recorded.</p>
<p><a href="roads.html">Road guides by number →</a> · <a href="destinations.html">Destination guides →</a> · <a href="neighbourhoods.html">Local road guides →</a></p>"""
    faqs = [("Why is my street missing?", f"Only main named streets with at least 5 recorded injury collisions along them in five years, and well-mapped speed limits, have a guide. Quiet residential streets do not have enough recorded to say anything reliable."),
            ("Are the speed limits official?", "No. They are as mapped by OpenStreetMap volunteers, which is generally accurate but can be out of date. The signs on the road are what count.")]
    out["streets.html"] = shell("streets.html", "Street Guides: Speed Limits and Collisions, Greater Manchester", "Street guide", [("Street guides", "streets.html")], "Street guides for Greater Manchester.",
                                f"{len(streets)} guides to Greater Manchester's main streets: speed limits, length, signals and crossings, and five years of collision records for each.",
                                [(str(len(streets)), "streets"), (str(len(groups)), "boroughs"), ("20 m", "collision range"), ("£35", "per hour")],
                                [f"{len(streets)} streets, each measured along its own line.", "Speed limits as mapped: always go by the signs."], body, faqs, SRC,
                                [("roads.html", "Roads", "Road guides by number", "Every A and B road."), ("destinations.html", "Places", "Destination guides", "Stops, shops, junctions."), ("wards.html", "Wards", "Ward guides", "By council ward.")],
                                side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="areas.html", side_html=SIDE)
    return out, [(path_of(s), s["name"], s["council"]) for s in streets]
