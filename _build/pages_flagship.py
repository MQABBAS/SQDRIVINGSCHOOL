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
