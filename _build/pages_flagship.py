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


TIGHT = '<style data-flagtight>.page-hero{padding:clamp(34px,5vw,70px) 0 clamp(14px,2.5vw,30px)}.page-hero h1{margin-bottom:.35em}section[data-flagship]{padding-top:18px}section[data-flagship] .section__head{margin-bottom:18px}</style>'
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
    return (TIGHT + '<section data-flagship class="section--tight" id="book"><div class="container" style="max-width:900px"><div class="section__head center"><div class="eyebrow">Book with SQ · part of DriveSQ</div>'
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
    if d == "postcodes":
        import pages_seo, pages_postcodes
        for c, b, a in pages_postcodes.postcode_list(pages_seo.load_postcodes):
            if c.lower() == f and b.lower() in BORO: return l_history(BORO[b.lower()][1], c) + l_waits(BORO[b.lower()][1], c)
    for pre, suf in (("knowledge", "test-centre-"), ("test-routes", "-driving-test-routes")):
        k = f[len(suf):] if pre == "knowledge" and f.startswith(suf) else f[:-len(suf)] if pre == "test-routes" and f.endswith(suf) else None
        if d == pre and k in SHORT:
            n = SHORT[k] + " test centre"; return l_history([k], n) + l_first([k], n) + l_months([k], n) + l_age([k], n) + l_waits([k], n) + l_cancel([k], n)
    if d in GROUPS or path in ROOTS:
        fns = GROUPS.get(d) or ROOTS[path]
        return "".join(fn(KEYS, "") for fn in fns)
    return ""


GROUPS = {"nhs": (l_waits, l_first), "students": (l_age, l_waits), "work": (l_waits, l_cost)}
ROOTS = {"student-driving-lessons-manchester.html": (l_age, l_waits), "evening-weekend-driving-lessons-manchester.html": (l_waits, l_months), "driving-lessons-for-older-learners-manchester.html": (l_age, l_first),
         "driving-lessons-for-overseas-drivers-manchester.html": (l_first, l_waits), "nhs-driving-lessons.html": (l_waits, l_cost), "pass-driving-test-fast-manchester.html": (l_waits, l_first),
         "comfort.html": (l_first, l_age), "prices.html": (l_cost,), "lessons.html": (l_history, l_waits), "test-centres.html": (l_history, l_waits, l_cancel)}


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
    blk = TIGHT + html[a:b].replace("<section ", "<section data-flagship ", 1).replace('class="section section--alt"', 'class="section--tight"', 1)
    html = html[:a] + html[b:]
    r = "../" if "/" in path else ""
    more = (f'<section class="section--tight"><div class="container" style="max-width:1000px"><p class="note mb-0"><b>More Greater Manchester data:</b> <a class="red" href="{r}driving-test-pass-rates-manchester.html">pass rates at all 9 test centres</a> · '
            f'<a class="red" href="{r}intensive.html">test waiting times and intensive courses</a> · <a class="red" href="{r}driving-school-manchester.html">the full cost of a licence in Manchester</a> · <a class="red" href="{r}driving-test-cancellations-manchester.html">finding an earlier test</a> · <a class="red" href="{r}how-much-are-driving-lessons-manchester.html">how much lessons cost</a> · <a class="red" href="{r}best-driving-instructor-manchester.html">choosing an instructor</a></p></div></section>')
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


def _std(path, eye, h1, lead, crumb, book_lead, secs, faqs, title, desc, more, cta_t, extra_schema=()):
    body = page_hero(eye, h1, lead, [crumb], "") + booking_top(book_lead) + "".join(secs)
    body += sec("More", "Go deeper", "", _chips(more)) + sec("Questions", f"{crumb}: FAQs", "", _faq(faqs), alt=True) + cta("", cta_t)
    return page(path, title, desc, body, "", schema=[_faq_schema(faqs)] + list(extra_schema))


def cancellations_mcr():
    mos = [w["mo"] for w in C(KEYS[0])["waits"] if w.get("med") is not None][-12:]
    rows = []
    for k in KEYS:
        m = {w["mo"]: w for w in C(k)["waits"]}; v = [m[x]["med"] for x in mos if x in m and m[x].get("med") is not None]
        rows.append((f"<b>{SHORT[k]}</b>", f"{v[-1]:g} weeks", f"{min(v):g} weeks", f"{max(v):g} weeks", f"{v[-1] - v[0]:+.1f} weeks"))
    rows.sort(key=lambda r: float(r[1].split()[0]))
    quick = rows[0][0].replace("<b>", "").replace("</b>", ""); slow = rows[-1][0].replace("<b>", "").replace("</b>", "")
    lab = lambda x: x.replace("-", " ")
    faqs = [("How do I find a driving test cancellation in Manchester?", "Sign in to the GOV.UK 'change your driving test' service and look for earlier dates at your centre. It is free and you can check as often as you like. New slots are released at 6am on Mondays, 24 weeks ahead, and cancelled slots reappear at any time."),
            ("Can I move my test to a different Manchester centre to get an earlier date?", "Only to one of the three centres nearest to where it is booked, under the rule that started on 9 June 2026. A test can be changed twice in total."),
            ("Are driving test cancellation apps allowed?", "Since 12 May 2026 only the learner can book, change or cancel a car test. DVSA's terms do not allow bots or reselling of tests. The safe way is the free GOV.UK service."),
            ("Which Manchester test centre has the shortest wait?", f"In {lab(mos[-1])} the shortest median wait was at {quick} and the longest at {slow}. The table on this page shows all nine."),
            ("How much notice do I need to change my test?", "10 full working days, not counting Sundays and bank holidays, or you lose the fee."),
            ("What if DVSA cancels my test?", "You get a new date at no charge. If you had less than 3 clear working days' notice you can claim out-of-pocket expenses from DVSA."),
            ("Can SQ Driving School book a cancellation for me?", "No. Nobody but you can book your test now. We plan your lessons around whatever date you get, and add hours quickly if you find an earlier one.")]
    secs = [sec("The free way", "How to get an earlier driving test, step by step", "No apps, no fees, nothing that risks your booking.",
                cards([("1. Book any date first", "You need a booking before you can look for an earlier one. Book on GOV.UK."), ("2. Check GOV.UK early and often", "Use 'change your driving test'. New slots appear at 6am on Mondays. Cancelled ones come back at any time."),
                       ("3. Look at your 3 nearest centres", "You can move to one of the three centres nearest your booking. Waits differ a lot between them."), ("4. Keep your 2 changes for a real gain", "A test can be changed twice. Do not spend a change to gain a few days."),
                       ("5. Be test-ready before you move", "An earlier date only helps if you can pass on it. Ask your instructor first."), ("6. Tell us the same day", "We fit extra hours in before the new date.")])),
            sec("DVSA data", "Driving test waits at Manchester centres over the last 12 months", f"Median weeks from booking to test, {lab(mos[0])} to {lab(mos[-1])}. Shortest now first.",
                table(["Test centre", f"Now ({lab(mos[-1])})", "Shortest in 12 months", "Longest in 12 months", "Change over 12 months"], rows, SRC), alt=True, sid="waits"),
            l_waits(KEYS, "").replace('id="local-waits"', 'id="six-months"'), l_cancel(KEYS, ""), l_months(KEYS[:2], "").replace("Pass rate month by month", "An earlier date is not always a better date"),
            sec("DVSA rules", "The booking rules in 2026", "", cards([("Only you can book", "Since 12 May 2026 only the learner can book, change or cancel a car test."), ("2 changes", "A booking can be changed twice. After that you cancel and rebook."),
                ("3 nearest centres", "Since 9 June 2026 a test can only be moved to one of the three centres nearest to it."), ("10 working days", "Notice needed to change or cancel without losing the fee."), ("24 weeks ahead", "How far ahead tests are released, at 6am on Mondays."),
                ("£62 or £75", "Weekday fee, and evenings, weekends and bank holidays.")]) +
                '<p class="note mt-1">Sources: <a class="red" href="https://www.gov.uk/change-driving-test" rel="noopener" target="_blank">GOV.UK — change your driving test</a>; <a class="red" href="https://www.gov.uk/guidance/changes-to-driving-test-booking-rules-in-2026" rel="noopener" target="_blank">changes to booking rules in 2026</a>. '
                f"Checked {CHECKED}.</p>")]
    u = SITE + "/driving-test-cancellations-manchester.html"
    return _std("driving-test-cancellations-manchester.html", "Earlier test dates", "Driving test cancellations Manchester.", "How to find an earlier test the free, allowed way, with the real waiting time at all nine Greater Manchester centres.",
                "Driving test cancellations Manchester", "Found an earlier date? Tell us and we fit your lessons in before it.", secs, faqs, "Driving Test Cancellations Manchester | Earlier Tests | SQ",
                "Find an earlier driving test in Manchester the free GOV.UK way. 12 months of waiting times at all 9 centres, the 2026 booking rules and what to avoid.",
                [("intensive.html", "Intensive courses around a test date"), ("driving-test-pass-rates-manchester.html", "Pass rates at all 9 centres"), ("test-centres.html", "Test centre guide"), ("guides/driving-test-cancelled-what-now.html", "DVSA cancelled my test"),
                 (DSQ + "driving-lessons-manchester.html", "DriveSQ: nearest test centre by postcode")], "Got an earlier date?", [_dataset(u, "Driving test waiting times at Greater Manchester test centres, last 12 months", "Median driving test wait by month for nine Greater Manchester test centres. Source: DVSA.")])


def cost_mcr():
    rows = [("<b>2-hour lesson</b>", "£70", "£35"), ("<b>10 hours</b>", "£350", "£35"), ("<b>10 hours: NHS staff, students, M16, M18, M19</b>", "£320", "£32")]
    costs = [(f"<b>{h} hours</b>", f"£{h * 35:,}", f"£{h * 32:,}", f"£{h * 35 + 34 + 23 + FEE:,}") for h in (10, 20, 30, 40, 45)]
    faqs = [("How much are driving lessons in Manchester?", "At SQ Driving School, £35 an hour for manual or automatic, taken as 2-hour lessons at £70. Ten hours is £350, or £320 for NHS staff, students and M16, M18 and M19 postcodes."),
            ("Are automatic lessons more expensive?", "Not with us. Manual and automatic are the same price."),
            ("What is the cheapest way to learn to drive?", "Pass first time. Every failed test adds a DVSA fee, the car for the day and more lessons while you wait. Block bookings, private practice between lessons and learning on the roads around your test centre all cut the total."),
            ("How many lessons will I need?", "DVSA's Ready to Pass? campaign gives an average of 45 hours of lessons plus 22 hours of private practice."),
            ("What else do I have to pay for?", "A provisional licence (£34 online), the theory test (£23) and the practical test (£62 on a weekday, £75 at evenings and weekends)."),
            ("Is a very cheap first lesson offer worth it?", "Check the price of every lesson after it, the lesson length and whether you must block book to get it. Compare the cost of 10 hours, not the first hour."),
            ("Do you take payment up front for a block?", "Ask us in the form and we will explain how payment works before you commit.")]
    secs = [sec("Our prices", "What driving lessons cost at SQ Driving School", "The same price for manual and automatic, across Greater Manchester.", table(["What you book", "Price", "Per hour"], rows, f"Prices checked {CHECKED}. See the <a class=\"red\" href=\"prices.html\">price builder</a>."), sid="prices"),
            sec("The full cost", "The cost of a licence at different numbers of hours", "Lessons plus the provisional licence (£34), theory test (£23) and one weekday practical test (£62).",
                table(["Lessons", "At £35/hr", "At the £32/hr discount rate", "Total with fees, standard rate"], costs,
                      'Fees from <a class="red" href="https://www.gov.uk/driving-test/cost" rel="noopener" target="_blank">GOV.UK</a>. DVSA gives 45 hours as the average.'), alt=True, sid="total"),
            l_cost(KEYS, ""), l_first(KEYS, "").replace('id="local-first"', 'id="first-time"'),
            sec("Spend less", "Six honest ways to cut the cost", "", cards([("Block book", "Ten hours at £350 instead of paying lesson by lesson."), ("Check your discount", "NHS staff, students and M16, M18 and M19 postcodes get 10 hours for £320."),
                ("Take 2-hour lessons", "Less time lost travelling and warming up, more learned per pound."), ("Practise between lessons", "With a family member who meets the supervising rules, and learner insurance."),
                ("Pass theory early", "You cannot book the practical until you have, and waits are long."), ("Do not test too soon", "A failed test costs far more than two extra lessons.")]))]
    return _std("how-much-are-driving-lessons-manchester.html", "Prices and the real total", "How much are driving lessons in Manchester?", "£35 an hour with SQ. Here is what that adds up to for a whole licence, and what a failed test really costs at each Manchester centre.",
                "How much are driving lessons in Manchester", "Get an exact price for your postcode and any discount you qualify for.", secs, faqs, "How Much Are Driving Lessons in Manchester? £35/hr | SQ",
                "Driving lessons in Manchester cost £35 an hour with SQ. See the full cost of a licence, what a failed test costs at each centre, and six ways to pay less.",
                [("prices.html", "Price builder"), ("discounts.html", "Discounts"), ("services/affordable-driving-lessons-manchester.html", "Affordable lessons"), ("driving-school-manchester.html", "Driving school Manchester"), ("guides/cost-of-learning-to-drive-manchester.html", "Cost of learning to drive"),
                 (DSQ + "driving-lessons-manchester.html", "DriveSQ: Manchester prices compared")], "Get your exact price.")


def best_instructor_mcr():
    faqs = [("Who is the best driving instructor in Manchester?", "There is no single best one. The best instructor for you teaches near your home, around the test centre you will use, at times you can do, in the gearbox you want, and explains things in a way that works for you."),
            ("How do I check a driving school's reviews?", "Read them on Google or another independent site, not only on the school's own website. Look at recent ones and at how the school replies to complaints."),
            ("Can I change instructor if it is not working?", "Yes. Tell us and we will match you with another instructor at no charge."),
            ("Can I ask for a female instructor?", "Yes. Ask in the form and we tell you whether one is available for your postcode before you pay."),
            ("Does a higher pass rate mean a better instructor?", "Not on its own. A pass rate depends on who the learners are and when they are put in for the test. Ask how the instructor decides you are ready."),
            ("How quickly can I start?", "It depends on your postcode and the times you can do. Use the form and a real person replies, usually within the hour.")]
    secs = [sec("An honest answer", "How to choose the best driving instructor for you", "Nine things worth checking before you pay anyone.",
                cards([("Local to you", "Pickup from your address, and lessons on the roads around your test centre."), ("Clear prices", "The hourly price and the block price in writing, with no extra for automatic."), ("Lesson length", "Two hours lets you travel somewhere new and practise it properly."),
                       ("Progress you can see", "Notes after each lesson. Ours go in the free DriveSQ Student Portal."), ("Honest about test readiness", "Someone who tells you when you are not ready saves you a failed test."), ("A real person to talk to", "A reply within the hour, not a call centre."),
                       ("Your gearbox", "Manual or automatic, decided by what suits you."), ("Your times", "Evenings and weekends if you work or study."), ("A way out", "The right to change instructor if it is not working.")])),
            s_first(), l_cost(KEYS, ""), s_near(), s_demand("Where Manchester learners are booking instructors"), l_age(KEYS, "")]
    return _std("best-driving-instructor-manchester.html", "Choosing well", "Best driving instructor Manchester.", "No school can honestly call itself the best. Here is how to choose the right instructor for you, with the Manchester test data that shows what good preparation is worth.",
                "Best driving instructor Manchester", "Tell us your postcode, gearbox and times. We match you with a local instructor.", secs, faqs, "Best Driving Instructor Manchester | How to Choose | SQ",
                "How to choose the best driving instructor in Manchester: nine checks, first-time pass rates at all 9 test centres and what a failed test costs. Book in 60 seconds.",
                [("driving-instructors-manchester.html", "Driving instructors Manchester"), ("female-driving-instructor-manchester.html", "Female instructors"), ("knowledge/choosing-a-driving-instructor.html", "Choosing an instructor guide"), ("driving-school-manchester.html", "Driving school Manchester"),
                 ("driving-test-pass-rates-manchester.html", "Pass rates"), (DSQ + "driving-instructors-manchester.html", "DriveSQ: instructors in Manchester")], "Find your instructor.")


NEW_PAGES = {"driving-test-pass-rates-manchester.html": pass_rates_mcr, "driving-school-manchester.html": school_mcr, "driving-test-cancellations-manchester.html": cancellations_mcr,
             "how-much-are-driving-lessons-manchester.html": cost_mcr, "best-driving-instructor-manchester.html": best_instructor_mcr}


# ───────────── brand pages: what the DriveSQ app and our way of teaching give a learner (no admin features, no instructor badge talk) ─────────────
SYLLABUS = [("Routines and procedures", ["Cockpit drill", "POM routine", "MSPSL routine", "Meeting and passing traffic", "Controls and instruments"]),
            ("Car control", ["Clutch control and biting point", "Moving off and stopping", "Gears and steering", "Hill starts"]),
            ("Junctions and positioning", ["Road positioning", "Turning left and right", "Emerging from junctions", "Crossroads", "Roundabouts", "Dual carriageway", "Lane discipline", "Traffic lights"]),
            ("Observation and judgement", ["Mirrors, signal, manoeuvre", "Anticipation and planning", "Speed and making progress", "Safe following distance"]),
            ("Manoeuvres", ["Parallel parking", "Forward bay parking", "Reverse bay parking", "Pull up on the right", "Emergency stop", "Turn in the road"]),
            ("Other road users", ["Pedestrian crossings", "Cyclists and motorcyclists", "Large vehicles", "Trams and buses (Metrolink, Bee Network)"]),
            ("Conditions", ["Rain, fog and ice", "Rural lanes and narrow roads", "Eco-safe driving"]),
            ("Independent driving", ["Following road signs", "Following sat-nav", "Motorway awareness", "Night driving", "Test routes for your centre"]),
            ("Theory and awareness", ["Highway Code", "Hazard perception", "Show Me Tell Me checks"])]
NTOP = sum(len(t) for _, t in SYLLABUS)
DSQ_APP = "https://www.drivesq.co.uk/drivesq-student-portal.html"
BUILT = (f'<p data-reveal="up">The app is the <a class="red" href="{DSQ_APP}" rel="noopener" target="_blank">DriveSQ Student Portal</a>. DriveSQ, the school that owns and runs SQ Driving School, designed and built it in Manchester for its own learners '
         'and instructors. It is free with every lesson, on iPhone from the App Store and in any browser on Android or a laptop.</p>')


def app_school_mcr():
    steps = [("Before your first lesson", "You get your login as soon as an instructor is confirmed. Your lesson is in the app with the date and time, and you can add it to your phone's own calendar."),
             ("During every lesson", "Your instructor teaches from one shared syllabus and rates each topic you cover: not started, introduced, developing or independent."),
             ("Straight after", "Your instructor ticks what was covered, writes a short note and sets the focus for next time. You add how you felt it went. If the two views are far apart, that is the first thing you talk about next lesson."),
             ("Between lessons", "700+ theory questions written by DriveSQ, 14 timed mock tests, video lessons on the manoeuvres, and streaks that keep you practising."),
             ("If plans change", "Ask to move a lesson in the app with a date, time and reason. Tell us which days suit you and you can be offered a slot that comes free at short notice."),
             ("Your money", "Hours paid for, hours done and hours left on your block, always visible."),
             ("Before you book a test", "A readiness score from 0 to 100%, worked out from your instructor's ratings, with your three weakest topics named. It stops you paying DVSA for a test you are not ready for."),
             ("Test day", "Your theory and practical dates with countdowns, the test centre, a test-day plan and a short breathing exercise for nerves.")]
    comp = [("Lessons arranged", "By text message", "In the app, with your week and every booking"), ("Progress", "In the instructor's head", "Rated topic by topic, visible to you after every lesson"), ("After the lesson", "A quick chat at the kerb", "Written notes and the focus for next time"),
            ("Theory", "A separate paid app", "700+ questions and 14 mock tests, free"), ("Test readiness", "A guess", "A score out of 100% from your instructor's ratings"), ("Block hours", "A running tally you have to ask for", "Hours done and left, on screen"),
            ("Not getting on with your instructor", "An awkward conversation", "Ask privately in the app to change")]
    faqs = [("Which driving school in Manchester has its own app?", "SQ Driving School and DriveSQ. Every learner gets the DriveSQ Student Portal free: lessons, progress on every topic, theory practice, videos and messages, linked to your real instructor."),
            ("Is the app really free?", "Yes. It comes with your lessons. There is no subscription and no in-app purchase."),
            ("Who made the app?", "DriveSQ built it for its own learners and instructors. It is not a rebadged booking app from another company."),
            ("Does it work on Android?", "Yes, in any browser on Android or a laptop. On iPhone it is on the App Store as DriveSQ Portal."),
            ("Can my parents see my progress?", "You can show them your progress screen and lesson notes on your own phone. We do not share your account with anyone else."),
            ("Does the app replace the official theory test?", "No. It is practice. The official test is booked on GOV.UK.")]
    secs = [sec("Lesson by lesson", "What the app does at each stage of learning to drive", "Not a feature list: this is what actually happens.", cards(steps, 4) + BUILT),
            sec("The difference", "Learning with the app, and without it", "", table(["", "Most driving schools", "SQ Driving School with the DriveSQ app"], [(f"<b>{a}</b>", b, c) for a, b, c in comp]), alt=True, sid="compare"),
            sec("Why it matters", "Why tracked progress saves you money", "", cards([("You stop repeating lessons", "The next lesson starts from the written focus, not from memory."), ("You test at the right time", "The readiness score stops early tests, and every failed test costs a fee and weeks of waiting."),
                ("You practise the right thing", "Theory questions and videos match the topics you are on.")])), l_cost(KEYS, "")]
    return _std("driving-school-with-app-manchester.html", "Built by DriveSQ", "The Manchester driving school with its own app.", "Every SQ learner gets the DriveSQ Student Portal free. Here is what it does for you, lesson by lesson, from your first booking to test day.",
                "Driving school with an app in Manchester", "Book your first lesson and your app login arrives once your instructor is confirmed.", secs, faqs, "Driving School With an App Manchester | Free | SQ",
                f"The Manchester driving school with its own free app: progress on {NTOP} topics, notes after every lesson, 700+ theory questions and a test readiness score.",
                [("student-portal.html", "All portal features"), ("how-we-teach.html", f"The {NTOP} topics we teach"), ("driving-test-readiness-checker.html", "Free test readiness checker"), ("theory-quiz.html", "Free theory quiz"), ("hazard-game.html", "Spot the hazard"), ("tools.html", "Free learner tools"), (DSQ_APP, "DriveSQ: the Student Portal")], "Start with the app in your pocket.")


def how_we_teach():
    n = sum(len(t) for _, t in SYLLABUS)
    rows = [(f"<b>{g}</b>", ", ".join(t), str(len(t))) for g, t in SYLLABUS]
    faqs = [("What will I learn in my driving lessons?", f"{n} topics in {len(SYLLABUS)} groups, from the cockpit drill to motorway awareness. The full list is on this page."),
            ("How do I know how I am doing?", "Your instructor rates each topic after you cover it: not started, introduced, developing or independent. You see the ratings in the DriveSQ app."),
            ("Do you teach to the test or teach me to drive?", "Both, in that order of importance. The syllabus covers everything DVSA examines, and the levels end at independent: driving it without prompts."),
            ("What happens after each lesson?", "Your instructor writes what you covered and the focus for next time. You add your own view of how it went."),
            ("How do you decide I am ready for my test?", "Your readiness score. Each topic rating is worth 0 to 3 points and the app shows the total as a percentage: 90% or more is test ready. Try it on our free readiness checker."),
            ("Do you cover trams and bus lanes?", "Yes. Metrolink tram routes and bus lanes are part of the syllabus because Manchester test routes include them.")]
    secs = [sec("The syllabus", f"The {n} topics every SQ learner is taught", "The same list in every instructor's app, so nothing is missed and nothing depends on memory.", table(["Group", "Topics", "Count"], rows) + BUILT, sid="syllabus"),
            sec("The levels", "Four levels for every topic", "", cards([("Not started", "Not yet covered in a lesson."), ("Introduced", "Explained and tried with full guidance."), ("Developing", "You can do it with some prompts."), ("Independent", "You do it correctly without any prompt. This is test standard.")], 4), alt=True),
            sec("Every lesson", "How a 2-hour SQ lesson runs", "", cards([("1. Recap", "Start from the written focus set at the end of your last lesson."), ("2. Brief", "The topic is explained before you drive it, with a diagram where it helps."), ("3. Drive", "Guided practice, then with fewer prompts, on roads that suit your level."),
                ("4. Review", "What went well and what to fix, agreed together."), ("5. Record", "Topics rated and a note written in the app before you leave the car."), ("6. Your view", "You add how you felt it went. A big gap between your view and ours is talked through next time.")])),
            sec("Test readiness", "A readiness score, not a guess", "A test taken too early costs a DVSA fee and weeks of waiting.", cards([("90% or more: test ready", "Nearly every topic at independent."), ("70 to 89%: nearly ready", "A few topics still need prompts."),
                ("40 to 69%: developing well", "The basics are in place."), ("Under 40%: building the basics", "Early lessons.")], 4) + '<p class="mt-2" data-reveal="up">Each topic is worth 0 to 3 points. The score is your points as a share of the maximum, and the app names your three weakest topics. <a class="red" href="driving-test-readiness-checker.html">Try the same score yourself, free</a>.</p>', alt=True),
            l_first(KEYS, "")]
    return _std("how-we-teach.html", "Our method", "How we teach you to drive.", f"One syllabus of {n} topics, four levels, a written note after every lesson and a readiness score before your test. All of it visible to you in the DriveSQ app.",
                "How we teach", "Book a first lesson and see the method for yourself.", secs, faqs, f"How We Teach: {NTOP} Topics, 4 Levels | SQ Driving School",
                f"How SQ Driving School teaches: a {n}-topic syllabus, four levels, written notes after every lesson and a readiness score before your test. Manchester.",
                [("driving-school-with-app-manchester.html", "What the app does, lesson by lesson"), ("first-lesson.html", "Your first lesson"), ("test-faults.html", "Why people fail"), ("guides/manoeuvres.html", "Manoeuvres guide"), ("student-portal.html", "Student Portal"),
                 ("https://www.drivesq.co.uk/academy.html", "DriveSQ Academy: free lessons on every topic")], "Learn with a plan.")


def instructor_tools():
    feats = [("Your diary", "Day, week and month views, with lessons that export to your own phone calendar."), ("Your students", "Details, lesson history and progress for every learner in one place."), ("New learners sent to you", "Requests, transfers and referrals arrive in the app. Accept with one tap."),
             ("A map of your patch", "See where your learners are and plan your day around it."), ("Fill a cancelled slot", "Pick the free time and see which of your learners said those hours suit them, with a message ready to send."),
             ("After-lesson notes", "Tick the topics, rate the lesson, set next time's focus. The learner sees it and adds their own view."), ("Test manager", "Each learner's theory and practical dates, centre and result in one list."),
             ("Earnings and block hours", "Hours paid for, done and left for every learner."), ("Your business books", "Income, expenses and mileage for the tax year, with a file for your accountant. A record-keeping aid, not tax advice."),
             ("A study section for trainees", "The qualifying tests, how they are marked, deadlines and practice scoring.")]
    faqs = [("Is the instructor portal free for SQ and DriveSQ instructors?", "Yes. It comes with working with us."), ("Do you have work in Bolton?", "Yes. We cover BL1 to BL7 and are building up our Bolton team. Message us."),
            ("Do I keep my own diary?", "Yes. You set your hours and the app fits learners around them."), ("Do learners get my personal number?", "No. Messages go through the app."),
            ("Can I see the portal before I join?", "Yes. Message us on WhatsApp and we will show you.")]
    body = page_hero("For driving instructors", "The instructor portal.", "The tools SQ and DriveSQ instructors use to run their diary, their learners and their books. Built by DriveSQ, free for our instructors.", ["Instructor portal"], "")
    body += sec("What you get", "Ten tools in one app", "", cards(feats) + '<p class="mt-2" data-reveal="up">Built by <a class="red" href="https://www.drivesq.co.uk/how-drivesq-supports-driving-instructors.html" rel="noopener" target="_blank">DriveSQ</a> for its own instructors, and used across Greater Manchester, Bolton included.</p>')
    body += sec("Why it matters to learners", "Better tools make better lessons", "", cards([("Nothing forgotten", "Every lesson starts from a written focus."), ("Honest test timing", "Readiness is recorded, not guessed."), ("Fewer wasted slots", "A cancelled hour goes to a learner who wanted it.")]), alt=True)
    body += sec("More", "Go deeper", "", _chips([("how-we-teach.html", "How we teach"), ("driving-school-with-app-manchester.html", "The learner's side of the app"), ("research/become-a-driving-instructor-manchester.html", "Becoming an instructor in Manchester"), ("driving-instructors-manchester.html", "Our instructors")]))
    body += sec("Questions", "Instructor portal: FAQs", "", _faq(faqs), alt=True) + cta("", "Instructor? Talk to us.")
    return page("instructor-portal.html", "Driving Instructor Portal | Diary, Learners, Books | SQ", "The instructor portal used by SQ and DriveSQ driving instructors in Manchester and Bolton: diary, learners, slot filling, test manager and business books.", body, "", schema=[_faq_schema(faqs)])


def readiness_checker():
    faqs = [("How do I know if I am ready for my driving test?", "You are ready when you can drive every topic on the syllabus correctly without prompts. On this checker that is a score of 90% or more."),
            ("How is the score worked out?", f"Each of the {NTOP} topics scores 0 (not started), 1 (introduced), 2 (developing) or 3 (independent). The score is your points divided by the maximum, as a percentage. It is the same sum the DriveSQ app uses."),
            ("Who should fill it in?", "Best with your instructor, or honestly on your own. Rating yourself higher than you drive only moves the disappointment to test day."),
            ("Is my answer saved or sent anywhere?", "No. It stays on this page in your browser and is gone when you close it."),
            ("What if I score under 90%?", "Work on the three weakest topics the checker names, then try again. Changing a test is free with 10 full working days' notice, up to twice."),
            ("Does a high score mean I will pass?", "No. It means you are at test standard. Nerves and the day itself still count.")]
    tool = ('<div id="rdy" data-reveal="up"><div style="position:sticky;top:70px;z-index:5;background:#fff;color:#111;border:1px solid rgba(128,128,128,.3);border-radius:14px;padding:14px 18px;margin-bottom:18px">'
            '<b id="rdy-pct" style="font-size:1.6rem">0%</b> <span id="rdy-lab">Building the basics</span><div style="height:8px;border-radius:6px;background:rgba(128,128,128,.25);margin-top:8px"><div id="rdy-bar" style="height:8px;border-radius:6px;width:0;background:#c8102e"></div></div>'
            '<div id="rdy-weak" style="margin-top:8px;font-size:.9rem">Rate each topic below.</div></div>'
            + "".join(f'<h3 style="margin:18px 0 8px">{g}</h3>' + "".join(f'<label style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid rgba(128,128,128,.2)"><span>{t}</span>'
              f'<select data-rdy="{t}" aria-label="{t}" style="padding:8px;border-radius:8px;width:140px;flex:none"><option value="0">Not started</option><option value="1">Introduced</option><option value="2">Developing</option><option value="3">Independent</option></select></label>' for t in ts) for g, ts in SYLLABUS)
            + '</div><script>(function(){var s=[].slice.call(document.querySelectorAll("[data-rdy]"));function u(){var sum=0,l=[];s.forEach(function(e){var v=+e.value;sum+=v;if(v<3)l.push([v,e.getAttribute("data-rdy")]);});'
              'var p=Math.round(sum/(s.length*3)*100);document.getElementById("rdy-pct").textContent=p+"%";document.getElementById("rdy-bar").style.width=p+"%";'
              'document.getElementById("rdy-lab").textContent=p>=90?"Test ready":p>=70?"Nearly ready":p>=40?"Developing well":"Building the basics";l.sort(function(a,b){return a[0]-b[0]});'
              'document.getElementById("rdy-weak").textContent=l.length?"Work on next: "+l.slice(0,3).map(function(x){return x[1]}).join(", "):"Every topic at independent.";}s.forEach(function(e){e.addEventListener("change",u)});})();</script>')
    secs = [sec("Free tool", f"Rate yourself on the {NTOP} topics", "The same score SQ and DriveSQ instructors see in the DriveSQ app. Nothing is saved or sent.", tool + BUILT, sid="checker"),
            sec("What the score means", "Four bands", "", cards([("90% or more", "Test ready."), ("70 to 89%", "Nearly ready."), ("40 to 69%", "Developing well."), ("Under 40%", "Building the basics.")], 4), alt=True), l_first(KEYS, ""), l_waits(KEYS, "")]
    return _std("driving-test-readiness-checker.html", "Free tool", "Am I ready for my driving test?", f"Rate yourself on the {NTOP} topics our instructors teach and get the same readiness score our learners see in the DriveSQ app.",
                "Driving test readiness checker", "Want an instructor's honest rating instead? Book a lesson.", secs, faqs, "Am I Ready for My Driving Test? Free Checker | SQ",
                f"Free driving test readiness checker: rate yourself on {NTOP} topics and get a score out of 100%, with the three topics to work on next. No sign-up.",
                [("how-we-teach.html", "How we teach each topic"), ("driving-school-with-app-manchester.html", "The app behind the score"), ("driving-test-pass-rates-manchester.html", "Pass rates by test centre"), ("driving-test-cancellations-manchester.html", "Earlier test dates"), ("test-faults.html", "Why people fail")], "Get rated by an instructor.")


NEW_PAGES.update({"driving-test-readiness-checker.html": readiness_checker, "driving-school-with-app-manchester.html": app_school_mcr, "how-we-teach.html": how_we_teach, "instructor-portal.html": instructor_tools})
