"""
fetch_india_jds.py — add India (Bengaluru) and remote-India postings using JobSpy.

JobSpy is an open-source scraper for LinkedIn / Indeed / Naukri / Google Jobs.
We run it with uv so nothing is installed globally:

    uv run --with python-jobspy python scripts/fetch_india_jds.py

Output: research/jds/raw_india_jobs.json (same shape as raw_jobs.json "jobs").
"""

import json
from datetime import date
from pathlib import Path

from jobspy import scrape_jobs

OUT_FILE = Path(__file__).resolve().parent.parent / "research" / "jds" / "raw_india_jobs.json"

SEARCH_TERMS = [
    "AI Engineer",
    "Applied AI Engineer",
    "Forward Deployed Engineer",
    "LLM Engineer",
    "Generative AI Engineer",
    "AI Solutions Engineer",
    "Founding Engineer AI",
    "Member of Technical Staff",
]


def safe_text(value):
    """Turn NaN / None into an empty string."""
    if value is None:
        return ""
    text = str(value)
    return "" if text.lower() == "nan" else text


def main():
    jobs = []
    for term in SEARCH_TERMS:
        for site in ["linkedin", "indeed", "naukri"]:
            try:
                frame = scrape_jobs(
                    site_name=[site],
                    search_term=term,
                    location="Bengaluru, Karnataka, India",
                    country_indeed="india",
                    results_wanted=40,
                    hours_old=24 * 30,          # posted in the last 30 days
                    linkedin_fetch_description=True,
                    description_format="markdown",
                    verbose=0,
                )
            except Exception as error:
                print(f"{site:9s} {term:28s} ERROR {error}")
                continue
            print(f"{site:9s} {term:28s} {len(frame)} rows")
            for _, row in frame.iterrows():
                pay = ""
                if safe_text(row.get("min_amount")):
                    pay = f"{safe_text(row.get('currency'))} {safe_text(row.get('min_amount'))}-{safe_text(row.get('max_amount'))} {safe_text(row.get('interval'))}"
                jobs.append({
                    "ats": site,
                    "slug": site,
                    "company": safe_text(row.get("company")),
                    "title": safe_text(row.get("title")),
                    "location": safe_text(row.get("location")) + (" | Remote" if row.get("is_remote") is True else ""),
                    "url": safe_text(row.get("job_url")),
                    "updated": safe_text(row.get("date_posted")),
                    "pay": pay,
                    "text": safe_text(row.get("description")),
                    "experience_range": safe_text(row.get("experience_range")),
                    "date_fetched": date.today().isoformat(),
                })
    OUT_FILE.write_text(json.dumps(jobs, indent=1))
    print(f"Saved {len(jobs)} rows -> {OUT_FILE}")


if __name__ == "__main__":
    main()
