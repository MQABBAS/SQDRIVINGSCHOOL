"""Launch finished videos on the website.

    python3 -B _build/launch_video.py <slug> [<slug> ...]

Order of work for a new video:
  1. Make it in the video engine (drivesq-website/tools/video-engine) using the slug from _build/data/video_plan.json.
  2. Upload it to SQ Studio with the engine's upload.js. That puts the file in SQ Studio's storage and its queue.
  3. Run this script. It reads the engine's script for the words spoken, takes a thumbnail from the uploaded file,
     adds the video to _build/data/videos.json, rebuilds its page and the videos hub (the "coming soon" card for
     that slug disappears by itself), and updates the videos sitemap.
  4. Commit and push.
Nothing is published for a slug whose file is not yet in SQ Studio's storage.
"""
import json, os, re, subprocess, sys, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ENGINE = os.environ.get("VIDEO_ENGINE", os.path.join(os.path.dirname(ROOT), "drivesq-website", "tools", "video-engine"))
DATA = os.path.join(HERE, "data", "videos.json")
FILES = "https://vwvbfqrlumvoabzkjxoa.supabase.co/storage/v1/object/public/sq-videos/library/"
FOOT = '<a href="https://www.drivesq.co.uk/dashboard.html">Instructor Portal</a>'
PULL = ' · <a href="https://pullaway.co.uk/">PullAway: driving lessons across Greater Manchester</a>'
clean = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)).replace("Drive S Q", "DriveSQ").strip()


def entry(slug):
    d = json.load(open(os.path.join(ENGINE, "scripts", slug + ".json")))
    url = FILES + slug + ".mp4"
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", url], capture_output=True, text=True, timeout=120).stdout.strip()
    if not dur:
        sys.exit(f"{slug}: the video file is not in SQ Studio's storage yet. Upload it with the engine's upload.js first.")
    jpg = os.path.join(ROOT, "assets", "video", slug + ".jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(round(float(dur) * 0.3, 1)), "-i", url, "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "5", "-y", jpg], timeout=180)
    q = d.get("quiz") or {}
    return dict(slug=slug, kind="quiz", title=clean(d["title"]), tag=d.get("tag", ""), caption="", lines=[clean(v[1]) for v in d["voiceover"] if "Book your lessons" not in v[1]],
                options=q.get("options"), answer=q.get("answer"), rule=clean(d["rule"]["title"]).capitalize() if d.get("rule") else "",
                rule_src=clean(d["rule"].get("sub", "")) if d.get("rule") else "", duration=round(float(dur)))


def main(slugs):
    vids = json.load(open(DATA))
    for s in slugs:
        vids = [v for v in vids if v["slug"] != s] + [entry(s)]
    json.dump(vids, open(DATA, "w"), indent=1, ensure_ascii=False)
    tmp = tempfile.mkdtemp(prefix="sqbuild-")
    subprocess.run([sys.executable, "-B", os.path.join(HERE, "build.py"), tmp], check=True, stdout=subprocess.DEVNULL)
    fix = lambda h: h.replace(FOOT, FOOT + PULL) if "pullaway.co.uk" not in h else h
    for rel in [f"videos/{s}.html" for s in slugs] + ["videos.html"]:
        open(os.path.join(ROOT, rel), "w").write(fix(open(os.path.join(tmp, rel)).read()))
    shutil.copy(os.path.join(tmp, "sitemap-videos.xml"), os.path.join(ROOT, "sitemap-videos.xml"))
    shutil.rmtree(tmp)
    subprocess.run([sys.executable, "-B", os.path.join(HERE, "seo_polish.py")], check=True)
    print("launched:", ", ".join(slugs), "— now commit and push.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
