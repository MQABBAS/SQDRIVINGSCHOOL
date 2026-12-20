"""Birmingham: a hub and a 10-hour lesson plan for each of the 42 areas.
The numbers come from DriveSQ (data/drivesq_birmingham.json: DVSA test centre results and OS Open Roads counts within a mile),
so both sites quote the same figures. DriveSQ holds the full data tables; these pages turn them into a plan, lesson by lesson."""
import json, os
from layout import *
from pages_seo import faq_schema, crumbs_schema
import pages_seo as _SEO
def prices_block(): return _SEO.prices_block().replace("For NHS staff, students, and learners in M16, M18 &amp; M19.", "For NHS staff and students, after an ID check.")

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "drivesq_birmingham.json"), encoding="utf-8"))
A = D["areas"]
APP = "https://apps.apple.com/gb/app/id6840467373"
HUB = "driving-lessons-birmingham.html"
mi = lambda x: f"{x:g} mile" + ("" if x == 1 else "s")
jn = lambda x: x.replace(" J", " junction ")


def plan(a):
    n = a["name"]; c = a["centres"][0]
    quiet = (f"{a['ends']} dead-end roads within a mile of {n} give us quiet places to start: controls, moving off, stopping and steering." if a["ends"] >= 150
             else f"{n} has fewer quiet dead-end roads than most of Birmingham ({a['ends']} within a mile), so the first lesson may start on a calmer estate nearby.")
    junc = f"{a['junctions']:,} junctions within a mile means plenty of left and right turns, emerging and meeting traffic" + (f", then {a['b']:g} miles of B road for busier junctions." if a["b"] >= 0.5 else ".")
    if a["rb"] == 0:
        rb = (f"There is no full-size roundabout within a mile of {n}. We start on the {a['mini']} small ones nearby, then drive out for larger roundabouts." if a["mini"] else f"There is no roundabout within a mile of {n}, so this lesson is a planned drive out.")
    else:
        rb = (f"We start on small roundabouts ({a['mini']} within a mile), then the full-size ones" if a["mini"] else "We go straight to the full-size roundabouts") + (f": {'; '.join(a['rb_on'][:2])}." if a["rb_on"] else ".") + (f" {n} has {a['rb']} within a mile, so lane choice gets plenty of practice." if a["rb"] >= 5 else "")
    if a["dual"] < 0.3:
        fast = f"There is almost no dual carriageway around {n}, so we drive out to one for lane changes and higher speeds."
    else:
        fast = f"{a['dual']:g} miles of dual carriageway within a mile" + (f", on roads such as the {' and '.join(a['aroads'][:2])}" if a["aroads"] else "") + ": joining, lane changes and keeping up with traffic."
    if a["tunnel"]: fast += " There is a road tunnel nearby too, which we cover once you are comfortable at speed."
    test = f"Test-style drives towards {c[0]} test centre ({mi(c[1])} away): independent driving with a sat nav, one manoeuvre and the show me, tell me questions. A mock test comes next."
    return [("Hours 1–2", "Quiet roads", quiet), ("Hours 3–4", "Junctions", junc), ("Hours 5–6", "Roundabouts", rb), ("Hours 7–8", "Faster roads", fast), ("Hours 9–10", "Test-style driving", test)]


def area_page(slug):
    a = A[slug]; n = a["name"]; root = "../"; c0, c1 = a["centres"][0], a["centres"][1]; codes = ", ".join(a["districts"])
    steps = "".join(f'<article class="card" data-reveal="up"><div class="eyebrow">{h}</div><h3>{t}</h3><p class="mb-0">{x}</p></article>' for h, t, x in plan(a))
    glance = (f'<tr><td>Postcodes</td><td>{codes}</td></tr><tr><td>Nearest test centre</td><td><a href="{c0[5]}">{c0[0]}</a> · {mi(c0[1])}</td></tr><tr><td>{c0[0]} pass rate</td><td>{c0[2]}% ({D["year"]})</td></tr>'
              f'<tr><td>Next nearest</td><td><a href="{c1[5]}">{c1[0]}</a> · {mi(c1[1])} · {c1[2]}%</td></tr><tr><td>Roundabouts within a mile</td><td>{a["rb"]} full-size · {a["mini"]} small</td></tr>'
              f'<tr><td>Dual carriageway within a mile</td><td>{a["dual"]:g} mi</td></tr>' + (f'<tr><td>Nearest motorway junction</td><td>{a["mj"][0][1]} · {mi(a["mj"][0][0])}</td></tr>' if a["mj"] else "")
              + (f'<tr><td>Stations</td><td>{", ".join(a["stations"])}</td></tr>' if a["stations"] else ""))
    near = "".join(f'<a class="chip" href="{s}.html">{A[s]["name"]}</a>' for s in a["near"] if s in A)
    faqs = [(f"How much are driving lessons in {n}?", "£70 for a 2-hour lesson (£35 an hour), £40 for a single hour, or £350 for 10 hours. NHS staff and students pay £320 for 10 hours. Manual and automatic are the same price."),
            (f"Do you cover {n} ({codes})?", "Send your postcode when you book. We confirm an instructor for your street before you pay, or tell you straight away if we can't."),
            (f"Which test centre do {n} learners use?", f"{c0[0]} is the nearest, about {mi(c0[1])} away, with a {c0[2]}% pass rate in {D['year']} (DVSA). {c1[0]} is next at {mi(c1[1])}."),
            (f"Will I really be test-ready after 10 hours in {n}?", "Most learners need more than 10 hours. This plan covers your first 10; after that your instructor sets the next steps in the Student Portal, based on how you drive."),
            ("Is there an app?", "Yes. The DriveSQ Student Portal is free with lessons: book and move lessons, see your progress and practise theory. It is on the App Store for iPhone and works in any browser on Android.")]
    faq_html = "".join(f'<details data-reveal="up"><summary>{q}</summary><div>{x}</div></details>' for q, x in faqs)
    body = page_hero(f"Birmingham · {codes}", f"Driving lessons in {n}.", f"Your first 10 hours in {n}, planned around the roads that are actually there. £35 an hour, manual or automatic, with the free DriveSQ Student Portal app.",
                     [f'<a href="{root}{HUB}">Birmingham</a>', n], root,
                     f'<div class="btn-row mt-2" data-reveal="up"><a class="btn btn--red" href="{root}book.html">{icon("calendar")} Book in 60 seconds</a><a class="btn btn--ghost" data-wa="Hi! I\'d like driving lessons in {n}, Birmingham." href="https://wa.me/{WA}">{icon("wa")} WhatsApp</a></div>')
    body += reassure()
    body += f"""<section class="section"><div class="container"><div class="section__head"><div class="eyebrow">Your first 10 hours</div><h2 data-split>A lesson plan built for {n}.</h2><p class="lead">We counted the roads within a mile of {n} and planned the lessons around them, so nothing on the test is left to chance.</p></div><div class="grid grid--3" data-stagger=".06">{steps}</div>
<p class="note mt-2">Road counts are from Ordnance Survey open data, measured from the middle of {n}. The full road table, street names and test waiting times are on DriveSQ, the school that runs SQ Driving School: <a href="{a['url']}">{n} driving lesson data on DriveSQ</a>.</p></div></section>
<section class="section section--alt"><div class="container split" style="align-items:start">
  <div data-reveal="left" class="card"><div class="card__icon">{icon('pin')}</div><h3>{n} at a glance</h3><table class="summary">{glance}</table><a class="btn btn--red btn--block mt-1" href="{root}book.html">Book in {n}</a></div>
  <div data-reveal="right" class="prose"><h2 class="mt-0">Your plan lives in the app</h2><p>Every lesson in {n} is logged in the free DriveSQ Student Portal. You see which of the five steps above you have covered, what comes next and when your next lesson is.</p>
  <ul class="ticks"><li><span>Book and move lessons yourself</span></li><li><span>See your progress after every lesson</span></li><li><span>Practise theory questions between lessons</span></li></ul>
  <div class="btn-row"><a class="btn btn--red btn--sm" href="{APP}" target="_blank" rel="noopener">Get it on the App Store ↗</a><a class="btn btn--ghost btn--sm" href="{root}student-portal.html">How the portal works</a></div>
  <p class="note">No Android app yet: Android learners use the same portal in their browser.</p></div>
</div></section>
<section class="section"><div class="container"><div class="section__head"><div class="eyebrow">Prices in {n}</div><h2 data-split>Clear prices.</h2></div>{prices_block()}</div></section>
<section class="section section--alt"><div class="container" style="max-width:900px"><div class="section__head"><div class="eyebrow">{n} FAQ</div><h2 data-split>Questions from {n} learners.</h2></div><div class="faq">{faq_html}</div></div></section>
<section class="section"><div class="container"><h3>Nearby areas</h3><div class="hero__badges">{near}<a class="chip chip--red" href="{root}{HUB}">All of Birmingham</a></div>
<div class="mt-3"><h3>More for {n} on DriveSQ</h3><div class="hero__badges"><a class="chip" href="{a['url']}">{n}: roads, postcodes and test data</a><a class="chip" href="{c0[5]}">{c0[0]} test centre results</a><a class="chip" href="{D['roads_page']}">Birmingham roads compared</a></div></div></div></section>
{cta(root, f"Start driving in {n}.")}"""
    schema = [{"@context": "https://schema.org", "@type": "Service", "serviceType": "Driving lessons", "name": f"Driving lessons in {n}",
               "provider": {"@type": "DrivingSchool", "name": "SQ Driving School", "url": SITE, "telephone": "+44 7352 932003"},
               "areaServed": {"@type": "Place", "name": f"{n}, Birmingham"},
               "offers": [{"@type": "Offer", "name": "2-hour lesson", "price": "70", "priceCurrency": "GBP"}, {"@type": "Offer", "name": "10-hour block", "price": "350", "priceCurrency": "GBP"}]},
              faq_schema(faqs), crumbs_schema([("Home", ""), ("Birmingham", HUB), (n, f"birmingham/{slug}.html")])]
    desc = f"Driving lessons in {n}, Birmingham ({', '.join(a['districts'][:2])}): a 10-hour plan built on the local roads, {c0[0]} test centre {mi(c0[1])} away, £35/hr and a free app."
    if len(desc) > 158: desc = f"Driving lessons in {n}, Birmingham: a 10-hour plan built on the local roads, {c0[0]} test centre {mi(c0[1])} away, £35/hr and a free app."
    if len(desc) > 158: desc = f"Driving lessons in {n}, Birmingham: a 10-hour plan built on the local roads, £35/hr and a free app."
    return page(f"birmingham/{slug}.html", f"Driving Lessons {n}: 10-Hour Plan | SQ Driving School", desc, body, root, active="areas.html", schema=schema)


def hub():
    root = ""; order = sorted(A, key=lambda s: A[s]["name"])
    rows = "".join(f'<tr><td><a href="birmingham/{s}.html">{A[s]["name"]}</a></td><td>{", ".join(A[s]["districts"][:3])}</td><td>{A[s]["centres"][0][0]} · {mi(A[s]["centres"][0][1])}</td><td>{A[s]["rb"]}</td><td>{A[s]["dual"]:g} mi</td></tr>' for s in order)
    cen = {}
    for s in A:
        for c in A[s]["centres"]: cen[c[0]] = c
    crows = "".join(f'<tr><td><a href="{c[5]}">{c[0]}</a></td><td>{c[2]}%</td><td>{c[3]}%</td><td>{c[4]:g} weeks</td><td>{sum(1 for s in A if A[s]["centres"][0][0] == c[0])}</td></tr>' for c in sorted(cen.values(), key=lambda c: -c[2]))
    norb = sum(1 for s in A if A[s]["rb"] == 0); nod = sum(1 for s in A if A[s]["dual"] < 0.3)
    faqs = [("How much are driving lessons in Birmingham?", "£70 for a 2-hour lesson (£35 an hour), £40 for a single hour, or £350 for 10 hours. NHS staff and students pay £320 for 10 hours. Manual and automatic are the same price."),
            ("Which parts of Birmingham do you cover?", f"The {len(A)} areas listed on this page. Send your postcode when you book and we confirm an instructor for your street before you pay."),
            ("Which Birmingham driving test centre should I choose?", "Usually the nearest, because you can practise on the roads around it. The table on this page shows each centre's DVSA pass rate and waiting time."),
            ("What is different about SQ Driving School?", "Each area gets a 10-hour plan built on the roads that are really there, and every lesson is tracked in the free DriveSQ Student Portal app."),
            ("Is SQ Driving School part of DriveSQ?", "Yes. SQ Driving School is a brand owned and managed by DriveSQ. The same instructors, prices and Student Portal apply.")]
    faq_html = "".join(f'<details data-reveal="up"><summary>{q}</summary><div>{x}</div></details>' for q, x in faqs)
    body = page_hero("Birmingham", "Driving lessons in Birmingham.", f"A 10-hour lesson plan for each of {len(A)} Birmingham areas, built on the roads that are really there. £35 an hour, manual or automatic, with the free DriveSQ Student Portal app.",
                     ["Birmingham"], root,
                     f'<div class="btn-row mt-2" data-reveal="up"><a class="btn btn--red" href="book.html">{icon("calendar")} Book in 60 seconds</a><a class="btn btn--ghost" data-wa="Hi! I\'d like driving lessons in Birmingham." href="https://wa.me/{WA}">{icon("wa")} WhatsApp</a></div>')
    body += reassure()
    body += f"""<section class="section"><div class="container"><div class="section__head"><div class="eyebrow">{len(A)} areas</div><h2 data-split>Pick your area.</h2><p class="lead">Every area has its own plan. {norb} of them have no full-size roundabout within a mile and {nod} have almost no dual carriageway, so those lessons are planned as a drive out.</p></div>
<div style="overflow-x:auto"><table class="summary"><tr><td><b>Area</b></td><td><b>Postcodes</b></td><td><b>Nearest test centre</b></td><td><b>Roundabouts within a mile</b></td><td><b>Dual carriageway</b></td></tr>{rows}</table></div>
<p class="note">Road counts: Ordnance Survey open data, within one mile of the middle of each area. Full tables are on DriveSQ: <a href="{D['roads_page']}">Birmingham roads for learner drivers</a>.</p></div></section>
<section class="section section--alt"><div class="container" style="max-width:900px"><div class="section__head"><div class="eyebrow">Test centres</div><h2 data-split>Birmingham test centres.</h2></div>
<div style="overflow-x:auto"><table class="summary"><tr><td><b>Centre</b></td><td><b>Pass rate {D['year']}</b></td><td><b>First attempts</b></td><td><b>Median wait ({D['wait_month']})</b></td><td><b>Nearest for</b></td></tr>{crows}</table></div>
<p class="note">DVSA figures. "Nearest for" counts how many of our {len(A)} areas are closest to that centre. Charts and month-by-month results are on each centre's DriveSQ page.</p></div></section>
<section class="section"><div class="container split" style="align-items:start">
  <div data-reveal="left" class="prose"><h2 class="mt-0">One app for every lesson</h2><p>Birmingham learners use the free DriveSQ Student Portal: book and move lessons, see your progress after each one and practise theory questions in between.</p>
  <div class="btn-row"><a class="btn btn--red btn--sm" href="{APP}" target="_blank" rel="noopener">Get it on the App Store ↗</a><a class="btn btn--ghost btn--sm" href="student-portal.html">How the portal works</a></div><p class="note">Android learners use the same portal in their browser.</p></div>
  <div data-reveal="right" class="card"><div class="card__icon">{icon('layers')}</div><h3>Two sites, one school</h3><p class="mb-0">SQ Driving School plans the lessons; DriveSQ, which owns and runs it, publishes the data behind them. For every Birmingham guide, test centre chart and postcode page, see <a href="{D['hub']}">driving lessons in Birmingham on DriveSQ</a>.</p></div>
</div></section>
<section class="section section--alt"><div class="container"><div class="section__head"><div class="eyebrow">Prices</div><h2 data-split>Clear prices in Birmingham.</h2></div>{prices_block()}</div></section>
<section class="section"><div class="container" style="max-width:900px"><div class="section__head"><div class="eyebrow">Birmingham FAQ</div><h2 data-split>Questions from Birmingham learners.</h2></div><div class="faq">{faq_html}</div></div></section>
{cta(root, "Start driving in Birmingham.")}"""
    schema = [{"@context": "https://schema.org", "@type": "Service", "serviceType": "Driving lessons", "name": "Driving lessons in Birmingham",
               "provider": {"@type": "DrivingSchool", "name": "SQ Driving School", "url": SITE, "telephone": "+44 7352 932003"}, "areaServed": {"@type": "City", "name": "Birmingham"},
               "offers": [{"@type": "Offer", "name": "2-hour lesson", "price": "70", "priceCurrency": "GBP"}, {"@type": "Offer", "name": "10-hour block", "price": "350", "priceCurrency": "GBP"}]},
              faq_schema(faqs), crumbs_schema([("Home", ""), ("Birmingham", HUB)])]
    return page(HUB, "Driving Lessons Birmingham | 10-Hour Plans | SQ Driving School", f"Driving lessons in Birmingham: a 10-hour plan for each of {len(A)} areas, built on the local roads, with DVSA test centre results. £35/hr and a free app.", body, root, active="areas.html", schema=schema)


def all_pages():
    out = {HUB: hub()}
    for s in A: out[f"birmingham/{s}.html"] = area_page(s)
    return out
