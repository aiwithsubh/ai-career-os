"""
verify_resources.py — check every learning resource link and write roadmap-site/data/resources.json

YouTube: uses the public oEmbed endpoint (returns title + channel only if the video exists and is public),
         then reads the video length from the watch page.
Other links: downloads the page; reading time = words / 200 per minute.
Dead or private links are DROPPED and listed at the end (Python 3.9's urllib doesn't follow HTTP 308,
so use each link's final URL).

Run:  python3 scripts/verify_resources.py
"""
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from resource_candidates import CANDIDATES, COURSE_LENGTH, PLANNED_MINUTES  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "roadmap-site" / "data" / "resources.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (resource link checker)"}


def fetch(url, timeout=25):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.status, response.read().decode("utf-8", errors="ignore")


def minutes_label(seconds):
    minutes = round(seconds / 60)
    return f"{minutes // 60}h {minutes % 60}m" if minutes >= 60 else f"{minutes} min"


def to_minutes(duration):
    """'1h 8m' -> 68, '45 min' -> 45, '~8 min read' -> 8, 'self-paced course, 1h 40m' -> 100."""
    hours = re.search(r"(\d+)h", duration)
    minutes = re.search(r"(\d+) ?m", duration)
    if not hours and not minutes:
        return None
    return (int(hours.group(1)) * 60 if hours else 0) + (int(minutes.group(1)) if minutes else 0)


def add_plan(item):
    """How many minutes to spend on this resource today (the whole thing unless PLANNED_MINUTES says less)."""
    if item["url"] in PLANNED_MINUTES:
        item["plan_minutes"], item["plan_note"] = PLANNED_MINUTES[item["url"]]
    else:
        item["plan_minutes"] = to_minutes(item["duration"])


def check(candidate):
    day, url, why, outcome = candidate
    item = {"day": day, "url": url, "why": why, "after_this_you_can": outcome}
    try:
        if "youtube.com/watch" in url:
            oembed = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url, safe="")
            _, body = fetch(oembed)
            meta = json.loads(body)
            item.update(type="video", title=html.unescape(meta["title"]), channel=meta["author_name"])
            _, page = fetch(url)
            match = re.search(r'"lengthSeconds":"(\d+)"', page)
            item["duration"] = minutes_label(int(match.group(1))) if match else "UNVERIFIED"
        else:
            status, page = fetch(url)
            title = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
            text = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)
            words = len(text.split())
            host = urllib.parse.urlparse(url).netloc.replace("www.", "")
            is_course = "deeplearning.ai/courses" in url or "prompt-eng-interactive-tutorial" in url  # multi-lesson courses
            item.update(type="course" if is_course else "article",
                        title=html.unescape(re.sub(r"\s+", " ", title.group(1)).strip()) if title else url,
                        channel=host,
                        duration=(f"self-paced course, {COURSE_LENGTH[url]}" if url in COURSE_LENGTH
                                  else "self-paced course" if is_course else f"~{max(3, round(words / 200))} min read"),
                        http_status=status)
        add_plan(item)
        item["verified_on"] = date.today().isoformat()
        item["ok"] = True
    except Exception as error:  # noqa: BLE001 — we want to report any failure
        item["ok"] = False
        item["error"] = str(error)[:120]
    return item


def main():
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(check, CANDIDATES))
    good = [r for r in results if r["ok"]]
    bad = [r for r in results if not r["ok"]]
    good.sort(key=lambda item: item["day"])  # strict order by day; stable, so order within a day is kept
    for order, item in enumerate(good, 1):
        item["id"] = f"R{order:03d}"
        item["order"] = order
        item.pop("ok")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(good, indent=1, ensure_ascii=False))
    for item in good:
        print(f"{item['id']} D{item['day']:02d} {item['duration']:>18s} | {item['channel'][:22]:22s} | {item['title'][:70]}")
    print(f"\nVerified {len(good)} / {len(results)}. Dropped {len(bad)}:")
    for item in bad:
        print("  DROPPED", item["day"], item["url"], item["error"])


if __name__ == "__main__":
    main()
