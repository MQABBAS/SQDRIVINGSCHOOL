"""Video pages: one watch page per short DriveSQ video, with the question, answer, rule and a full transcript.

Data is _build/data/videos.json (taken from the video scripts, so the transcript is the words actually spoken).
The video files stay where SQ Studio keeps them; each page embeds the file and declares it with VideoObject markup.
"""
import json, os
from hub_shell import *
import pages_road_data as RD

VIDEOS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "videos.json")))
PLAN = [x for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "video_plan.json"))) if x["slug"] not in {v["slug"] for v in VIDEOS}]
FILES = "https://vwvbfqrlumvoabzkjxoa.supabase.co/storage/v1/object/public/sq-videos/library/"
SRC = [("GOV.UK — The Highway Code", "https://www.gov.uk/guidance/the-highway-code"),
       ("GOV.UK — Understanding your driving test result", "https://www.gov.uk/guidance/understanding-your-driving-test-result")]
SIDE = RD.SIDE
NAMES = {"parallel-park-reference": "Parallel park"}
name = lambda v: NAMES.get(v["slug"]) or v["slug"].replace("-", " ").capitalize()


_len = lambda v: f"{v['duration']} seconds" if v["duration"] < 100 else f"{v['duration'] // 60} min {v['duration'] % 60} s"


def _file(v):
    return FILES.replace("library/", "") + v["file"] if v.get("file") else f"{FILES}{v['slug']}.mp4"


def _title(v):
    if v.get("page_title"):
        return v["page_title"]
    if v["kind"] in ("story", "clip", "guide"):
        return v["title"]
    q = v["lines"][1] if len(v["lines"]) > 1 else ""
    return f"{name(v)}: {q[0].lower() + q[1:]}" if q else name(v)


def _player(v, root="../"):
    alt = f"Animated driving video: {v['caption'] or _title(v)}"
    return (f'<figure style="max-width:360px;margin:0 auto 1.4em"><video controls playsinline preload="none" poster="{root}assets/video/{v["slug"]}.jpg" width="540" height="960" '
            f'style="width:100%;height:auto;border-radius:18px;background:#000;display:block" aria-label="{alt.replace(chr(34), "")}">'
            f'<source src="{_file(v)}" type="video/mp4">Your browser cannot play this video. The full transcript is below.</video>'
            f'<figcaption style="font-size:.85em;color:var(--grey);text-align:center;margin-top:.5em">{_len(v)} · {v["tag"]} · made by DriveSQ</figcaption></figure>')


def video_page(v, same):
    path = f"videos/{v['slug']}.html"
    t = _title(v)
    setup = v["lines"][0] if v["lines"] else ""
    if v["kind"] == "quiz":
        opts = v["options"] or []
        ans = opts[v["answer"]] if opts and v["answer"] is not None else ""
        explain = [l for l in v["lines"][3:]]
        q = v["lines"][1]
        mid = (f'<h2>The question</h2><p>{setup.rstrip("!") + "."} <b>{q}</b></p><ul>{"".join(f"<li>{chr(65 + i)}: {o}</li>" for i, o in enumerate(opts))}</ul>'
               f'<h2>The answer</h2><p><b>{chr(65 + v["answer"])}: {ans}.</b> {" ".join(explain)}</p>'
               + (f'<h2>The rule</h2><p><b>{v["rule"]}.</b> Source: {v["rule_src"]}. Read it in full in <a href="https://www.gov.uk/guidance/the-highway-code" rel="noopener">the Highway Code on GOV.UK</a>.</p>' if v["rule"] else ""))
        faqs = [(q if len(q) > 12 else f"{name(v)}: {q}", f"{ans}. {' '.join(explain)}" + (f" ({v['rule_src']}.)" if v["rule_src"] else ""))]
        desc = f"{v['duration']}-second video. {setup.rstrip('!')}. {q} Watch, then check the answer, the Highway Code rule and the full transcript."
        keys = [f"Question: {q}", f"Answer: {ans}."] + ([f"{v['rule']} ({v['rule_src']})."] if v["rule"] else [])
    elif v["kind"] in ("clip", "guide"):
        first = " ".join(v["lines"])[:230].rsplit(" ", 1)[0]
        mid = (f'<h2>What this video covers</h2><p>{v["caption"]}</p>' if v.get("caption") else "")
        faqs = []
        desc = f"{v['duration'] // 60} minute video. {v['caption']}" if v["kind"] == "guide" else f"{v['duration']}-second video. {first}…"
        keys = [v["caption"]] if v.get("caption") else [first + "…"]
    else:
        mid = f'<h2>What went wrong</h2><p>{v["caption"]}</p><p>The video shows one drive on a driving test twice: first as the learner saw it, then as the examiner marked it.</p>'
        faqs = [(v["title"], v["caption"])]
        desc = f"{v['duration']}-second video. {v['caption']}"
        keys = [v["caption"]]
    more = "".join(f'<li><a href="{o["slug"]}.html">{_title(o)}</a></li>' for o in same[:6])
    body = f"""{_player(v)}
{mid}
<h2>Transcript</h2>
<p>{"<br>".join(v["lines"])}</p>
<h2>Practise it on a lesson</h2>
<p>Watching is the start. On a lesson your instructor sets up the same situation on a real road until you get it right without thinking, and marks the skill in your free DriveSQ Student Portal.</p>
{f'<h2>More {v["tag"].lower()} videos</h2><ul>{more}</ul>' if more else ''}
<p class="mt-2"><a href="../videos.html">All driving videos →</a></p>"""
    vo = [{"@context": "https://schema.org", "@type": "VideoObject", "name": t, "description": desc, "thumbnailUrl": [f"{SITE}/assets/video/{v['slug']}.jpg"], "uploadDate": UPDATED_ISO + "T09:00:00+00:00",
           "duration": f"PT{v['duration']}S", "contentUrl": _file(v), "transcript": " ".join(v["lines"]), "inLanguage": "en-GB",
           "publisher": {"@type": "Organization", "name": "SQ Driving School", "logo": {"@type": "ImageObject", "url": SITE + "/assets/img/icon-512.png"}}}]
    stats = [(f"{v['duration']}s" if v["duration"] < 100 else f"{v['duration'] // 60} min", "video length"), (v["tag"], "topic"), ("£35", "per hour")]
    return path, shell(path, f"{t} | Driving Video", v["tag"], [("Videos", "videos.html"), (name(v), path)], t if t.endswith(("?", ".")) else t + ".", desc, stats, keys, body, faqs, SRC,
                       [("knowledge.html", "Guides", "Driving knowledge hub", "Plain-English guides for learners."),
                        ("driving-test-readiness-checker.html", "Tool", "Am I ready for my test?", "A two-minute check."),
                        ("driving-lessons-manchester.html", "Manchester", "Driving lessons in Manchester", "Prices and every area.")],
                       side_title="Learn it on the road", booking_heading="Book a lesson in 60 seconds", kind="WebPage", extra_schema=vo, active="knowledge.html", side_html=SIDE)


def hub():
    tags = sorted({v["tag"] for v in VIDEOS})
    secs = ""
    for tg in tags:
        cards = "".join(f'<a class="card" href="videos/{v["slug"]}.html" data-reveal="up" style="padding:0;overflow:hidden"><img src="assets/video/{v["slug"]}.jpg" width="540" height="960" loading="lazy" '
                        f'alt="Still from the driving video: {_title(v).replace(chr(34), "")}" style="width:100%;height:auto;aspect-ratio:9/12;object-fit:cover;display:block"><div style="padding:14px 16px"><h3 style="font-size:1rem;margin:0">{_title(v)}</h3><p class="mb-0" style="font-size:.85em">{_len(v)}</p></div></a>'
                        for v in VIDEOS if v["tag"] == tg)
        secs += f'<section class="section--tight"><div class="container"><h2 id="{tg.lower().replace(" ", "-")}">{tg}</h2><div class="grid grid--4" data-stagger=".04">{cards}</div></div></section>'
    topics = list(dict.fromkeys(x["topic"] for x in PLAN))
    soon = ""
    for tp in topics:
        items = "".join(f'<div class="card" data-reveal="up" style="opacity:.75;border-style:dashed"><span class="k-cat">Coming soon</span><h3 style="font-size:1rem;margin:.3em 0 0">{x["title"]}</h3></div>' for x in PLAN if x["topic"] == tp)
        soon += f'<h3 id="soon-{tp.lower().replace(" ", "-").replace(",", "")}" class="mt-3">{tp}</h3><div class="grid grid--3" data-stagger=".04">{items}</div>'
    if soon:
        secs += f'<section class="section--tight" id="coming-soon"><div class="container"><div class="section__head"><div class="eyebrow">In production</div><h2>Videos we are making next</h2><p class="lead">{len(PLAN)} more videos, topic by topic. Each one appears here with its own page and transcript as soon as it is finished.</p></div>{soon}</div></section>'
    desc = f"{len(VIDEOS)} short driving videos for learners: a real situation, a question, the answer and the Highway Code rule behind it, each with a full transcript."
    body = page_hero("Driving videos", "Short driving videos for learners.", desc, ["Videos"], "",
                     f'<div class="article-meta" data-reveal="up"><span class="rx-badge"><i></i>Videos</span><span>Updated {UPDATED}</span><span>By SQ Driving School · part of DriveSQ</span></div>')
    body += f'<section class="section--tight"><div class="container"><div class="hero__badges">{"".join(f"<a class=chip href=#{tg.lower().replace(chr(32), chr(45))}>{tg}</a>" for tg in tags)}</div></div></section>' + secs
    body += booking_block().replace('href="../', 'href="') + cta("")
    body += '<link rel="stylesheet" href="assets/css/research.css"><script src="assets/js/research.js" defer></script>'
    sch = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Short driving videos for learners", "description": desc, "url": f"{SITE}/videos.html",
            "hasPart": [{"@type": "WebPage", "name": _title(v), "url": f"{SITE}/videos/{v['slug']}.html"} for v in VIDEOS]}]
    return page("videos.html", "Driving Videos for Learners | Quiz & Test Fault Clips", desc, body, "", active="knowledge.html", schema=sch)


def all_pages():
    out = {"videos.html": hub()}
    for v in VIDEOS:
        same = [o for o in VIDEOS if o["tag"] == v["tag"] and o["slug"] != v["slug"]]
        k = sum(map(ord, v["slug"])) % max(1, len(same))
        path, html = video_page(v, same[k:] + same[:k])
        out[path] = html
    return out
