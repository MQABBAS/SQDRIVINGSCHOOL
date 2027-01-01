"""Topic quizzes built from the DriveSQ video questions: one page per topic with every question, its answer and the rule it rests on.

Source: _build/data/videos.json (the questions, answers and cited rules shown in the videos). A topic only gets a page
when it has MIN quiz questions, so every page has enough to be worth doing.
"""
import os, re, collections
from hub_shell import *
import pages_videos as VID
import pages_road_data as RD

MIN = 3
SIDE = RD.SIDE
SRC = [("GOV.UK — The Highway Code", "https://www.gov.uk/guidance/the-highway-code"),
       ("GOV.UK — Driving test: cars", "https://www.gov.uk/driving-test"),
       ("DriveSQ — animated driving videos", "https://www.drivesq.co.uk/")]
sl = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and")).strip("-")
path_of = lambda tag: f"driving-quiz/{sl(tag)}-quiz.html"
INTRO = {
    "Would you?": "everyday situations where the tempting choice and the right choice are different",
    "Driving test faults": "the mistakes that most often cost marks on the practical test",
    "Test day": "what actually happens on the day of the practical test, and what does and does not count against you",
}


def _topics():
    T = collections.defaultdict(list)
    for v in VID.VIDEOS:
        if v["kind"] == "quiz" and v.get("options") and v.get("answer") is not None and len(v["lines"]) > 3:
            T[v["tag"]].append(v)
    return {t: vs for t, vs in T.items() if len(vs) >= MIN}


def topic_page(tag, vs, others):
    path, low = path_of(tag), tag.lower()
    about = INTRO.get(tag, f"{low}, using the situations a learner meets on real roads")
    rules = collections.OrderedDict()
    for v in vs:
        if v["rule_src"]:
            rules.setdefault(v["rule_src"], []).append(v)
    cards = []
    for i, v in enumerate(vs, 1):
        q, opts, ans = v["lines"][1], v["options"], v["options"][v["answer"]]
        explain = " ".join(v["lines"][3:])
        cards.append(f"""<h3 id="q{i}">{i}. {q}</h3>
<p>{v['lines'][0].rstrip('!')}.</p>
<ul>{"".join(f"<li>{chr(65 + k)}: {o}</li>" for k, o in enumerate(opts))}</ul>
<details style="margin:0 0 1.6em"><summary style="cursor:pointer;font-weight:700">Show the answer</summary>
<p><b>{chr(65 + v['answer'])}: {ans}.</b> {explain}</p>
{f'<p><b>{v["rule"]}.</b> Source: {v["rule_src"]}.</p>' if v['rule'] else ''}
<p><a href="../videos/{v['slug']}.html"><img src="../assets/video/{v['slug']}.jpg" alt="Still from the video: {VID._title(v).replace(chr(34), '')}" width="90" height="160" loading="lazy" style="border-radius:10px;vertical-align:middle;margin-right:.8em">Watch the {v['duration']}-second video →</a></p></details>""")
    rule_rows = "".join(f"<tr><td><b>{src}</b></td><td>{'; '.join(dict.fromkeys(x['rule'] for x in xs))}</td><td>{', '.join(f'<a href=' + chr(34) + '#q' + str(vs.index(x) + 1) + chr(34) + '>Q' + str(vs.index(x) + 1) + '</a>' for x in xs)}</td></tr>" for src, xs in rules.items())
    nums = sorted({int(n) for s in rules for n in re.findall(r"Rules? (\d+)", s)})
    body = f"""<p class="lead">{len(vs)} questions on {about}. Pick your answer before you open each one. Every answer comes with the rule it rests on and a short animated video that acts it out.</p>
<h2>The {low} questions</h2>
{"".join(cards)}
{f'<h2>The rules this quiz covers</h2><div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Source</th><th>In short</th><th>Question</th></tr></thead><tbody>{rule_rows}</tbody></table></div><p>Read each rule in full in <a href="https://www.gov.uk/guidance/the-highway-code" rel="noopener">the Highway Code on GOV.UK</a>. The wording there is the one that counts.</p>' if rule_rows else ''}
<h2>How to use this quiz</h2>
<p>Getting one wrong here costs nothing, which is the point. Note the ones you missed, watch the video for each, then bring them to your next lesson so your instructor can set up the same situation on a real road. Your instructor marks each skill in your free DriveSQ Student Portal as you go.</p>
<h2>More quizzes</h2>
<div class="hero__badges">{"".join(f'<a class="chip" href="{os.path.basename(path_of(t))}">{t} ({n})</a>' for t, n in others if t != tag)}</div>
<p class="mt-2"><a href="../theory-quiz.html">Theory test practice quiz</a> · <a href="../videos.html">All driving videos →</a></p>"""
    faqs = [(v["lines"][1] if len(v["lines"][1]) > 14 else f"{tag}: {v['lines'][1]}", f"{v['options'][v['answer']]}. {' '.join(v['lines'][3:])}" + (f" ({v['rule_src']}.)" if v["rule_src"] else "")) for v in vs[:4]]
    stats = [(str(len(vs)), "questions"), (str(len(nums)) if nums else str(len(rules)), "Highway Code rules cited" if nums else "sources cited"), ("30 s", "video for each answer"), ("£35", "per hour for lessons")]
    keys = [f"{len(vs)} {low} questions with answers.", "Each answer cites its source."] + ([f"Covers Highway Code rules {', '.join(map(str, nums[:8]))}."] if nums else []) + ["A 30-second video acts out every answer."]
    desc = f"{tag} quiz for learner drivers: {len(vs)} questions with answers, the rule behind each one and a 30-second video. Free, no sign-up."
    return path, shell(path, f"{tag} Quiz: {len(vs)} Questions With Answers", "Driving quiz", [("Driving quizzes", "driving-quiz.html"), (tag, path)],
                       f"{tag}: {len(vs)} questions to test yourself on.", desc, stats, keys, body, faqs, SRC,
                       [("videos.html", "Videos", "Driving videos", "Every animated video, by topic."),
                        ("theory-quiz.html", "Tool", "Theory test quiz", "Practice questions with instant marking."),
                        ("knowledge/how-many-driving-lessons-do-i-need.html", "Guide", "How many lessons do I need?", "What the research found and what it costs.")],
                       side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="videos.html", side_html=SIDE)


def hub(topics):
    total = sum(len(v) for v in topics.values())
    rows = "".join(f"<tr><td><b><a href=\"{path_of(t)}\">{t}</a></b></td><td>{len(vs)}</td><td>{vs[0]['lines'][1]}</td></tr>" for t, vs in sorted(topics.items(), key=lambda x: -len(x[1])))
    body = f"""<p class="lead">{total} questions in {len(topics)} topics, taken from our animated driving videos. Each one gives you a real situation, three choices, the answer and the rule behind it.</p>
<h2>Choose a topic</h2>
<div style="overflow-x:auto" data-reveal="up"><table class="table"><thead><tr><th>Topic</th><th>Questions</th><th>Sample question</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Why situations, not facts</h2>
<p>The theory test checks what you know. The practical test checks what you do when a bus signals, a light changes or a cyclist appears on your left. These quizzes sit between the two: each question is a moment you will meet on a lesson, with the choice you have to make in it.</p>
<p><a href="theory-quiz.html">Theory test practice quiz</a> · <a href="videos.html">All driving videos →</a></p>"""
    faqs = [("Are these the official theory test questions?", "No. They are our own questions about real driving situations, each with its source. For practice in the theory test format, use the theory test quiz on this site and the official DVSA materials."),
            ("Is the quiz free?", "Yes. Every quiz and video on this site is free and needs no sign-up.")]
    return "driving-quiz.html", shell("driving-quiz.html", "Driving Quizzes by Topic: Questions With Answers", "Driving quiz", [("Driving quizzes", "driving-quiz.html")],
                                      "Driving quizzes: real situations, three choices, one rule.", f"{total} driving questions in {len(topics)} topics, each with the answer, the rule behind it and a 30-second video. Free for learner drivers.",
                                      [(str(total), "questions"), (str(len(topics)), "topics"), ("30 s", "video for each answer"), ("Free", "no sign-up")],
                                      [f"{total} questions across {len(topics)} topics.", "Every answer cites its source.", "A short video acts out each answer."], body, faqs, SRC,
                                      [("videos.html", "Videos", "Driving videos", "Every animated video, by topic."), ("theory-quiz.html", "Tool", "Theory test quiz", "Practice questions with instant marking."),
                                       ("postcode-checker.html", "Tool", "Postcode checker", "Check your full postcode for offers.")],
                                      side_title="Lessons near you", booking_heading="Book a lesson in 60 seconds", active="videos.html", side_html=SIDE)


def all_pages():
    topics = _topics()
    others = sorted(((t, len(v)) for t, v in topics.items()), key=lambda x: -x[1])
    out = dict(topic_page(t, vs, others) for t, vs in topics.items())
    out.update([hub(topics)])
    return out
