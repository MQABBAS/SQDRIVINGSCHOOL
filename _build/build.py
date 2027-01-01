import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from layout import SITE
import pages_main as M, pages_more as R, pages_extra as X, pages_comfort as C, pages_book as K, pages_seo as SEO, pages_knowledge as KN, pages_postcodes as PCD, pages_gearbox as GB, pages_niche as NI, pages_research as RS, pages_toolkit as TK, pages_routes as RT, pages_faults as TF, pages_solihull as SOL, pages_sol_more as SOLM, pages_sol_roads as SOLR

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
pages = {
    "index.html": M.index(), "lessons.html": M.lessons(), "prices.html": M.prices(), "discounts.html": M.discounts(),
    "offer-m16-m18-m19.html": M.offer(), "intensive.html": __import__("pages_flagship").intensive_mcr(), **{k: f() for k, f in __import__("pages_flagship").NEW_PAGES.items()},
    "tools.html": R.tools(), "postcode-checker.html": R.postcode_page(), "theory-quiz.html": R.quiz_page(),
    "hazard-game.html": R.hazard_page(), "test-centres.html": R.centres_page(), "student-portal.html": R.portal_page(),
    "areas.html": R.areas_page(), "faq.html": R.faq_page(), "contact.html": R.contact_page(), "about.html": R.about_page(),
    "privacy.html": R.privacy_page(), "review-policy.html": R.review_page(), "404.html": R.notfound_page(),
    "guides.html": X.guides_hub(), "comfort.html": C.comfort_page(), "book.html": K.book_page(), "passes.html": __import__("pages_media").passes_page(), "free-prize-draw.html": K.draw_page(), "gift-vouchers.html": K.voucher_page(), "first-lesson.html": C.first_lesson_page(), "road-signs.html": X.signs_page(), "dashboard-lights.html": X.dash_page(),
}
HOODS = SEO.neighbourhoods()
for b in R.BOROUGHS:
    html = R.borough_page(b)
    hoods = "".join(f'<a class="chip" href="../driving-lessons/{x["slug"]}.html">{x["name"]}</a>' for x in HOODS if x["borough"] == b[1])
    svcs = "".join(f'<a class="chip" href="../services/{x[0]}-{b[0]}.html">{x[1]}</a>' for x in SEO.SERVICES)
    marker = '<div class="mt-3"><h3>Other areas</h3>'
    assert marker in html
    pcs = "".join(f'<a class="chip" href="../postcodes/{c[0].lower()}.html">{c[0]}</a>' for c in PCD.postcode_list(SEO.load_postcodes) if c[1] == b[1])
    html = html.replace(marker, f'<div class="mt-3"><h3>Postcodes in {b[1]}</h3><div class="hero__badges">{pcs}</div></div><div class="mt-3"><h3>Neighbourhoods in {b[1]}</h3><div class="hero__badges">{hoods}</div></div><div class="mt-3"><h3>Lessons in {b[1]}</h3><div class="hero__badges">{svcs}</div></div>' + marker)
    pages[f"areas/{b[0]}.html"] = html
pages["areas.html"] = SEO.areas_index(HOODS)
pages["services.html"] = SEO.services_index()
for n in HOODS:
    pages[f"driving-lessons/{n['slug']}.html"] = SEO.neighbourhood_page(n, HOODS)
for sv in SEO.SERVICES:
    pages[f"services/{sv[0]}.html"] = SEO.service_hub(sv, HOODS)
    for b in R.BOROUGHS:
        pages[f"services/{sv[0]}-{b[0]}.html"] = SEO.service_borough(sv, b, HOODS)
for g in X.GUIDES:
    pages[f"guides/{g[0]}.html"] = X.guide_page(g)
CODES = PCD.postcode_list(SEO.load_postcodes)
for e in CODES:
    pages[f"postcodes/{e[0].lower()}.html"] = PCD.postcode_page(e, CODES, HOODS)
pages["postcodes.html"] = PCD.postcode_index(CODES, HOODS)
pages["driving-lessons-near-me.html"] = PCD.near_me_page(CODES, HOODS)
for kind in ("automatic", "manual"):
    pages[f"{kind}-driving-lessons-manchester.html"] = GB.pillar(kind, HOODS)
    for n in HOODS:
        pages[f"{kind}-driving-lessons/{n['slug']}.html"] = GB.gearbox_area_page(kind, n, HOODS)
pages["nhs-driving-lessons.html"] = NI.nhs_hub()
pages["student-driving-lessons-manchester.html"] = NI.students_hub()
for h in NI.HOSPITALS:
    pages[f"nhs/{NI.slugify(h[0])}.html"] = NI.hospital_page(h, HOODS)
for c in NI.COLLEGES:
    pages[f"students/{NI.slugify(c[0])}.html"] = NI.college_page(c, HOODS)
pages["knowledge.html"] = KN.hub()
pages["knowledge/greater-manchester-driving-test-centres.html"] = KN.centres_overview()
for a in KN.ARTICLES:
    pages[f"knowledge/{a['slug']}.html"] = KN.article_page(a)
for c in KN.CENTRES:
    pages[f"knowledge/test-centre-{c[0]}.html"] = KN.centre_page(c)
pages.update(RS.all_pages())
pages.update(TK.all_pages())
pages.update(RT.all_pages())
pages.update(TF.all_pages())
pages.update(SOL.all_pages())
pages.update(SOLM.all_pages())
pages.update(SOLR.all_pages())
import pages_sol_gaps as SOLG
_g = SOLG.gap_pages()
assert not (set(_g) & set(pages)), set(_g) & set(pages)
pages.update(_g)
import pages_birmingham as BRUM
_b = BRUM.all_pages()
assert not (set(_b) & set(pages)), set(_b) & set(pages)
pages.update(_b)
import pages_sol_local as SOLL
_l = SOLL.all_pages()
assert not (set(_l) & set(pages)), set(_l) & set(pages)
pages.update(_l)
import pages_niche2 as NICHE2
_n2 = NICHE2.all_pages()
assert not (set(_n2) & set(pages)), set(_n2) & set(pages)
pages.update(_n2)
import pages_sitemap as SM
# hand-written inner-Manchester, Wythenshawe & Altrincham pages replace the templated versions
import pages_local as LOCAL
pages.update(LOCAL.all_pages())
for _d in ("driving-lessons", "automatic-driving-lessons", "manual-driving-lessons"):
    pages.pop(f"{_d}/chorlton.html", None)  # duplicate of chorlton-cum-hardy; a redirect file is kept in the repo
import pages_manchester as MAN
pages.update(MAN.all_pages())
# areas/manchester.html is the borough hub (postcodes, neighbourhoods) — the pillar owns "driving lessons Manchester"
_am = pages["areas/manchester.html"]
_old_t = "Driving Lessons Manchester | SQ Driving School"
assert _old_t in _am
_am = _am.replace("<title>" + _old_t + "</title>", "<title>Manchester Areas &amp; Postcodes We Cover | SQ Driving School</title>").replace('content="' + _old_t + '"', 'content="Manchester Areas &amp; Postcodes We Cover | SQ Driving School"')
_mk = '<div class="mt-3"><h3>Postcodes in Manchester</h3>'
assert _mk in _am
_am = _am.replace(_mk, '<div class="mt-3"><a class="btn btn--red" href="../driving-lessons-manchester.html">Driving lessons in Manchester — prices, test centres &amp; lesson planner →</a></div>' + _mk, 1)
pages["areas/manchester.html"] = _am
import pages_roads as ROADS, pages_places as PLACES
_new_places = PLACES.all_pages()
assert not (set(_new_places) & set(pages)), set(_new_places) & set(pages)
pages.update(ROADS.all_pages())
import pages_road_data as ROADDATA
_rd, ROAD_INDEX = ROADDATA.all_pages()
assert not (set(_rd) & set(pages)), set(_rd) & set(pages)
pages.update(_rd)
def _road_data_links(html, root=""):
    chips = "".join(f'<a class="chip" href="{root}{p}">{r}</a>' for p, r, _ in ROAD_INDEX)
    block = ('<section class="section section--alt" id="road-data"><div class="container"><div class="section__head"><div class="eyebrow">Department for Transport data</div>'
             f'<h2>Traffic and collision figures for {len(ROAD_INDEX)} numbered roads</h2><p class="lead">How busy each road is, its busiest sections, what uses it and what that means for a learner.</p></div>'
             f'<div class="hero__badges">{chips}</div></div></section>')
    return html if 'id="road-data"' in html else html.replace("</main>", block + "</main>", 1)
pages["roads.html"] = _road_data_links(pages["roads.html"])
import pages_road_sections as ROADSEC
_rs, SECTION_INDEX = ROADSEC.all_pages(ROAD_INDEX)
assert not (set(_rs) & set(pages)), set(_rs) & set(pages)
pages.update(_rs)
_by_road = {}
for _p, _r, _a, _b, _boro in SECTION_INDEX:
    _by_road.setdefault(_r, []).append((_p, _a, _b, _boro))
_road_paths = {r: p for p, r, _ in ROAD_INDEX}
_MARK = '<p class="mt-2"><a href="../roads.html">All Greater Manchester road guides'
for _r, _items in _by_road.items():
    _list = f'<h2 id="sections">Section by section</h2><p>Traffic and collision figures for each counted stretch of the {_r}.</p><ul>' + "".join(f'<li><a href="{os.path.basename(p)}">{a} to {b}</a>, {boro}</li>' for p, a, b, boro in _items) + "</ul>"
    if _r in _road_paths:
        assert _MARK in pages[_road_paths[_r]]
        pages[_road_paths[_r]] = pages[_road_paths[_r]].replace(_MARK, _list + _MARK, 1)
_orphans = [(p, r, a, b, boro) for p, r, a, b, boro in SECTION_INDEX if r not in _road_paths]
if _orphans:
    _ol = '<div class="container" style="max-width:900px"><h3>Sections of other numbered roads</h3><ul>' + "".join(f'<li><a href="{p}">{r}: {a} to {b}</a>, {boro}</li>' for p, r, a, b, boro in _orphans) + "</ul></div>"
    pages["roads.html"] = pages["roads.html"].replace('</section></main>', _ol + '</section></main>', 1) if '</section></main>' in pages["roads.html"] else pages["roads.html"].replace("</main>", _ol + "</main>", 1)

import pages_videos as VID
_vp = VID.all_pages()
assert not (set(_vp) & set(pages)), set(_vp) & set(pages)
pages.update(_vp)
import pages_quiz_topics as QUIZ
_qp = QUIZ.all_pages()
assert not (set(_qp) & set(pages)), set(_qp) & set(pages)
pages.update(_qp)
pages["videos.html"] = pages["videos.html"].replace("</main>", '<section class="section--tight" id="quiz-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Test yourself by topic</h3><p>Every question from these videos, grouped by topic, with the answer and the rule behind it.</p><p><a class="btn btn--primary" href="driving-quiz.html">Driving quizzes by topic</a></p></div></div></section></main>', 1)
pages["knowledge.html"] = pages["knowledge.html"].replace("</main>", '<section class="section--tight" id="videos-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Prefer to watch?</h3><p class="mb-0">111 short driving videos, each with a question, the answer, the Highway Code rule and a full transcript. <a href="videos.html">Watch the driving videos →</a></p></div></div></section>' + "</main>", 1)
import pages_sectors as SECT
_sp, SECTOR_INDEX = SECT.all_pages({c[0] for c in CODES}, ROAD_INDEX)
assert not (set(_sp) & set(pages)), set(_sp) & set(pages)
pages.update(_sp)
_SEC_MARK = '<div class="mt-3"><h3>Nearby postcodes</h3>'
def sector_block(dist, root=""):
    items = [(p, s) for p, s, d in SECTOR_INDEX if d == dist]
    return ('<div class="mt-3" id="sectors"><h3>Postcode sectors in ' + dist + '</h3><div class="hero__badges">' + "".join(f'<a class="chip" href="{root}{os.path.basename(p)}">{s}</a>' for p, s in items) + '</div></div>') if items else ""
for _d in {d for _, _, d in SECTOR_INDEX}:
    _k = f"postcodes/{_d.lower()}.html"
    assert _SEC_MARK in pages[_k], _k
    pages[_k] = pages[_k].replace(_SEC_MARK, sector_block(_d) + _SEC_MARK, 1)

import pages_landmarks as LANDMARKS
_pp, PLACE_LIST = LANDMARKS.all_pages(SECTOR_INDEX, {c[0] for c in CODES}, ROAD_INDEX)
assert not (set(_pp) & set(pages)), set(_pp) & set(pages)
pages.update(_pp)
_PLACES_BLOCK = '<section class="section--tight" id="places-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Near a railway or bus station?</h3><p class="mb-0">Road and traffic guides for ' + str(len(PLACE_LIST)) + ' stations across Greater Manchester. <a href="places.html">Find driving lessons near a station →</a></p></div></div></section>'
pages["areas.html"] = pages["areas.html"].replace("</main>", _PLACES_BLOCK + "</main>", 1)
pages.update(_new_places)
import pages_wards as WARDS
_wp, WARD_INDEX = WARDS.all_pages(SECTOR_INDEX, ROAD_INDEX)
assert not (set(_wp) & set(pages)), set(_wp) & set(pages)
pages.update(_wp)
_WARDS_BLOCK = '<section class="section--tight" id="wards-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Know your council ward?</h3><p class="mb-0">Road guides to ' + str(len(WARD_INDEX)) + ' wards across the ten boroughs, each compared with its borough average. <a href="wards.html">Find your ward →</a></p></div></div></section>'
pages["areas.html"] = pages["areas.html"].replace("</main>", _WARDS_BLOCK + "</main>", 1)
import pages_driving_to as DTO
_dt, DTO_INDEX = DTO.all_pages(SECTOR_INDEX, {c[0] for c in CODES}, ROAD_INDEX, WARD_INDEX)
assert not (set(_dt) & set(pages)), set(_dt) & set(pages)
pages.update(_dt)
pages["areas.html"] = pages["areas.html"].replace("</main>", '<section class="section--tight" id="driving-to-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Driving to a hospital, college, airport or test centre?</h3><p class="mb-0">' + str(len(DTO_INDEX)) + ' measured guides to the roads around them. <a href="driving-to.html">See the driving-to guides →</a></p></div></div></section></main>', 1)
import pages_destinations as DEST
_dp, DEST_INDEX = DEST.all_pages(SECTOR_INDEX, {c[0] for c in CODES}, ROAD_INDEX, WARD_INDEX, [(x[3], x[4]) for x in DTO_INDEX] + [(x["e"], x["n"]) for x in PLACE_LIST])
assert not (set(_dp) & set(pages)), set(_dp) & set(pages)
pages.update(_dp)
pages["areas.html"] = pages["areas.html"].replace("</main>", '<section class="section--tight" id="destinations-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Metrolink stops, shopping centres, business parks and more</h3><p class="mb-0">' + str(len(DEST_INDEX)) + ' destination guides with the signals, crossings and roundabouts mapped nearby. <a href="destinations.html">See the destination guides →</a></p></div></div></section></main>', 1)
import pages_streets as STREETS
_st, STREET_INDEX = STREETS.all_pages(SECTOR_INDEX, {c[0] for c in CODES}, ROAD_INDEX, WARD_INDEX)
assert not (set(_st) & set(pages)), set(_st) & set(pages)
pages.update(_st)
pages["roads.html"] = pages["roads.html"].replace("</main>", '<section class="section--tight" id="streets-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Looking for a street by name?</h3><p class="mb-0">' + str(len(STREET_INDEX)) + ' street guides with speed limits, crossings and collision records. <a href="streets.html">See the street guides →</a></p></div></div></section></main>', 1)
import pages_speed_limits as SPEED
_sl = SPEED.all_pages({x[0] for x in STREET_INDEX})
assert not (set(_sl) & set(pages)), set(_sl) & set(pages)
pages.update(_sl)
pages["streets.html"] = pages["streets.html"].replace("</main>", '<section class="section--tight" id="speed-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Speed limits by borough</h3><p class="mb-0">How much of each borough is 20, 30 or 40 mph, and where collisions happen by limit. <a href="research/speed-limits-greater-manchester.html">See the speed limit data →</a></p></div></div></section></main>', 1)
import pages_junctions as JUNCTIONS
_jp = JUNCTIONS.all_pages(ROAD_INDEX)
assert not (set(_jp) & set(pages)), set(_jp) & set(pages)
pages.update(_jp)
pages["roads.html"] = pages["roads.html"].replace("</main>", '<section class="section--tight" id="junctions-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Junctions and roundabouts</h3><p class="mb-0">Where collisions happen by junction type, and where numbered roads meet. <a href="research/greater-manchester-junction-collisions.html">See the junction data →</a></p></div></div></section></main>', 1)
import pages_school_roads as SCHOOLS
_sc, SCHOOL_INDEX = SCHOOLS.all_pages(SECTOR_INDEX, {c[0] for c in CODES}, ROAD_INDEX, WARD_INDEX, [(x[3], x[4]) for x in DTO_INDEX if x[2] == "college"])
assert not (set(_sc) & set(pages)), set(_sc) & set(pages)
pages.update(_sc)
pages["areas.html"] = pages["areas.html"].replace("</main>", '<section class="section--tight" id="schools-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Driving past a school?</h3><p class="mb-0">School-run road guides for ' + str(len(SCHOOL_INDEX)) + ' secondary schools, with the rules for driving past one. <a href="schools.html">See the school road guides →</a></p></div></div></section></main>', 1)
import pages_neighbourhoods as NHOOD
_nh, NHOOD_INDEX = NHOOD.all_pages(SECTOR_INDEX, {c[0] for c in CODES}, ROAD_INDEX, WARD_INDEX)
assert not (set(_nh) & set(pages)), set(_nh) & set(pages)
pages.update(_nh)
pages["areas.html"] = pages["areas.html"].replace("</main>", '<section class="section--tight" id="neighbourhoods-link"><div class="container"><div class="rx-method" data-reveal="up"><h3>Smaller suburbs and villages</h3><p class="mb-0">' + str(len(NHOOD_INDEX)) + ' more local road guides, each measured from the place itself. <a href="neighbourhoods.html">See the local road guides →</a></p></div></div></section></main>', 1)
import pages_road_boroughs as ROADBORO
_rb, ROADBORO_INDEX = ROADBORO.all_pages(ROAD_INDEX, SECTION_INDEX, WARD_INDEX)
assert not (set(_rb) & set(pages)), set(_rb) & set(pages)
pages.update(_rb)
for _r in sorted({r for _, r, _ in ROADBORO_INDEX}):
    _blk = f'<h2 id="boroughs">The {_r} borough by borough</h2><p>How the {_r} compares in each borough it crosses.</p><div class="hero__badges">' + "".join(f'<a class="chip" href="{os.path.basename(p)}">{_r} in {c}</a>' for p, r, c in ROADBORO_INDEX if r == _r) + "</div>"
    if _r in _road_paths:
        _m = '<h2 id="sections">' if '<h2 id="sections">' in pages[_road_paths[_r]] else '<p class="mt-2"><a href="../roads.html">'
        assert _m in pages[_road_paths[_r]], _r
        pages[_road_paths[_r]] = pages[_road_paths[_r]].replace(_m, _blk + _m, 1)
# link the new pages from their hubs
def _inject(path, marker, html):
    assert marker in pages[path], (path, marker)
    pages[path] = pages[path].replace(marker, html + marker, 1)
_cards = lambda items: '<div class="grid grid--3" data-stagger=".05">' + "".join(f'<a class="rx-study" href="{h}" data-reveal="up"><span class="k-cat">{c}</span><h3>{t}</h3><p>{d}</p></a>' for h, c, t, d in items) + "</div>"
_CTA = '<section class="section--tight">\n  <div class="container">\n    <div class="cta zone-dark" data-reveal="zoom">'
_sec = lambda eyebrow, title, items: f'<section class="section"><div class="container"><div class="section__head"><div class="eyebrow">{eyebrow}</div><h2 data-split>{title}</h2></div>{_cards(items)}</div></section>\n'
_inject("guides.html", _CTA, _sec("Greater Manchester", "Local driving guides.", [(f"guides/{g[0]}.html", "Guide", g[1], g[2]) for g in PLACES.GUIDES] + [("roads.html", "Roads", "Road & junction guides", f"{len(ROADS.R)} roads learners worry about.")]))
_inject("student-driving-lessons-manchester.html", _CTA, _sec("Sixth forms &amp; schools", "More schools and sixth forms.", [(f"students/{x[0]}.html", "Students", x[1], x[2]) for x in PLACES.SCHOOLS]))
_inject("driving-lessons-manchester.html", _CTA, _sec("Know your roads", "Guides for Manchester learners.", [("roads.html", "Roads", "Road &amp; junction guides", f"{len(ROADS.R)} roads and junctions, how we teach them."), ("work.html", "Work", "Lessons around your job", f"{len(PLACES.WORK)} big workplaces, around shifts."), ("guides.html", "Guides", "Local driving guides", "Matchdays, 20 mph zones, box junctions and more.")]))
_inject("guides.html", _CTA, _sec("Questions people search", "Niche questions, straight answers.", [(f"guides/{g[0]}.html", "Guide", g[1], g[2][:90] + "…") for g in NICHE2.GUIDES]))
# chorlton.html is a redirect to chorlton-cum-hardy.html — point every link straight at the real page
for _p in list(pages):
    if "/chorlton.html\"" in pages[_p]:
        pages[_p] = pages[_p].replace("/chorlton.html\"", "/chorlton-cum-hardy.html\"")
# measured local numbers for each neighbourhood page, shared with DriveSQ (our parent school) so both sites quote the same figures:
# DVSA results for the two nearest test centres and what is on the road within a mile (OS Open Roads). The full tables live on drivesq.co.uk.
import json as _json
_DSQ = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "drivesq_places.json"), encoding="utf-8"))
def _measured(n):
    d = _DSQ["places"].get(n["slug"])
    if not d or (d["boro"] != n["borough"] and n["slug"] not in ("old-trafford", "brooklands")):
        return ""
    nm = n["name"]; mi = lambda x: f"{x:g} mile" + ("" if x == 1 else "s")
    rows = "".join(f'<tr><td>{"Nearest" if i == 0 else "Next nearest"} test centre</td><td><a href="{c[5]}">{c[0]}</a> · {mi(c[1])} · {c[2]}% pass rate</td></tr>' for i, c in enumerate(d["centres"]))
    rows += f'<tr><td>Roundabouts within a mile</td><td>{d["rb"]} full-size · {d["mini"]} small</td></tr><tr><td>Dual carriageway within a mile</td><td>{d["dual"]:g} mi</td></tr>'
    rows += f'<tr><td>A roads within a mile</td><td>{d["a"]:g} mi{(" · " + ", ".join(d["aroads"])) if d["aroads"] else ""}</td></tr><tr><td>Dead-end roads for quiet practice</td><td>{d["ends"]}</td></tr>'
    if d["mj"]:
        rows += f'<tr><td>Nearest motorway junction</td><td>{d["mj"][0][1]} · {mi(d["mj"][0][0])}</td></tr>'
    if d["rb"] == 0:
        tip = f"With no full-size roundabout within a mile of {nm}, we plan a trip out for roundabout practice early on."
    elif d["dual"] < 0.3:
        tip = f"There is almost no dual carriageway around {nm}, so we drive out to one before your test."
    elif d["rb"] >= 5:
        tip = f"{nm} has plenty of roundabouts close by, so lane choice gets practised from early lessons."
    else:
        tip = f"We use these numbers to plan which lessons stay in {nm} and which need a drive out."
    return f"""<section class="section"><div class="container" style="max-width:900px"><div class="section__head"><div class="eyebrow">Measured</div><h2 data-split>{nm} by the numbers.</h2></div>
<table class="summary">{rows}</table>
<p>{tip}</p>
<p class="note mb-0">Pass rates are DVSA figures for {_DSQ["year"]}; road counts are from Ordnance Survey open data, measured from the centre of {nm}. The full road table, every street name and current test waiting times are on DriveSQ, the school that runs SQ Driving School: <a href="{d["url"]}">{nm} driving lesson data on DriveSQ</a>.</p></div></section>
"""
_nm = 0
for _n in HOODS:
    _p = f"driving-lessons/{_n['slug']}.html"
    _blk = _measured(_n)
    if _blk and _p in pages and _CTA in pages[_p]:
        pages[_p] = pages[_p].replace(_CTA, _blk + _CTA, 1); _nm += 1
print("measured blocks", _nm)
_measured_has = lambda p: "by the numbers.</h2>" in pages.get(p, "")
# every page gets checkable facts: GOV.UK fees, DVSA pass-rate data and its local test centre, with sources
import re as _re
_CENTRES = {"west didsbury": "west-didsbury", "cheetham hill": "cheetham-hill", "sale": "sale", "bredbury": "bredbury", "chadderton": "chadderton",
            "bolton": "bolton", "bury": "bury", "rochdale": "rochdale", "atherton": "atherton"}
def _facts(path, html):
    root = "../" * path.count("/")
    txt = _re.sub(r"<[^>]+>", " ", html).lower()
    found = [(n, sl) for n, sl in _CENTRES.items() if _re.search(r"\b" + n + r"\b (driving )?test centre", txt)][:2]
    cen = "".join(f'<li><b>{n.title()} test centre:</b> routes, roads and pass rate in our <a href="{root}knowledge/test-centre-{sl}.html">{n.title()} guide</a>.</li>' for n, sl in found)
    return f"""<section class="section--tight"><div class="container"><div class="rx-method" data-reveal="up"><h3>Key facts, checked</h3><ul>
<li><b>Provisional licence:</b> £34 online — apply from 15 years 9 months.</li>
<li><b>Theory test:</b> £23. <b>Practical test:</b> £62 on weekdays, £75 evenings, weekends and bank holidays.</li>
<li><b>Great Britain car test pass rate:</b> {_DSQ["national"]}% in {_DSQ["year"]} (DVSA data).</li>{cen}
<li><b>Instructors:</b> ADIs (green badge) and PDIs (trainee, pink badge) — always disclosed before you book.</li>
<li><b>Our prices:</b> see <a href="{root}prices.html">lesson prices</a> — manual and automatic are the same.</li></ul>
<p class="rx-cite">Sources: <a href="https://www.gov.uk/apply-first-provisional-driving-licence" target="_blank" rel="noopener">GOV.UK provisional licence</a> · <a href="https://www.gov.uk/driving-test-cost" target="_blank" rel="noopener">GOV.UK test fees</a> · <a href="https://www.gov.uk/government/statistical-data-sets/car-driving-test-data-by-test-centre" target="_blank" rel="noopener">DVSA test data by centre</a></p></div></div></section>
"""
_nf = 0
for _p in list(pages):
    _h = pages[_p]
    _hx = _h.replace("free-learner-driver-resources.html", "")   # the footer link to the DriveSQ Learning Centre must not count as a "sources" section
    if "Sources" in _hx or "sources" in _hx.lower() or _CTA not in _h or _p in ("404.html", "privacy.html", "sitemap.html"):
        continue
    pages[_p] = _h.replace(_CTA, _facts(_p, _h) + _CTA, 1)
    _nf += 1
print("facts boxes", _nf)
pages["sitemap.html"] = SM.html_sitemap(pages)
for path, html in pages.items():
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(html)
LASTMOD = "2026-10-09"
groups = {}
for p in pages:
    if p == "404.html":
        continue
    sec = p.split("/")[0] if "/" in p else "main"
    groups.setdefault(sec, []).append(p)
index = ""
for sec, plist in sorted(groups.items()):
    NEW = ("solihull", "driving-lessons-solihull", "research", "driving/", "test-routes", "test-faults", "learner-toolkit", "sitemap.html", "knowledge", "test-centres.html")
    lm = lambda p: "2026-12-20" if (p.startswith("driving-lessons/") and _measured_has(p)) or p.startswith("birmingham/") or p == BRUM.HUB else "2026-10-24" if p in MAN.all_pages() or p == "areas/manchester.html" else "2026-10-16" if p.startswith(NEW) or p in ("book.html", "contact.html", "privacy.html") else LASTMOD
    _prev = {}
    try:
        import re as _re
        _prev = dict(_re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", open(os.path.join(OUT, f"sitemap-{sec}.xml")).read()))
    except OSError:
        pass
    _lm = lm
    lm = lambda p, _lm=_lm, _prev=_prev: max(_lm(p), _prev.get(f"{SITE}/{'' if p == 'index.html' else p}", ""))
    urls = "".join(f"  <url><loc>{SITE}/{'' if p == 'index.html' else p}</loc><lastmod>{lm(p)}</lastmod></url>\n" for p in sorted(plist))
    open(os.path.join(OUT, f"sitemap-{sec}.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    index += f"  <sitemap><loc>{SITE}/sitemap-{sec}.xml</loc><lastmod>{max(lm(p) for p in plist)}</lastmod></sitemap>\n"
open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{index}</sitemapindex>\n')
print(len(pages), "pages")
