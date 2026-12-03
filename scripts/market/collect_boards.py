"""
collect_boards.py — job posts from remote boards, startup directories, a tech hiring platform and HN.

Sources (all public, no login):
  remote_board:          RemoteOK, Remotive, Himalayas (search API), Jobicy, Arbeitnow, Working Nomads,
                         We Work Remotely (RSS)
  startup_directory:     Y Combinator "Work at a Startup" (company job pages on ycombinator.com)
  tech_hiring_platform:  Instahyre (India; skill-filtered search API)
  community:             Hacker News "Ask HN: Who is hiring?" threads, last 6 months (Algolia API)

Run: python3 scripts/market/collect_boards.py [source ...]   (no args = all)
"""
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import get, job, save  # noqa: E402

AI_QUERIES = ["ai engineer", "machine learning engineer", "llm", "generative ai", "applied ai",
              "forward deployed engineer", "solutions engineer", "founding engineer", "ai agent",
              "member of technical staff", "deployment engineer", "nlp engineer", "ai solutions"]


def remoteok():
    rows, seen = [], set()
    for tag in ["", "ai", "machine-learning", "llm", "python", "engineer", "dev", "backend", "full-stack"]:
        data = get(f"https://remoteok.com/api{'?tag=' + tag if tag else ''}") or []
        for j in data[1:] if isinstance(data, list) else []:
            if j.get("id") in seen:
                continue
            seen.add(j.get("id"))
            pay = f"USD {j.get('salary_min')}-{j.get('salary_max')}" if j.get("salary_max") else ""
            rows.append(job("remoteok", "remote_board", j.get("company"), j.get("position"), j.get("location", ""),
                            j.get("url"), j.get("date", ""), j.get("description", ""), pay, remote=True,
                            tags=j.get("tags", [])))
    return rows


def remotive():
    rows, seen = [], set()
    for q in AI_QUERIES + ["software engineer", "python"]:
        data = get(f"https://remotive.com/api/remote-jobs?search={q.replace(' ', '%20')}") or {}
        for j in data.get("jobs", []):
            if j["id"] in seen:
                continue
            seen.add(j["id"])
            rows.append(job("remotive", "remote_board", j.get("company_name"), j.get("title"),
                            j.get("candidate_required_location", ""), j.get("url"), j.get("publication_date", ""),
                            j.get("description", ""), j.get("salary", ""), remote=True, tags=j.get("tags", [])))
    return rows


def himalayas():
    rows, seen = [], set()
    for q in AI_QUERIES:
        for offset in range(0, 1000, 20):
            data = get(f"https://himalayas.app/jobs/api/search?q={q.replace(' ', '%20')}&limit=20&offset={offset}") or {}
            jobs = data.get("jobs") or []
            for j in jobs:
                if j.get("guid") in seen:
                    continue
                seen.add(j.get("guid"))
                pay = f"{j.get('currency','')} {j.get('minSalary')}-{j.get('maxSalary')} {j.get('salaryPeriod','')}" if j.get("maxSalary") else ""
                posted = datetime.fromtimestamp(j["pubDate"], timezone.utc).date().isoformat() if isinstance(j.get("pubDate"), int) else ""
                rows.append(job("himalayas", "remote_board", j.get("companyName"), j.get("title"),
                                ", ".join(j.get("locationRestrictions") or []) or "Anywhere", j.get("applicationLink"),
                                posted, j.get("description", ""), pay, experience=j.get("seniority", ""), remote=True))
            if len(jobs) < 20:
                break
    return rows


def jobicy():
    rows = []
    data = get("https://jobicy.com/api/v2/remote-jobs?count=100") or {}
    seen = set()
    for tag in ["", "ai", "machine-learning", "python", "engineer", "llm"]:
        data = get(f"https://jobicy.com/api/v2/remote-jobs?count=100{'&tag=' + tag if tag else ''}") or {}
        for j in data.get("jobs", []):
            if j["id"] in seen:
                continue
            seen.add(j["id"])
            pay = f"{j.get('salaryCurrency','')} {j.get('salaryMin')}-{j.get('salaryMax')} {j.get('salaryPeriod','')}" if j.get("salaryMax") else ""
            rows.append(job("jobicy", "remote_board", j.get("companyName"), j.get("jobTitle"), j.get("jobGeo", ""),
                            j.get("url"), j.get("pubDate", ""), j.get("jobDescription", ""), pay,
                            experience=j.get("jobLevel", ""), remote=True))
    return rows


def arbeitnow():
    rows = []
    for page in range(1, 21):
        data = get(f"https://www.arbeitnow.com/api/job-board-api?page={page}") or {}
        for j in data.get("data", []):
            posted = datetime.fromtimestamp(j["created_at"], timezone.utc).date().isoformat() if j.get("created_at") else ""
            rows.append(job("arbeitnow", "remote_board", j.get("company_name"), j.get("title"), j.get("location", ""),
                            j.get("url"), posted, j.get("description", ""), remote=j.get("remote"), tags=j.get("tags", [])))
        if not data.get("links", {}).get("next"):
            break
    return rows


def workingnomads():
    data = get("https://www.workingnomads.com/api/exposed_jobs/") or []
    return [job("workingnomads", "remote_board", j.get("company_name"), j.get("title"), j.get("location", ""),
                j.get("url"), j.get("pub_date", ""), j.get("description", ""), remote=True) for j in data]


def weworkremotely():
    rows = []
    for cat in ["remote-programming-jobs", "remote-full-stack-programming-jobs", "remote-back-end-programming-jobs",
                "remote-devops-sysadmin-jobs", "remote-customer-support-jobs", "remote-sales-and-marketing-jobs"]:
        text = get(f"https://weworkremotely.com/categories/{cat}.rss", as_json=False) or ""
        try:
            root = ET.fromstring(text)
        except ET.ParseError:
            continue
        for item in root.iter("item"):
            title = item.findtext("title") or ""
            company, _, role = title.partition(": ")
            rows.append(job("weworkremotely", "remote_board", company, role or title, item.findtext("region") or "",
                            item.findtext("link"), item.findtext("pubDate") or "", item.findtext("description") or "",
                            remote=True))
    for r in rows:  # RSS dates look like "Wed, 02 Dec 2026 10:00:00 +0000"
        try:
            r["posted"] = datetime.strptime(r["posted"][:16], "%a, %d %b %Y").date().isoformat()
        except ValueError:
            r["posted"] = ""
    return rows


def yc_company_jobs(slug):
    page = get(f"https://www.ycombinator.com/companies/{slug}/jobs", as_json=False, retries=1) or ""
    match = re.search(r'data-page="([^"]+)"', page)
    if not match:
        return []
    props = json.loads(html.unescape(match.group(1))).get("props", {})
    company = props.get("company") or {}
    out = []
    for j in props.get("jobPostings") or []:
        out.append(job("yc_waas", "startup_directory", j.get("companyName") or company.get("name") or slug, j.get("title"),
                       j.get("location", ""), "https://www.ycombinator.com" + (j.get("url") or ""), "",
                       j.get("description", "") or "", j.get("salaryRange", ""), j.get("minExperience", ""),
                       remote="remote" in (j.get("location", "") or "").lower(),
                       tags=j.get("skills", []), visa=j.get("visa", ""), yc_role=j.get("roleSpecificType", "")))
    return out


def yc():
    companies = get("https://yc-oss.github.io/api/companies/all.json") or []
    slugs = [c["slug"] for c in companies if str(c.get("isHiring")) == "True"]
    rows = []
    with ThreadPoolExecutor(max_workers=16) as pool:
        for found in pool.map(yc_company_jobs, slugs):
            rows.extend(found)
    return rows


def instahyre():
    skills = ["machine learning", "artificial intelligence", "deep learning", "nlp", "llm", "generative ai",
              "langchain", "large language models", "rag", "prompt engineering", "pytorch", "tensorflow",
              "computer vision", "data science", "openai", "agentic ai", "ai agents", "mlops", "vector database",
              "fastapi", "python"]
    rows, seen = [], set()
    for skill in skills:
        for offset in range(0, 1500, 35):
            data = get(f"https://www.instahyre.com/api/v1/job_search?skills={skill.replace(' ', '%20')}&limit=35&offset={offset}") or {}
            objects = data.get("objects") or []
            for j in objects:
                if j["id"] in seen:
                    continue
                seen.add(j["id"])
                rows.append(job("instahyre", "tech_hiring_platform", (j.get("employer") or {}).get("company_name"),
                                j.get("title"), j.get("locations", ""), j.get("public_url"), "", "",
                                tags=j.get("keywords", []), remote="remote" in (j.get("locations") or "").lower(),
                                company_size=(j.get("employer") or {}).get("employee_count")))
            if len(objects) < 35:
                break
    return rows


def hn():
    stories = get("https://hn.algolia.com/api/v1/search_by_date?tags=story,author_whoishiring&hitsPerPage=40") or {}
    threads = [h for h in stories.get("hits", []) if h["title"].startswith("Ask HN: Who is hiring?")][:6]
    rows = []
    for t in threads:
        item = get(f"https://hn.algolia.com/api/v1/items/{t['objectID']}", timeout=60) or {}
        for c in item.get("children") or []:
            text = c.get("text") or ""
            if not text or c.get("author") is None:
                continue
            plain = html.unescape(re.sub(r"<[^>]+>", "\n", text))
            first = plain.strip().split("\n")[0]
            parts = [p.strip() for p in first.split("|")]
            rows.append(job("hn_whoishiring", "community", parts[0] if parts else "", " | ".join(parts[1:3]) if len(parts) > 1 else first[:120],
                            " | ".join(parts[2:5]) if len(parts) > 2 else "",
                            f"https://news.ycombinator.com/item?id={c['id']}", (c.get("created_at") or "")[:10], plain,
                            remote=bool(re.search(r"\bremote\b", first, re.I)), thread=t["title"]))
    return rows


SOURCES = {"remoteok": remoteok, "remotive": remotive, "himalayas": himalayas, "jobicy": jobicy,
           "arbeitnow": arbeitnow, "workingnomads": workingnomads, "weworkremotely": weworkremotely,
           "yc_waas": yc, "instahyre": instahyre, "hn_whoishiring": hn}

if __name__ == "__main__":
    wanted = sys.argv[1:] or list(SOURCES)
    for name in wanted:
        try:
            save(name, SOURCES[name]())
        except Exception as error:
            print(f"{name}: FAILED {error!r}")
