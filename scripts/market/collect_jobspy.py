"""
collect_jobspy.py — job-board posts via the open-source JobSpy library (https://github.com/speedyapply/JobSpy).

Boards: Indeed (India + US), Naukri, Glassdoor, Google Jobs. (LinkedIn is not scraped; LinkedIn data comes from the user's own LinkedIn connector.)
Searches: our target role titles x (Bengaluru, India, Remote / United States).

Run (JobSpy is installed on the fly, nothing added to the project):
  uv run --with python-jobspy python scripts/market/collect_jobspy.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import job, save  # noqa: E402

from jobspy import scrape_jobs  # noqa: E402

TERMS = ["AI Engineer", "Applied AI Engineer", "GenAI Engineer", "LLM Engineer", "Machine Learning Engineer",
         "Forward Deployed Engineer", "AI Solutions Engineer", "Solutions Engineer AI", "Founding Engineer AI",
         "Member of Technical Staff AI", "Agentic AI Engineer", "AI Deployment Engineer", "NLP Engineer"]

PLANS = [  # (site, location, extra kwargs)
    ("naukri", "Bengaluru", {}),
    ("naukri", "India", {}),
    ("indeed", "Bengaluru, Karnataka", {"country_indeed": "India"}),
    ("indeed", "India", {"country_indeed": "India"}),
    ("indeed", "Remote", {"country_indeed": "USA", "is_remote": True}),
    ("glassdoor", "Bengaluru", {"country_indeed": "India"}),
    ("google", "Bengaluru", {}),
]


def text(value):
    return "" if value is None or str(value) == "nan" else str(value)


def main():
    by_site = {}
    for site, location, extra in PLANS:
        for term in TERMS:
            kwargs = dict(site_name=[site], search_term=term, location=location, results_wanted=60,
                          hours_old=24 * 45, description_format="markdown", verbose=0, **extra)
            if site == "google":
                kwargs["google_search_term"] = f"{term} jobs near Bengaluru since last month"
            try:
                frame = scrape_jobs(**kwargs)
            except Exception as error:
                print(f"{site:9s} {location:28s} {term:30s} FAILED {str(error)[:80]}", flush=True)
                continue
            rows = by_site.setdefault(site, [])
            for r in frame.to_dict("records"):
                pay = ""
                if text(r.get("min_amount")) or text(r.get("max_amount")):
                    pay = f"{text(r.get('currency'))} {text(r.get('min_amount'))}-{text(r.get('max_amount'))} {text(r.get('interval'))}"
                rows.append(job(site, "job_board", text(r.get("company")), text(r.get("title")), text(r.get("location")),
                                text(r.get("job_url")), text(r.get("date_posted")), text(r.get("description")), pay,
                                text(r.get("job_level")) or text(r.get("experience_range")),
                                remote=bool(r.get("is_remote")) if text(r.get("is_remote")) else None,
                                tags=text(r.get("skills")), query=f"{term} @ {location}"))
            print(f"{site:9s} {location:28s} {term:30s} {len(frame):4d}", flush=True)
            time.sleep(2)
    for site, rows in by_site.items():
        save(site, rows)


if __name__ == "__main__":
    main()
