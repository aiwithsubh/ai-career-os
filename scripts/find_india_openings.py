"""
find_india_openings.py — list every CURRENT opening in Bengaluru / India / remote-open-to-India
on the boards we found, for engineering, solutions and customer-facing technical titles.
This is how strategy/target-companies.csv is verified as "currently hiring".
Output: strategy/india_openings.csv
Run: cd scripts && python3 find_india_openings.py
"""
import csv
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
import json

import fetch_jds

ROOT = Path(__file__).resolve().parent.parent
LOC_RE = re.compile(r"bengaluru|bangalore|india|\bblr\b|remote.*(apac|apj|asia|global|anywhere|worldwide)|(apac|apj|global|anywhere|worldwide).*remote", re.I)
TITLE_RE = re.compile(r"engineer|developer|solutions?|deploy|technical|support|customer success|implementation|consultant|member of technical staff|applied ai|ai ", re.I)
DROP_RE = re.compile(r"\b(director|head of|vp|vice president|principal|staff|manager|lead)\b", re.I)


def scan(board):
    fetcher = {"greenhouse": fetch_jds.try_greenhouse, "lever": fetch_jds.try_lever, "ashby": fetch_jds.try_ashby}[board["ats"]]
    out = []
    for job in fetcher(board["slug"]):
        if LOC_RE.search(job["location"]) and TITLE_RE.search(job["title"]) and not DROP_RE.search(job["title"]):
            out.append({"slug": board["slug"], "title": job["title"].strip(), "location": job["location"][:80], "url": job["url"]})
    return out


boards = json.loads((ROOT / "research/jds/raw_jobs.json").read_text())["boards"]
rows = []
with ThreadPoolExecutor(max_workers=12) as pool:
    for found in pool.map(scan, boards):
        rows.extend(found)
today = date.today().isoformat()
with open(ROOT / "strategy/india_openings.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["slug", "title", "location", "url", "verified_open_on"])
    w.writeheader()
    for r in rows:
        r["verified_open_on"] = today
        w.writerow(r)
from collections import Counter
c = Counter(r["slug"] for r in rows)
print(len(rows), "openings at", len(c), "companies")
for slug, n in c.most_common():
    titles = [r["title"] for r in rows if r["slug"] == slug][:4]
    print(f"{slug:15s} {n:3d}  {' | '.join(titles)[:150]}")
