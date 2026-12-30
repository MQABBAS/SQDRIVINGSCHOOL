"""Flagship pages: one page per major search, each built on figures no other school publishes, with the booking wizard straight under the title.
Data: DVSA results for the nine Greater Manchester test centres (_build/data/dvsa_centres_gm.json, Open Government Licence v3.0) and enquiry totals
counted in the DriveSQ booking system (DriveSQ owns and runs SQ Driving School; totals only, nothing about any person).
intensive_mcr() -> intensive.html, the page for "intensive driving course manchester" and "crash course driving manchester"."""
import json, os
from layout import page, page_hero, cta, icon, SITE
import pages_book as K

D = json.load(open(os.path.join(os.path.dirname(__file__), "data", "dvsa_centres_gm.json"), encoding="utf-8"))
Y = "2025-26"
SHORT = {"cheetham-hill": "Cheetham Hill", "west-didsbury": "West Didsbury", "sale": "Sale", "chadderton": "Chadderton", "bredbury": "Bredbury", "bury": "Bury",
         "rochdale": "Rochdale", "bolton": "Bolton", "atherton": "Atherton"}
DSQ = "https://www.drivesq.co.uk/"
DVSA = "https://www.gov.uk/government/statistical-data-sets/car-driving-test-data-by-test-centre"
ENQ = {"n": 561, "intensive": 10, "from": "27 August", "to": "30 December 2026"}      # DriveSQ booking system, Greater Manchester postcodes
CHECKED = "30 December 2026"
pct = lambda v: f"{v:g}%"


def C(k): return D["centres"][k]
def table(head, rows, note=""):
    return ('<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>" + (f'<p class="note mt-1">{note}</p>' if note else ""))
def sec(eye, title, lead, inner, alt=False, sid=""):
    return (f'<section class="section{" section--alt" if alt else ""}"{f" id={chr(34)}{sid}{chr(34)}" if sid else ""}><div class="container" style="max-width:1000px"><div class="section__head">'
            f'<div class="eyebrow">{eye}</div><h2>{title}</h2>' + (f'<p class="lead">{lead}</p>' if lead else "") + f"</div>{inner}</div></section>\n")
def cards(items, n=3):
    return f'<div class="grid grid--{n}" data-stagger=".08">' + "".join(f'<article class="card" data-reveal="up"><h3>{a}</h3><p class="mb-0">{b}</p></article>' for a, b in items) + "</div>"
def booking_top(lead):
    return ('<section class="section--tight" id="book"><div class="container" style="max-width:900px"><div class="section__head center"><div class="eyebrow">Book with SQ · part of DriveSQ</div>'
            f'<h2>Book in 60 seconds</h2><p class="lead">{lead}</p></div>' + K.wizard_html() + "</div></section>\n")


def intensive_mcr():
    root = ""; keys = list(SHORT)
    wait = {k: C(k)["waits"][-1] for k in keys}; wmo = wait[keys[0]]["mo"].replace("-", " ")
    order = sorted(keys, key=lambda k: wait[k]["med"] or 99)
    wrows = [(f"<b>{SHORT[k]}</b>", f"{wait[k]['med']:g} weeks", pct(C(k)["years"][Y]["p"]), pct(C(k)["first"][Y]["p"]), f"{C(k)['years'][Y]['n']:,}") for k in order]
    quick, slow = order[0], order[-1]
    mrows = []
    for k in keys:
        ms = [m for m in C(k)["months"] if m["n"] >= 100]; b = max(ms, key=lambda m: m["p"]); w = min(ms, key=lambda m: m["p"])
        mrows.append((f"<b>{SHORT[k]}</b>", f"{b['mo']} ({pct(b['p'])})", f"{w['mo']} ({pct(w['p'])})", f"{b['p'] - w['p']:.1f} points"))
    ages = ["17", "18", "21", "25"]
    arows = []
    for k in keys:
        a = {x["age"]: x["p"] for x in C(k)["age"]}
        arows.append([f"<b>{SHORT[k]}</b>"] + [pct(a[g]) if g in a else "—" for g in ages])
    zero = sum(C(k)["first"][Y].get("zero") or 0 for k in keys); firsts = sum(C(k)["first"][Y]["n"] for k in keys)
    canc = sum(C(k)["cancel"]["total"] for k in keys); tests = sum(C(k)["years"][Y]["n"] for k in keys)
    hrs = "".join(f'<input type="radio" name="ihours" id="ih{h}" value="{h}" {"checked" if h == 20 else ""}><label for="ih{h}">{h} hrs</label>' for h in (10, 20, 30, 40))
    wks = "".join(f'<input type="radio" name="iweeks" id="iw{w}" value="{w}" {"checked" if w == 2 else ""}><label for="iw{w}">{w} week{"s" if w > 1 else ""}</label>' for w in (1, 2, 3, 4))
    faqs = [("How long does an intensive driving course take in Manchester?", f"The lessons take 1 to 4 weeks. The wait for a test is the longer part: in {wmo} the median wait at Greater Manchester test centres ran from {wait[quick]['med']:g} weeks at {SHORT[quick]} to {wait[slow]['med']:g} weeks at {SHORT[slow]}. Book your test first, then put the course in the weeks before it."),
            ("Can you guarantee a test date at the end of the course?", "No, and no school honestly can. Since 12 May 2026 only the learner can book a car test, on GOV.UK. We plan the course around the date you get."),
            ("How many hours do I need?", "A complete beginner usually needs about 40 hours. With some lessons behind you, 20 to 30. If you are close to test standard or failed recently, 10. DVSA's Ready to Pass? campaign gives 45 hours of lessons plus 22 of private practice as the average for all learners."),
            ("Do I need to pass my theory test first?", "Yes. You cannot book a practical test until you have passed the theory test. Book the theory before you book the course."),
            ("Is a crash course the same as an intensive course?", "Yes. Both mean the same thing: your lessons packed into days or weeks, usually 2 to 4 hours a day, instead of one lesson a week."),
            ("Is an intensive course harder to pass?", "It is tiring, and there is less time for things to sink in between lessons. It works best when you already have a test date, can practise between sessions, and have driven a little before."),
            ("What happens if I fail at the end?", "You must wait at least 10 working days before you can take the test again, and you book and pay DVSA for a new test. We will tell you which faults to fix and how many more hours that needs."),
            ("Can I do an intensive course in an automatic?", "Yes, at the same price as manual. Tell us in the form."),
            ("Which Manchester test centre should I book for an intensive course?", f"The one nearest where you will have lessons, so you practise on the roads around it. Check the waiting time table on this page: it changes a lot between centres."),
            ("How much is an intensive driving course in Manchester?", "Use the planner on this page: pick your hours and weeks and it shows the cost at our standard prices. The DVSA test fee of £62 on a weekday is paid separately to DVSA.")]
    body = page_hero("Intensive &amp; crash courses", "Intensive driving course Manchester.", "Your lessons packed into 1 to 4 weeks, manual or automatic, anywhere in Greater Manchester. Planned around your test date, with the real waiting times below.", ["Intensive driving course Manchester"], root)
    body += booking_top("Tell us your hours and your test date if you have one. It goes straight to the SQ Driving School team and a real person replies, usually within the hour.")
    body += sec("The honest order", "Book the test first, then the course", "Most crash course adverts skip this. The test wait decides everything.",
                cards([("1. Pass your theory", "You cannot book a practical test without it."), ("2. Book the practical test yourself", "On GOV.UK. Slots are released 24 weeks ahead, at 6am on Mondays. Only the learner can book."),
                       ("3. Put the course in front of the date", "We pack your hours into the 1 to 4 weeks before the test, so it is fresh on the day.")]))
    body += sec("DVSA data", f"How long you wait for a test at each Manchester centre", f"Median wait in {wmo}, with each centre's {Y} pass rates. Shortest wait first.",
                table(["Test centre", f"Median wait ({wmo})", f"Pass rate {Y}", "First attempt", "Tests taken"], wrows,
                      f'Source: <a class="red" href="{DVSA}" rel="noopener" target="_blank">DVSA driving test data</a>, Open Government Licence v3.0. Waits change month to month: check GOV.UK when you book.') +
                f'<p data-reveal="up"><b>What it means for a crash course.</b> The gap between {SHORT[quick]} ({wait[quick]["med"]:g} weeks) and {SHORT[slow]} ({wait[slow]["med"]:g} weeks) is {wait[slow]["med"] - wait[quick]["med"]:g} weeks. '
                "A booked test can only be moved to one of the three centres nearest to it, and only twice, so choose the centre carefully the first time.</p>", alt=True, sid="waits")
    body += f"""<section class="section" id="planner"><div class="container"><div class="tool neon-border" data-tool="intensive" data-reveal="up">
  <div class="tool__head"><div class="card__icon">{icon('bolt')}</div><div><h3>Intensive course planner</h3><p class="mb-0 note">Choose hours and weeks to see your schedule and cost.</p></div></div>
  <div class="grid grid--2"><div>
    <div class="field"><span class="label">Course hours</span><div class="seg">{hrs}</div></div>
    <div class="field"><span class="label">Over how long?</span><div class="seg">{wks}</div></div>
    <div class="field"><span class="label">NHS / student / M16·M18·M19?</span><div class="seg"><input type="radio" name="idisc" id="id0" value="no" checked><label for="id0">No</label><input type="radio" name="idisc" id="id1" value="yes"><label for="id1">Yes</label></div></div>
  </div><div class="result is-visible js-plan" style="margin-top:0"></div></div>
  <p class="note">The lesson cost uses our standard prices (£35/hr; discounted blocks £320). Your practical test is booked separately with the DVSA.</p>
</div></div></section>
"""
    body += sec("Which course", "How many hours do you need?", "", cards([("10 hours", "Close to test standard, or failed recently and need the faults fixed."), ("20 hours", "You have had lessons before and need to pull it together."),
                ("30 hours", "You know the basics but need a full programme."), ("40 hours", "Complete beginner, from the first lesson to test standard.")], 4), alt=True)
    body += sec("DVSA data", "The best and worst month to take your test", f"Pass rate by month at each centre, April 2025 to March 2026. If you can choose when your course ends, this is worth knowing.",
                table(["Test centre", "Highest month", "Lowest month", "Gap"], mrows, f'Source: <a class="red" href="{DVSA}" rel="noopener" target="_blank">DVSA</a>. Months with fewer than 100 tests are left out. A month\'s rate reflects who took tests then as well as the conditions.'), sid="months")
    body += sec("DVSA data", "Pass rates by age at Manchester test centres", f"{Y}. Younger learners pass more often at every centre, which matters if you are weighing up a fast course.",
                table(["Test centre"] + [f"Age {g}" for g in ages], arows, f'Source: <a class="red" href="{DVSA}" rel="noopener" target="_blank">DVSA</a>, {Y}.'), alt=True, sid="ages")
    body += sec("Straight answers", "Is an intensive course right for you?", "",
                cards([("It suits you if", "You have a test date, a week or more you can give to it, and some driving behind you. Or a job, a move or a deadline that needs a licence."),
                       ("Think twice if", "You have never driven and have no test date. Weekly lessons while you wait for the test usually cost the same and give skills longer to settle."),
                       ("What the numbers say", f"Only {ENQ['intensive']} of {ENQ['n']} Greater Manchester enquiries to DriveSQ, which owns and runs SQ, asked for an intensive course between {ENQ['from']} and {ENQ['to']}. Most people learn weekly. An intensive course is the right tool for a few, not a shortcut for everyone.")]) +
                f'<p class="mt-2" data-reveal="up">Across the nine centres in {Y}, {zero:,} learners passed first time with zero driving faults, out of {firsts:,} first attempts. DVSA cancelled {canc:,} tests at these centres in the year, '
                f"about 1 in {round(tests / canc)} of those taken, for examiner absence, weather and other reasons. If DVSA cancels yours you get a new date free, so leave room in your plan.</p>")
    body += sec("DVSA rules", "The rules that shape a crash course", "", cards([("Theory before practical", "You must pass the theory test before you can book the practical."), ("Only you can book", "Since 12 May 2026 only the learner can book, change or cancel a car test."),
                ("2 changes, 10 working days", "A booking can be changed twice. Give 10 full working days' notice to keep your fee."), ("3 nearest centres", "Since 9 June 2026 a test can only be moved to one of the three centres nearest to it."),
                ("10 working days after a fail", "You must wait at least 10 working days before retaking the test."), ("Motorways", "Learners may use motorways only with an approved driving instructor in a dual-controlled car.")]) +
                '<p class="note mt-1">Sources: <a class="red" href="https://www.gov.uk/book-driving-test" rel="noopener" target="_blank">GOV.UK — book your driving test</a>; '
                '<a class="red" href="https://www.gov.uk/guidance/changes-to-driving-test-booking-rules-in-2026" rel="noopener" target="_blank">changes to booking rules in 2026</a>; '
                f'<a class="red" href="https://www.gov.uk/driving-test/driving-test-faults-result" rel="noopener" target="_blank">driving test result</a>. Checked {CHECKED}.</p>', alt=True)
    body += sec("More", "Go deeper", "", '<div class="hero__badges">' + "".join(f'<a class="chip" href="{u}">{t}</a>' for u, t in [("test-centres.html", "Test centre guide"), ("pass-driving-test-fast-manchester.html", "How to pass fast in Manchester"),
                ("automatic-driving-lessons-manchester.html", "Automatic lessons"), ("prices.html", "Prices"), ("driving-lessons-manchester.html", "Driving lessons Manchester"),
                (DSQ + "driving-lessons-manchester.html", "DriveSQ: all 9 test centres compared"), (DSQ + "intensive-driving-course-manchester.html", "DriveSQ: intensive courses")]) + "</div>")
    body += sec("Questions", "Intensive driving course Manchester: FAQs", "", '<div class="faq">' + "".join(f'<details data-reveal="up"><summary>{q}</summary><div>{a}</div></details>' for q, a in faqs) + "</div>", alt=True)
    body += cta(root, "Need your licence fast?")
    u = SITE + "/intensive.html"
    schema = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
              {"@context": "https://schema.org", "@type": "Service", "name": "Intensive driving course in Manchester", "serviceType": "Intensive driving course", "url": u, "provider": {"@id": SITE + "/#org"},
               "areaServed": [{"@type": "City", "name": "Manchester"}, {"@type": "AdministrativeArea", "name": "Greater Manchester"}]},
              {"@context": "https://schema.org", "@type": "Dataset", "name": "Driving test waiting times, monthly pass rates and pass rates by age at Greater Manchester test centres", "url": u + "#waits",
               "description": f"Median driving test wait by centre ({wmo}), highest and lowest pass-rate month and pass rates by age for nine Greater Manchester test centres, {Y}. Source: DVSA.",
               "license": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/", "isBasedOn": DVSA, "creator": {"@id": SITE + "/#org"}}]
    return page("intensive.html", "Intensive Driving Course Manchester | Crash Courses | SQ",
                f"Intensive driving courses in Manchester, 10 to 40 hours over 1 to 4 weeks. Real test waiting times for all 9 centres, best months to pass, and an honest planner.", body, root, schema=schema)


# ───────────── data sections added to existing pages, and the booking wizard moved to the top (UPGRADES) ─────────────
KEYS = list(SHORT)
NAT = D["national"]
DIST = [("M14", "Fallowfield, Rusholme, Moss Side", 24), ("M19", "Levenshulme, Burnage", 20), ("M22", "Wythenshawe, Northenden", 19), ("M34", "Denton, Audenshaw", 18), ("SK3", "Edgeley, Cheadle Heath", 17),
        ("M20", "Didsbury, Withington", 16), ("M27", "Swinton, Pendlebury", 15), ("M30", "Eccles", 15), ("SK8", "Cheadle, Gatley", 15), ("M40", "Moston, Newton Heath", 14), ("M18", "Gorton, Abbey Hey", 14), ("SK5", "Reddish", 14)]
SRC = f'Source: <a class="red" href="{DVSA}" rel="noopener" target="_blank">DVSA driving test data</a>, Open Government Licence v3.0.'
OWN = f"Counted in the DriveSQ booking system (DriveSQ owns and runs SQ Driving School), {ENQ['from']} to {ENQ['to']}. Totals only."
yr = lambda k, y: C(k)["years"].get(y) or {}
def P(v): return pct(v) if v is not None else "—"
def manual_rate(k, y=Y):
    t, a = yr(k, y), C(k)["auto"].get(y)
    if not t or not a or not t.get("pass"): return None, None
    n = t["n"] - a["n"]
    return round(100 * (t["pass"] - a["n"] * a["p"] / 100) / n, 1), n


def s_history():
    rows = [(f"<b>{SHORT[k]}</b>", P(yr(k, "2015-16").get("p")), P(yr(k, "2019-20").get("p")), P(yr(k, "2022-23").get("p")), f"<b>{P(yr(k, Y).get('p'))}</b>", f"{yr(k, Y)['n']:,}") for k in sorted(KEYS, key=lambda k: -yr(k, Y)["p"])]
    rows.append(("Great Britain", P(NAT["years"]["2015-16"]["p"]), P(NAT["years"]["2019-20"]["p"]), P(NAT["years"]["2022-23"]["p"]), f"<b>{P(NAT['years'][Y]['p'])}</b>", f"{NAT['years'][Y]['n']:,}"))
    return sec("DVSA data", "Manchester driving test pass rates over ten years", "Every Greater Manchester test centre, from 2015-16 to 2025-26.",
               table(["Test centre", "2015-16", "2019-20", "2022-23", Y, f"Tests {Y}"], rows, SRC), alt=True, sid="pass-rates")


def s_auto():
    rows = []
    for k in KEYS:
        a = C(k)["auto"]; rows.append((f"<b>{SHORT[k]}</b>", P((a.get("2015-16") or {}).get("p")), P((a.get("2019-20") or {}).get("p")), f"<b>{P(a[Y]['p'])}</b>", f"{a[Y]['n']:,}", f"{round(100 * a[Y]['n'] / yr(k, Y)['n'])}%"))
    return sec("DVSA data", "Automatic pass rates at Manchester test centres, then and now", "The automatic pass rate has risen at most centres as more people take the test in an automatic.",
               table(["Test centre", "Automatic 2015-16", "Automatic 2019-20", f"Automatic {Y}", f"Automatic tests {Y}", "Share of the centre's tests"], rows, SRC), alt=True, sid="auto-rates")


def s_manual():
    rows = []
    for k in KEYS:
        m, n = manual_rate(k); m0, _ = manual_rate(k, "2019-20")
        rows.append((f"<b>{SHORT[k]}</b>", P(m0), f"<b>{P(m)}</b>", P(C(k)["auto"][Y]["p"]), f"{n:,}", f"{round(100 * n / yr(k, Y)['n'])}%"))
    return sec("DVSA data", "Manual pass rates at Manchester test centres", "Manual passes more often than automatic at every Greater Manchester centre, and most tests are still taken in a manual.",
               table(["Test centre", "Manual 2019-20", f"Manual {Y}", f"Automatic {Y}", f"Manual tests {Y}", "Share of the centre's tests"], rows, SRC + " Manual figures are worked out as all tests minus automatic tests."), alt=True, sid="manual-rates")


def s_women():
    rows = []
    for k in sorted(KEYS, key=lambda k: -yr(k, Y)["f"]):
        t, o = yr(k, Y), yr(k, "2015-16")
        rows.append((f"<b>{SHORT[k]}</b>", f"<b>{P(t['f'])}</b>", P(t["m"]), f"{t['m'] - t['f']:.1f} points", P(o.get("f")), f"{t['fn']:,}", f"{round(100 * t['fn'] / t['n'])}%"))
    g = NAT["years"][Y]; g0 = NAT["years"]["2015-16"]
    return sec("DVSA data", "Women's driving test pass rates at Manchester test centres", f"{Y}, with the gap to men and where each centre stood ten years ago.",
               table(["Test centre", f"Women {Y}", f"Men {Y}", "Gap", "Women 2015-16", "Tests taken by women", "Share of tests"], rows, SRC) +
               f'<p data-reveal="up"><b>The gap is closing.</b> Across Great Britain women passed {P(g["f"])} of tests in {Y} against {P(g["m"])} for men, a gap of {g["m"] - g["f"]:.1f} points. In 2015-16 it was {g0["m"] - g0["f"]:.1f} points. '
               "A pass rate describes everyone who took a test, not any one learner: preparation matters far more than who is teaching you or who you are.</p>", alt=True, sid="women")


def s_demand(title="Where Greater Manchester learners are booking from"):
    rows = [(f"<b>{d}</b>", a, str(n)) for d, a, n in DIST]
    return sec("Our own numbers", title, f"The postcode districts sending the most enquiries, out of {ENQ['n']}.", table(["Postcode district", "Areas", "Enquiries"], rows, OWN), sid="demand")


def s_first():
    rows = [(f"<b>{SHORT[k]}</b>", f"<b>{P(C(k)['first'][Y]['p'])}</b>", f"{C(k)['first'][Y]['n']:,}", f"{C(k)['first'][Y].get('zero') or 0:,}", P(yr(k, Y)["p"])) for k in sorted(KEYS, key=lambda k: -C(k)["first"][Y]["p"])]
    return sec("DVSA data", "First-attempt pass rates at Manchester test centres", f"{Y}. The last column but one counts learners who passed first time with zero driving faults.",
               table(["Test centre", "First-attempt pass rate", "First attempts", "Zero-fault first-time passes", "All attempts"], rows, SRC), alt=True, sid="first-time")


def s_near():
    area = {"cheetham-hill": "City centre, Cheetham, Crumpsall, Blackley, Moston, Salford", "west-didsbury": "Fallowfield, Withington, Didsbury, Chorlton, Levenshulme, Wythenshawe", "sale": "Sale, Stretford, Urmston, Altrincham",
            "chadderton": "Oldham, Failsworth, Middleton", "bredbury": "Stockport, Reddish, Denton, Hyde", "bury": "Bury, Prestwich, Whitefield, Radcliffe", "rochdale": "Rochdale, Heywood, Littleborough",
            "bolton": "Bolton, Farnworth, Horwich", "atherton": "Atherton, Leigh, Tyldesley, Wigan side"}
    rows = [(f"<b>{SHORT[k]}</b>", area[k], P(yr(k, Y)["p"]), f"{C(k)['waits'][-1]['med']:g} weeks") for k in KEYS]
    return sec("Near you", "Your nearest driving test centre, by area", "Lessons work best on the roads around the centre you will test at.",
               table(["Test centre", "Nearest for", f"Pass rate {Y}", "Median test wait"], rows, SRC + f" Waits are for {C(KEYS[0])['waits'][-1]['mo'].replace('-', ' ')}."), alt=True, sid="nearest-centre")


UPGRADES = {"driving-lessons-manchester.html": lambda: s_history() + s_demand(),
            "automatic-driving-lessons-manchester.html": s_auto,
            "manual-driving-lessons-manchester.html": s_manual,
            "female-driving-instructor-manchester.html": s_women,
            "driving-instructors-manchester.html": lambda: s_demand("Where our instructors are most in demand") + s_first(),
            "driving-lessons-near-me.html": lambda: s_near() + s_demand()}


# ───────────── local sections: the same idea for every borough, service and neighbourhood page, using the test centres nearest that place ─────────────
BORO = {"manchester": ("Manchester", ["cheetham-hill", "west-didsbury"]), "salford": ("Salford", ["cheetham-hill", "sale", "atherton"]), "trafford": ("Trafford", ["sale", "west-didsbury"]),
        "stockport": ("Stockport", ["bredbury", "west-didsbury"]), "tameside": ("Tameside", ["bredbury", "chadderton"]), "oldham": ("Oldham", ["chadderton", "rochdale"]),
        "rochdale": ("Rochdale", ["rochdale", "bury"]), "bury": ("Bury", ["bury", "bolton"]), "bolton": ("Bolton", ["bolton", "atherton"]), "wigan": ("Wigan", ["atherton", "bolton"])}
YEARS = ["2015-16", "2017-18", "2019-20", "2021-22", "2022-23", "2023-24", "2024-25", Y]
FEE = 62
names = lambda cs: " and ".join(SHORT[k] for k in cs) if len(cs) < 3 else ", ".join(SHORT[k] for k in cs[:-1]) + " and " + SHORT[cs[-1]]
def _where(cs, place): return f"the test centre{'s' if len(cs) > 1 else ''} nearest {place}" if place else "every Greater Manchester test centre"


def l_history(cs, place):
    rows = [[f"<b>{SHORT[k]}</b>"] + [P(yr(k, y).get("p")) for y in YEARS] for k in cs] + [["Great Britain"] + [P(NAT["years"][y]["p"]) for y in YEARS]]
    return sec("DVSA data", f"Driving test pass rates near {place}, year by year" if place else "Greater Manchester pass rates, year by year", f"All car tests at {_where(cs, place)}.", table(["Test centre"] + YEARS, rows, SRC), alt=True, sid="local-pass-rates")


def l_auto(cs, place):
    rows = [[f"<b>{SHORT[k]}</b>"] + [P((C(k)["auto"].get(y) or {}).get("p")) for y in YEARS] + [f"{C(k)['auto'][Y]['n']:,}"] for k in cs]
    rows.append(["Great Britain"] + [P((NAT["auto"].get(y) or {}).get("p")) for y in YEARS] + [f"{NAT['auto'][Y]['n']:,}"])
    k = cs[0]; a0 = C(k)["auto"].get("2015-16"); a1 = C(k)["auto"][Y]
    grow = f'<p data-reveal="up">At {SHORT[k]}, automatic tests rose from {a0["n"]:,} in 2015-16 to {a1["n"]:,} in {Y}, now {round(100 * a1["n"] / yr(k, Y)["n"])}% of all tests there.</p>' if a0 else ""
    return sec("DVSA data", f"Automatic pass rates near {place}, year by year" if place else "Automatic pass rates, year by year", f"Tests taken in an automatic at {_where(cs, place)}.",
               table(["Test centre"] + YEARS + [f"Automatic tests {Y}"], rows, SRC) + grow, alt=True, sid="local-automatic")


def l_manual(cs, place):
    ys = [y for y in YEARS if all(manual_rate(k, y)[0] for k in cs)]
    rows = [[f"<b>{SHORT[k]}</b>"] + [P(manual_rate(k, y)[0]) for y in ys] + [P(C(k)["auto"][Y]["p"])] for k in cs]
    return sec("DVSA data", f"Manual pass rates near {place}, year by year" if place else "Manual pass rates, year by year", f"Tests taken in a manual at {_where(cs, place)}, with this year's automatic rate for comparison.",
               table(["Test centre"] + ys + [f"Automatic {Y}"], rows, SRC + " Manual figures are all tests minus automatic tests."), alt=True, sid="local-manual")


def l_age(cs, place, ages=("17", "18", "19", "20", "21", "23", "25")):
    rows = []
    for k in cs:
        a = {x["age"]: x for x in C(k)["age"]}
        rows.append([f"<b>{SHORT[k]}</b>"] + [P(a[g]["p"]) if g in a else "—" for g in ages])
    return sec("DVSA data", f"Pass rate by age near {place}" if place else "Pass rate by age", f"{Y} at {_where(cs, place)}. The rate falls with age at every centre, so older learners gain most from proper preparation.",
               table(["Test centre"] + [f"Age {g}" for g in ages], rows, SRC), alt=True, sid="local-age")


def l_months(cs, place):
    out = ""
    for k in cs[:2]:
        ms = C(k)["months"]; b = max(ms, key=lambda m: m["p"]); w = min(ms, key=lambda m: m["p"])
        out += f"<h3 class=\"mt-2\">{SHORT[k]}</h3>" + table([m["mo"].split()[0][:3] + " " + m["mo"].split()[1][2:] for m in ms], [[P(m["p"]) for m in ms], [f"{m['n']:,}" for m in ms]],
                                                             f"Top row pass rate, bottom row tests taken. Highest: {b['mo']} ({P(b['p'])}). Lowest: {w['mo']} ({P(w['p'])}).")
    return sec("DVSA data", f"Pass rate month by month near {place}" if place else "Pass rate month by month", "April 2025 to March 2026.", out + f'<p class="note">{SRC}</p>', alt=True, sid="local-months")


def l_waits(cs, place):
    pick = [w for w in C(cs[0])["waits"] if w.get("med") is not None][-6:]; mos = [w["mo"] for w in pick]
    rows = []
    for k in cs:
        m = {w["mo"]: w for w in C(k)["waits"]}
        rows.append([f"<b>{SHORT[k]}</b>"] + [f"{m[x]['med']:g} wk" if x in m and m[x].get("med") is not None else "—" for x in mos])
    return sec("DVSA data", f"Driving test waiting times near {place}" if place else "Driving test waiting times", f"Median weeks from booking to test at {_where(cs, place)}, last six months of DVSA figures.",
               table(["Test centre"] + [x.replace("-", " ")[:3] + " " + x[-2:] for x in mos], rows, SRC + " Book on GOV.UK; slots are released 24 weeks ahead at 6am on Mondays."), alt=True, sid="local-waits")


def l_first(cs, place):
    rows = []
    for k in cs:
        f, t = C(k)["first"][Y], yr(k, Y); rn = t["n"] - f["n"]; rp = round(100 * (t["pass"] - f["n"] * f["p"] / 100) / rn, 1)
        rows.append((f"<b>{SHORT[k]}</b>", P(f["p"]), f"{f['n']:,}", P(rp), f"{rn:,}", f"{f.get('zero') or 0:,}"))
    return sec("DVSA data", f"First attempt or retake: pass rates near {place}" if place else "First attempt or retake: pass rates", f"{Y} at {_where(cs, place)}.",
               table(["Test centre", "First-attempt pass rate", "First attempts", "Retake pass rate", "Retakes", "Zero-fault first-time passes"], rows, SRC + " Retake figures are all tests minus first attempts."), alt=True, sid="local-first")


def l_cost(cs, place):
    rows = []
    for k in cs:
        p = yr(k, Y)["p"]; n = 100 / p
        rows.append((f"<b>{SHORT[k]}</b>", P(p), f"{n:.1f}", f"£{round(n * FEE)}", f"£{round((n - 1) * (FEE + 70))}"))
    return sec("The real cost", f"What a failed test costs near {place}" if place else "What a failed test costs", "The cheapest lesson is not the cheapest way to a licence. Every failed test means another DVSA fee, a 2-hour lesson for the car on the day, and a new wait.",
               table(["Test centre", f"Pass rate {Y}", "Average tests per licence", "Average DVSA fees", "Average cost of the extra tests"], rows,
                     SRC + f" Worked out from the pass rate: tests per licence is 100 divided by the pass rate. DVSA weekday fee £{FEE}; test-day car and lesson taken as 2 hours at £35."), alt=True, sid="local-cost")


def l_cancel(cs, place):
    rows = [(f"<b>{SHORT[k]}</b>", f"{C(k)['cancel']['leave']:,}", f"{C(k)['cancel']['weather']:,}", f"{C(k)['cancel']['medical']:,}", f"<b>{C(k)['cancel']['total']:,}</b>", f"1 in {round(yr(k, Y)['n'] / C(k)['cancel']['total'])}") for k in cs]
    return sec("DVSA data", f"Tests cancelled by DVSA near {place}" if place else "Tests cancelled by DVSA", f"{Y}. If DVSA cancels, you get a new date free and can claim out-of-pocket costs if you had less than 3 clear working days' notice.",
               table(["Test centre", "Examiner unavailable", "Weather", "Car, medical or other", "Total", "Compared with tests taken"], rows, SRC), alt=True, sid="local-cancelled")


SVC = {"automatic-driving-lessons": (l_auto, l_first), "manual-driving-lessons": (l_manual, l_first), "intensive-driving-courses": (l_waits, l_months), "refresher-driving-lessons": (l_age, l_history),
       "adult-driving-lessons": (l_age, l_first), "nervous-driver-lessons": (l_first, l_age), "beginner-driving-lessons": (l_first, l_waits), "failed-driving-test-lessons": (l_first, l_cost),
       "mock-driving-tests": (l_first, l_months), "motorway-driving-lessons": (l_history, l_age), "pass-plus-courses": (l_history, l_months), "student-driving-lessons": (l_age, l_waits),
       "nhs-driving-lessons": (l_waits, l_history), "affordable-driving-lessons": (l_cost, l_history), "theory-test-support": (l_waits, l_cancel)}
_HOOD = {}
def _hood_boro(slug):
    if not _HOOD:
        import pages_seo
        for h in pages_seo.neighbourhoods(): _HOOD[h["slug"]] = h
    h = _HOOD.get(slug)
    if not h: return None
    b = h["borough"].lower()
    return (h["name"], BORO[b][1]) if b in BORO else None


def local_sections(path):
    """The data sections for a page, chosen from its path. Empty string when the page is not one of ours."""
    if path in UPGRADES: return UPGRADES[path]()
    d, _, f = path.rpartition("/"); f = f[:-5]
    if d == "areas" and f in BORO:
        n, cs = BORO[f]; return l_history(cs, n) + l_waits(cs, n) + l_first(cs, n)
    if d == "services":
        for s, fns in SVC.items():
            if f == s: return "".join(fn(KEYS, "") for fn in fns)
            if f.startswith(s + "-") and f[len(s) + 1:] in BORO:
                n, cs = BORO[f[len(s) + 1:]]; return "".join(fn(cs, n) for fn in fns)
    if d in ("driving-lessons", "automatic-driving-lessons", "manual-driving-lessons"):
        hb = _hood_boro(f)
        if hb:
            n, cs = hb; fns = {"driving-lessons": (l_history, l_waits), "automatic-driving-lessons": (l_auto, l_waits), "manual-driving-lessons": (l_manual, l_waits)}[d]
            return "".join(fn(cs, n) for fn in fns)
    return ""


def _section_around(html, pos):
    """Start and end of the outermost-needed <section> that holds pos, counting nested sections."""
    a = html.rfind("<section", 0, pos); depth = 1; i = pos
    while depth:
        o = html.find("<section", i); c = html.find("</section>", i)
        if c < 0: return None
        if 0 <= o < c: depth += 1; i = o + 8
        else: depth -= 1; i = c + 10
    return a, i


def upgrade(path, html):
    """Move the page's booking wizard section to straight under the title and add the page's data sections after it. Every other part of the page stays as it was."""
    if "data-flagship" in html:
        return html
    extra = local_sections(path)
    if not extra:
        return html
    h0 = html.find('class="page-hero'); w = html.find('data-tool="wizard"')
    j = html.find("</svg>", html.find("</section>", h0))
    if h0 < 0 or w < 0 or j < 0:
        return html
    j += len("</svg>")
    span = _section_around(html, w)
    if not span or span[0] < j:
        return html
    a, b = span
    blk = html[a:b].replace("<section ", "<section data-flagship ", 1).replace('class="section section--alt"', 'class="section--tight"', 1)
    html = html[:a] + html[b:]
    r = "../" if "/" in path else ""
    more = (f'<section class="section--tight"><div class="container" style="max-width:1000px"><p class="note mb-0"><b>More Greater Manchester data:</b> <a class="red" href="{r}driving-test-pass-rates-manchester.html">pass rates at all 9 test centres</a> · '
            f'<a class="red" href="{r}intensive.html">test waiting times and intensive courses</a> · <a class="red" href="{r}driving-school-manchester.html">the full cost of a licence in Manchester</a></p></div></section>')
    return html[:j] + "\n" + blk + "\n" + extra + more + html[j:]


# ───────────── new pages ─────────────
def _faq(faqs): return '<div class="faq">' + "".join(f'<details data-reveal="up"><summary>{q}</summary><div>{a}</div></details>' for q, a in faqs) + "</div>"
def _faq_schema(faqs): return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
def _chips(items): return '<div class="hero__badges">' + "".join(f'<a class="chip" href="{u}">{t}</a>' for u, t in items) + "</div>"
def _dataset(u, name, desc): return {"@context": "https://schema.org", "@type": "Dataset", "name": name, "url": u, "description": desc, "license": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/", "isBasedOn": DVSA, "creator": {"@id": SITE + "/#org"}}


def pass_rates_mcr():
    best = max(KEYS, key=lambda k: yr(k, Y)["p"]); worst = min(KEYS, key=lambda k: yr(k, Y)["p"]); gb = NAT["years"][Y]["p"]
    tot = sum(yr(k, Y)["n"] for k in KEYS); pas = sum(yr(k, Y)["pass"] for k in KEYS); gm = round(100 * pas / tot, 1)
    faqs = [("What is the driving test pass rate in Manchester?", f"Across the nine Greater Manchester test centres {gm}% of car tests were passed in {Y}, from {tot:,} tests. The Great Britain rate was {P(gb)}."),
            ("Which Manchester test centre has the highest pass rate?", f"{SHORT[best]}, at {P(yr(best, Y)['p'])} in {Y}. {SHORT[worst]} was lowest at {P(yr(worst, Y)['p'])}."),
            ("Should I book the centre with the highest pass rate?", "Not for that reason alone. A pass rate describes the learners who tested there, the roads and the mix of first attempts and retakes. You pass more easily on roads you have practised on, so the centre near your lessons is usually the right one."),
            ("Is the automatic pass rate lower than manual?", "Yes, at every Greater Manchester centre. The tables on this page show both."),
            ("What is the first-time pass rate in Manchester?", "It differs by centre and is shown in the first-attempt table on this page, with the number who passed first time with zero faults."),
            ("Do pass rates change through the year?", "Yes. The gap between a centre's best and worst month is several points. The month table on this page shows each one."),
            ("Where do these figures come from?", "DVSA's published driving test statistics by test centre, used under the Open Government Licence v3.0. We do not adjust them.")]
    body = page_hero("DVSA data · all nine centres", "Driving test pass rates Manchester.", f"Every Greater Manchester test centre, {YEARS[0]} to {Y}: all tests, first attempts, automatic, manual, by age and by month.", ["Driving test pass rates Manchester"], "")
    body += booking_top("Learn on the roads around your test centre. Tell us your postcode and we match you to a local instructor.")
    body += sec("The headline", f"{gm}% of Greater Manchester driving tests were passed in {Y}", "",
                cards([(f"{SHORT[best]}: {P(yr(best, Y)['p'])}", "The highest pass rate of the nine centres."), (f"{SHORT[worst]}: {P(yr(worst, Y)['p'])}", "The lowest of the nine."), (f"Great Britain: {P(gb)}", f"The national rate for {Y}, from {NAT['years'][Y]['n']:,} tests.")]))
    body += l_history(KEYS, "") + s_first() + l_first(KEYS, "").replace('id="local-first"', 'id="retakes"').replace("First attempt or retake: pass rates", "Retake pass rates at Manchester test centres")
    body += s_auto() + s_manual() + s_women() + l_age(KEYS, "") 
    mrows = []
    for k in KEYS:
        ms = [m for m in C(k)["months"] if m["n"] >= 100]; b = max(ms, key=lambda m: m["p"]); w = min(ms, key=lambda m: m["p"]); mrows.append((f"<b>{SHORT[k]}</b>", f"{b['mo']} ({P(b['p'])})", f"{w['mo']} ({P(w['p'])})", f"{b['p'] - w['p']:.1f} points"))
    body += sec("DVSA data", "Best and worst month at each centre", "April 2025 to March 2026.", table(["Test centre", "Highest month", "Lowest month", "Gap"], mrows, SRC), sid="months")
    body += l_cost(KEYS, "") + l_cancel(KEYS, "")
    body += sec("How to read this", "What a pass rate does and does not tell you", "", cards([("It describes a crowd", "A centre's rate reflects who tested there: ages, first attempts or retakes, manual or automatic."), ("It is not your odds", "Your own chance depends on your preparation. Examiners mark to the same DVSA standard everywhere."),
                ("Roads matter", "Busy city centres bring more junctions, lanes and hazards per mile. Practise on the roads around your centre.")]))
    body += sec("More", "Go deeper", "", _chips([("test-centres.html", "Test centre guide"), ("intensive.html", "Intensive courses and test waits"), ("research/best-time-to-take-driving-test-manchester.html", "Best time to take a test"),
                ("test-faults.html", "Why people fail"), ("driving-lessons-manchester.html", "Driving lessons Manchester"), (DSQ + "driving-lessons-manchester.html", "DriveSQ: find your nearest centre by postcode")]))
    body += sec("Questions", "Manchester pass rates: FAQs", "", _faq(faqs), alt=True) + cta("", "Pass on the roads you practised on.")
    u = SITE + "/driving-test-pass-rates-manchester.html"
    return page("driving-test-pass-rates-manchester.html", "Driving Test Pass Rates Manchester | All 9 Centres | SQ",
                f"Driving test pass rates at all 9 Greater Manchester test centres, 2015-16 to {Y}: first attempt, automatic, manual, by age and month. DVSA data.", body, "",
                schema=[_faq_schema(faqs), _dataset(u, "Driving test pass rates at Greater Manchester test centres", f"Pass rates for nine Greater Manchester driving test centres, 2015-16 to {Y}: all tests, first attempts, retakes, automatic, manual, by gender, age and month. Source: DVSA.")])


def school_mcr():
    tot = sum(yr(k, Y)["n"] for k in KEYS)
    faqs = [("How much does a driving school cost in Manchester?", "SQ Driving School charges £35 an hour for manual or automatic, taken as 2-hour lessons at £70, or 10 hours for £350 (£320 for NHS staff, students and M16, M18 and M19 postcodes). The table on this page adds DVSA's fees to show the full cost to a licence."),
            ("How many lessons will I need?", "DVSA's Ready to Pass? campaign gives an average of 45 hours of lessons plus 22 hours of private practice. Some learners need fewer, some more."),
            ("Which areas does SQ Driving School cover?", "All ten boroughs of Greater Manchester: Manchester, Salford, Trafford, Stockport, Tameside, Oldham, Rochdale, Bury, Bolton and Wigan."),
            ("Do you teach automatic?", "Yes, at the same price as manual."),
            ("What should I ask a driving school before I book?", "Ask the price per hour and for a block, the lesson length, whether pickup is from your address, what happens if you cancel, which test centre they teach around, and how they track your progress."),
            ("How do I book?", "Use the form at the top of this page. It takes about a minute and a real person replies, usually within the hour.")]
    costs = []
    for h in (20, 30, 45):
        less = h * 35; costs.append((f"<b>{h} hours of lessons</b>", f"£{less:,}", "£34", "£23", f"£{FEE}", f"<b>£{less + 34 + 23 + FEE:,}</b>"))
    body = page_hero("Greater Manchester", "Driving school Manchester.", "Manual and automatic lessons across all ten boroughs at £35 an hour, with the full cost, the real test waits and where learners are booking from.", ["Driving school Manchester"], "")
    body += booking_top("Tell us what you need. It goes straight to the SQ Driving School team and a real person replies, usually within the hour.")
    body += sec("The full cost", "What a driving licence costs in Manchester, start to finish", "Lessons at our price plus the fees you pay to DVLA and DVSA.",
                table(["Lessons", "Lessons at £35/hr", "Provisional licence", "Theory test", "Practical test (weekday)", "Total"], costs,
                      'Fees: <a class="red" href="https://www.gov.uk/driving-test/cost" rel="noopener" target="_blank">GOV.UK driving test costs</a> and <a class="red" href="https://www.gov.uk/apply-first-provisional-driving-licence" rel="noopener" target="_blank">provisional licence</a> (online application). Block bookings lower the lesson total. '
                      f"Checked {CHECKED}."), sid="cost")
    body += s_demand("Where Manchester learners book from") + s_near() + l_cost(KEYS, "") + l_waits(KEYS, "")
    body += sec("Before you book", "Six questions to ask any driving school", "", cards([("What is the price per hour, and for a block?", "Ours: £35 an hour, £350 for 10 hours."), ("How long is each lesson?", "Ours are 2 hours, so there is time to get somewhere new and practise it."),
                ("Do you pick me up?", "Yes: home, work, college or university."), ("Which test centre do you teach around?", "The one nearest you. See the table above."), ("How will I know how I am doing?", "Every learner gets the free DriveSQ Student Portal with lesson notes and progress."),
                ("Manual or automatic?", "Both, at the same price.")]))
    body += sec("The scale of it", f"{tot:,} driving tests were taken in Greater Manchester in {Y}", "", l_history(KEYS, "").split('<div style="overflow-x:auto"', 1)[1].join(['<div style="overflow-x:auto"', ""]).rsplit("</div></section>", 1)[0], alt=True)
    body += sec("More", "Go deeper", "", _chips([("driving-lessons-manchester.html", "Driving lessons Manchester"), ("driving-instructors-manchester.html", "Driving instructors"), ("automatic-driving-lessons-manchester.html", "Automatic lessons"),
                ("intensive.html", "Intensive courses"), ("driving-test-pass-rates-manchester.html", "Pass rates at all 9 centres"), ("prices.html", "Prices"), ("areas.html", "Areas we cover"), (DSQ + "driving-lessons-manchester.html", "DriveSQ: driving lessons Manchester")]))
    body += sec("Questions", "Driving school Manchester: FAQs", "", _faq(faqs), alt=True) + cta("", "Start with a local instructor.")
    u = SITE + "/driving-school-manchester.html"
    return page("driving-school-manchester.html", "Driving School Manchester | £35/hr Manual & Auto | SQ", "Driving school in Manchester: £35 an hour manual or automatic across all ten boroughs. Full cost to a licence, test waits by centre, and booking in 60 seconds.", body, "",
                schema=[_faq_schema(faqs), {"@context": "https://schema.org", "@type": "Service", "name": "Driving school in Manchester", "serviceType": "Driving lessons", "url": u, "provider": {"@id": SITE + "/#org"}, "areaServed": {"@type": "AdministrativeArea", "name": "Greater Manchester"}}])


NEW_PAGES = {"driving-test-pass-rates-manchester.html": pass_rates_mcr, "driving-school-manchester.html": school_mcr}
