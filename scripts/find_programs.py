"""
find_programs.py — scan EVERY job title on the boards we found for early-career tracks
(new grad, residency, fellowship, apprenticeship, early career, university).
Output: research/programs_raw.json
Run: python3 scripts/find_programs.py
"""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import fetch_jds  # reuse the board fetchers from fetch_jds.py

ROOT = Path(__file__).resolve().parent.parent
PROGRAM_RE = re.compile(r"new grad|graduate|residen(cy|t)|fellow(ship)?|apprentice|early[- ]career|university|campus|\bjunior\b|associate .*engineer", re.I)


def scan(board):
    fetcher = {"greenhouse": fetch_jds.try_greenhouse, "lever": fetch_jds.try_lever, "ashby": fetch_jds.try_ashby}[board["ats"]]
    hits = []
    for job in fetcher(board["slug"]):
        if PROGRAM_RE.search(job["title"]):
            hits.append({k: job[k] for k in ("slug", "title", "location", "url", "pay")})
    return hits


boards = json.loads((ROOT / "research/jds/raw_jobs.json").read_text())["boards"]
results = []
with ThreadPoolExecutor(max_workers=12) as pool:
    for hits in pool.map(scan, boards):
        results.extend(hits)
(ROOT / "research/programs_raw.json").write_text(json.dumps(results, indent=1))
for r in results:
    print(f"{r['slug']:12s} | {r['title'][:75]:75s} | {r['location'][:45]}")
print(len(results), "early-career titles found")
