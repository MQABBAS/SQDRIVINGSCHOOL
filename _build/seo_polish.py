"""Search tidy-up that runs over the finished pages (safe to run again and again).

It only touches the <title>, the meta description, breadcrumb data in the <head> and one broken link.
It never touches the Google tag, the booking forms, scripts, styles or anything a visitor sees on the page.

Run from the repo root after any page generation:   python3 -B _build/seo_polish.py          (add --check to only report)
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://sqdrivingschool.com/"
CHECK = "--check" in sys.argv
TITLE_MAX, DESC_MAX, DESC_KEEP = 62, 160, 110
SECTIONS = {"areas": ("Areas", "areas.html"), "services": ("Services", "services.html"), "guides": ("Guides", "guides.html")}
T_RE = re.compile(r"<title>(.*?)</title>", re.S)
D_RE = re.compile(r'(<meta\s+name="description"\s+content=")(.*?)(")', re.S)
GUIDE_TAIL = " A free learner driver guide from SQ Driving School, Greater Manchester."
ROAD_TAIL = " in Greater Manchester, and how SQ Driving School instructors teach it on lessons. Driving lessons from £35 an hour."


def short_title(t):
    """Drop the brand and filler segments from the end until the title fits. The first segment is never changed."""
    parts = t.split(" | ")
    while len(" | ".join(parts)) > TITLE_MAX and len(parts) > 1:
        parts.pop()
    return " | ".join(parts)


def short_desc(d):
    """Drop whole sentences until it fits, keeping the opening sentence and any sentence with a price.
    Left alone if that would leave too little."""
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z£0-9])", d)
    while len(" ".join(parts)) > DESC_MAX and len(parts) > 1:
        plain = [i for i in range(1, len(parts)) if "£" not in parts[i]]
        parts.pop(plain[-1] if plain else -1)
    cut = " ".join(parts)
    return cut if DESC_KEEP <= len(cut) <= DESC_MAX else d


def crumbs(rel, title):
    name = title.split(" | ")[0].strip()
    items = [("Home", SITE)]
    folder = os.path.dirname(rel)
    if folder in SECTIONS:
        items.append((SECTIONS[folder][0], SITE + SECTIONS[folder][1]))
    items.append((name, SITE + rel))
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>\n"


def main():
    done = {"titles": 0, "descriptions shortened": 0, "descriptions filled out": 0, "breadcrumbs": 0, "links": 0}
    for folder, _, names in os.walk(ROOT):
        inside = os.path.relpath(folder, ROOT)
        if inside != "." and inside.split(os.sep)[0].startswith((".", "_", "node_modules")):
            continue
        for n in sorted(names):
            if not n.endswith(".html"):
                continue
            path = os.path.join(folder, n)
            rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
            old = s = open(path, encoding="utf-8").read()
            if re.search(r'name="robots"[^>]+noindex', s) or rel == "index.html":
                continue
            t = T_RE.search(s)
            d = D_RE.search(s)
            if not t or not d:
                continue
            title = t.group(1)
            if len(title) > TITLE_MAX and short_title(title) != title:
                title = short_title(title)
                s = s[: t.start(1)] + title + s[t.end(1):]
                done["titles"] += 1
                d = D_RE.search(s)
            desc = d.group(2)
            new = desc
            if len(desc) > DESC_MAX:
                new = short_desc(desc)
                done["descriptions shortened"] += new != desc
            elif len(desc) < 70 and rel.startswith("roads/") and desc.endswith(", how we teach it."):
                new = desc[: -len(", how we teach it.")] + ROAD_TAIL
                done["descriptions filled out"] += 1
            elif len(desc) < 70 and rel.startswith("guides/"):
                new = desc + GUIDE_TAIL
                done["descriptions filled out"] += 1
            if len(new) > DESC_MAX:
                new = short_desc(new)
            if new != desc:
                s = s[: d.start(2)] + new + s[d.end(2):]
            if "BreadcrumbList" not in s and "</head>" in s and rel not in ("404.html",):
                s = s.replace("</head>", crumbs(rel, title) + "</head>", 1)
                done["breadcrumbs"] += 1
            if rel == "research.html" and 'href="become-a-driving-instructor-manchester.html"' in s:
                s = s.replace('href="become-a-driving-instructor-manchester.html"', 'href="research/become-a-driving-instructor-manchester.html"')
                done["links"] += 1
            if s != old and not CHECK:
                open(path, "w", encoding="utf-8").write(s)
    print(("would change: " if CHECK else "changed: ") + ", ".join(f"{k} {v}" for k, v in done.items()))


if __name__ == "__main__":
    main()
