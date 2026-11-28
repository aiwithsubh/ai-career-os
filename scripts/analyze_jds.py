"""
analyze_jds.py — turn raw_jobs.json into:
  research/jds/jds.csv              one row per unique posting
  research/jds/skill-frequency.csv  skill counts (overall + per role type, must vs nice)
  research/jds/summary.json         headline numbers used in jd-analysis.md

Run:  python3 scripts/analyze_jds.py
"""

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JD_DIR = ROOT / "research" / "jds"

# Some board slugs belong to a different company than the slug suggests (checked by hand).
COMPANY_NAMES = {
    "cursor": "SpaceX", "magic": "Loyalist", "neon": "Neon (payments)", "gleanwork": "Glean",
    "claylabs": "Clay", "gigaml": "Giga", "scaleai": "Scale AI", "arizeai": "Arize AI",
    "togetherai": "Together AI", "snorkelai": "Snorkel AI", "observeai": "Observe.AI",
    "youcom": "You.com", "humeai": "Hume AI", "relevanceai": "Relevance AI", "elevenlabs": "ElevenLabs",
    "assemblyai": "AssemblyAI", "llamaindex": "LlamaIndex", "openai": "OpenAI", "xai": "xAI",
    "truefoundry": "TrueFoundry", "coreweave": "CoreWeave", "mongodb": "MongoDB", "uipath": "UiPath",
    "heygen": "HeyGen", "planetscale": "PlanetScale", "stackblitz": "StackBlitz", "pathai": "PathAI",
    "coderabbit": "CodeRabbit", "posthog": "PostHog",
}

# Titles that are not engineering even though they matched (e.g. "Forward Deployed Strategist").
NON_ENGINEERING_RE = re.compile(r"strategist|operations|program|product manager|analyst\b|architect, sales")

# ---------- Role type ----------
def role_type(title):
    t = title.lower()
    if re.search(r"forward[- ]deployed", t):
        return "Forward Deployed Engineer"
    if re.search(r"member of (the )?technical staff", t):
        return "Member of Technical Staff"
    if re.search(r"founding", t):
        return "Founding Engineer (AI)"
    if re.search(r"\bllm\b|genai|gen ai|generative ai", t):
        return "LLM / GenAI Engineer"
    if re.search(r"applied ai|applied (ml|machine learning)|\bai engineer|ai/ml engineer|agent", t):
        return "AI / Applied AI Engineer"
    if re.search(r"solutions?|deployment|implementation", t):
        return "AI Solutions / Deployment Engineer"
    return "AI / Applied AI Engineer"


AI_WORDS_RE = re.compile(r"\b(llms?|genai|generative ai|ai agents?|agentic|rag|machine learning|ai)\b", re.I)


def is_relevant(job):
    """Generic Solutions/Deployment titles only count if the posting is clearly about AI."""
    title = job["title"].lower()
    if NON_ENGINEERING_RE.search(title):
        return False
    if role_type(job["title"]) == "AI Solutions / Deployment Engineer" and " ai" not in f" {title}":
        return len(AI_WORDS_RE.findall(job["text"])) >= 6
    return True


# ---------- Seniority & experience ----------
def seniority(title):
    # Remove "member of technical staff" first, otherwise the word "staff" looks like a seniority level.
    t = re.sub(r"member of (the )?technical staff", "mts", title.lower())
    if re.search(r"new grad|graduate|junior|entry|associate|early career|\bi\b$|\bl1\b|apprentice|resident|fellow", t):
        return "early-career"
    if re.search(r"senior|\bsr\.?\b|staff|principal|lead|\biii\b|\biv\b|distinguished", t):
        return "senior+"
    return "unspecified"


YEARS_RE = re.compile(
    r"(\d{1,2})\s*\+?\s*(?:-|–|to)?\s*(\d{1,2})?\s*\+?\s*(?:years|yrs)", re.I
)


def min_years(text):
    """Smallest 'N years' figure that appears near the word experience. None if not stated."""
    found = []
    for match in YEARS_RE.finditer(text):
        window = text[max(0, match.start() - 80): match.end() + 80].lower()
        if "experience" in window or "exp" in window:
            n = int(match.group(1))
            if n <= 15:
                found.append(n)
    return min(found) if found else None


EARLY_TEXT_RE = re.compile(
    r"new grad|recent grad|early[- ]career|entry[- ]level|0\s*[-–]\s*[12]\s*(years|yrs)|"
    r"no (prior )?experience (is )?required|university grad|class of 202", re.I)
SWITCHER_RE = re.compile(
    r"non[- ]traditional|career (change|switch)|bootcamp|self[- ]taught|equivalent practical experience|"
    r"or equivalent (work )?experience|don.t meet every|do not meet (all|every)|even if you don.t|"
    r"not required to have|unconventional background", re.I)


def accepts_early(title, text, yoe):
    """yes = clearly accepts 0-1 yrs / new grads; possible = 2 yrs or not stated (non-senior); no otherwise."""
    level = seniority(title)
    if level == "early-career" or EARLY_TEXT_RE.search(text):
        return "yes"
    if level == "senior+":
        return "no"
    if yoe is not None and yoe <= 1:
        return "yes"
    if yoe is None or yoe == 2:
        return "possible"
    return "no"


# ---------- Location ----------
def location_flags(location, text):
    loc = location.lower()
    india = bool(re.search(r"india|bengaluru|bangalore|hyderabad|pune|mumbai|gurgaon|gurugram|noida|chennai|delhi", loc))
    bengaluru = bool(re.search(r"bengaluru|bangalore", loc))
    remote = "remote" in loc
    return india, bengaluru, remote


def remote_open_to_india(location):
    """Remote AND the location string names India, APAC, Asia, Global or Anywhere."""
    loc = location.lower()
    return "remote" in loc and bool(re.search(r"india|apac|apj|asia|global|anywhere|worldwide", loc))


# ---------- Salary ----------
USD_RANGE_RE = re.compile(r"\$\s?(\d{2,3}(?:,\d{3})+|\d{2,3}k)\s*(?:-|–|to)\s*\$?\s?(\d{2,3}(?:,\d{3})+|\d{2,3}k)", re.I)
INR_RE = re.compile(r"(₹|\binr\b|\brs\.?)\s?\d[\d,.]*\s*(lpa|lakhs?|cr)?|\b\d+(\.\d+)?\s*(lpa|lakhs? per annum)", re.I)


def salary_text(job):
    if job.get("pay"):
        return job["pay"]
    m = USD_RANGE_RE.search(job["text"])
    if m:
        return f"USD {m.group(1)}-{m.group(2)} (from text)"
    m = INR_RE.search(job["text"])
    if m:
        return f"{m.group(0)} (from text)"
    return ""


# ---------- Skills ----------
# Each skill group: display name -> regex of synonyms. Grouping is the "normalisation".
SKILLS = {
    "Python": r"\bpython\b",
    "TypeScript/JavaScript": r"\btypescript\b|\bjavascript\b|\bnode(\.js|js)?\b",
    "SQL": r"\bsql\b|postgres|mysql",
    "Go/Rust/Java/C++ (systems lang)": r"\bgolang\b|\bgo\b(?= |,|/)|\brust\b|\bjava\b|c\+\+",
    "LLM APIs & prompting": r"\bllms?\b|large language model|prompt(ing| engineering)?\b|openai api|claude|gpt-?\d|gemini",
    "RAG / retrieval / search": r"\brag\b|retrieval|semantic search|embeddings?|vector (db|database|store|search)|pinecone|weaviate|qdrant|pgvector|chroma|elasticsearch|rerank",
    "AI agents / tool use / MCP": r"\bagents?\b|agentic|tool[- ]use|function calling|\bmcp\b|model context protocol|multi-agent",
    "LLM frameworks (LangChain/LlamaIndex/etc.)": r"langchain|langgraph|llamaindex|llama index|crewai|autogen|dspy|haystack|semantic kernel|pydantic ai|agents sdk",
    "Evals / testing of AI systems": r"\bevals?\b|evaluation|benchmark|llm[- ]as[- ]a[- ]judge|red[- ]team",
    "Observability / monitoring": r"observability|monitoring|tracing|telemetry|logging|datadog|grafana|prometheus|langsmith|langfuse",
    "Fine-tuning / training": r"fine[- ]?tun|\brlhf\b|\blora\b|post[- ]training|distillation|model training",
    "ML fundamentals / PyTorch": r"pytorch|tensorflow|scikit|machine learning|deep learning|\bml\b|neural network",
    "Model serving / inference": r"inference|model serving|vllm|triton|tensorrt|latency|throughput|gpu",
    "APIs / backend services": r"\bapis?\b|rest(ful)?\b|graphql|grpc|backend|microservices?|fastapi|flask|django|express",
    "Cloud (AWS/GCP/Azure)": r"\baws\b|amazon web services|\bgcp\b|google cloud|\bazure\b|bedrock|vertex ai|sagemaker",
    "Docker / Kubernetes": r"docker|kubernetes|\bk8s\b|container",
    "CI/CD / DevOps / IaC": r"ci/cd|\bci\b|continuous integration|github actions|terraform|devops|infrastructure as code",
    "Data pipelines / ETL": r"data pipeline|\betl\b|\belt\b|airflow|spark|kafka|dbt\b|data engineering|snowflake|databricks",
    "Frontend (React etc.)": r"\breact\b|next\.js|nextjs|frontend|front-end|\bvue\b|tailwind",
    "Distributed systems / scale": r"distributed systems?|scalab|high[- ]availability|large[- ]scale",
    "Security / privacy / compliance": r"security|privacy|\bpii\b|compliance|soc ?2|gdpr|hipaa|guardrail",
    "Enterprise integrations (CRM/SSO/etc.)": r"salesforce|servicenow|zendesk|hubspot|\bsso\b|\bsaml\b|integrations?\b|\berp\b|sap\b|workday",
    "Customer-facing / communication": r"customer[- ]facing|communicat|stakeholder|present(ing|ation)s?|client[- ]facing|work (directly )?with customers",
    "Product sense / ownership": r"product sense|product intuition|ownership|end[- ]to[- ]end|autonomy|ambiguity|bias (for|to) action",
    "Prototyping / shipping fast": r"prototyp|proof[- ]of[- ]concept|\bpoc\b|ship(ping)? quickly|fast[- ]paced|move fast|rapid(ly)?",
    "Travel / on-site with customers": r"\btravel\b|on[- ]site",
    "Startup experience": r"startup|early[- ]stage|founding|zero to one|0 ?(to|->|→) ?1",
    "CS degree / fundamentals": r"computer science|\bcs\b degree|bachelor|data structures|algorithms",
}
SKILL_RES = {name: re.compile(pattern, re.I) for name, pattern in SKILLS.items()}

NICE_SPLIT_RE = re.compile(
    r"(nice[- ]to[- ]haves?|preferred (qualifications|skills|experience)|bonus (points|if)|"
    r"you might also have|it.s a plus|pluses:|good to have|extra credit|would be a plus|"
    r"strong candidates may also|ways to stand out|what would make you stand out)", re.I)
BOILERPLATE_RE = re.compile(r"\n[^\n]{0,30}(benefits|perks|compensation|about us|equal opportunity|what we offer)[^\n]{0,40}\n", re.I)


QUALS_RE = re.compile(
    r"(what you.ll need|requirements|qualifications|you (should|might|will) have|what we.re looking for|"
    r"who you are|about you|you have|you bring|you may be a good fit|skills and experience)", re.I)


def split_required_nice(text):
    """Return (required_text, nice_text).

    required = the qualifications section (from a heading like "Requirements" up to "Nice to have").
               If there is no such heading we fall back to the whole body.
    nice     = everything after a "Nice to have / Preferred / Bonus" heading.
    Benefits / EEO boilerplate at the end is removed first.
    """
    cut = BOILERPLATE_RE.search(text)
    body = text[: cut.start()] if cut and cut.start() > len(text) * 0.3 else text
    nice_match = NICE_SPLIT_RE.search(body)
    nice_text = body[nice_match.start():] if nice_match else ""
    before_nice = body[: nice_match.start()] if nice_match else body
    quals_match = QUALS_RE.search(before_nice)
    required_text = before_nice[quals_match.start():] if quals_match else before_nice
    return required_text, nice_text


def skills_in(text):
    return [name for name, pattern in SKILL_RES.items() if pattern.search(text)]


# ---------- Main ----------
def load_jobs():
    data = json.loads((JD_DIR / "raw_jobs.json").read_text())
    jobs = data["jobs"]
    india_file = JD_DIR / "raw_india_jobs.json"
    if india_file.exists():
        jobs += json.loads(india_file.read_text())
    return jobs, data["boards"]


def main():
    jobs, boards = load_jobs()
    raw_count = len(jobs)

    # 1) Relevance filter
    jobs = [j for j in jobs if j["text"] and is_relevant(j)]
    relevant_count = len(jobs)

    # 2) De-duplicate cross-posts: same company + same title + same description start.
    unique = {}
    for job in jobs:
        company = COMPANY_NAMES.get(job["slug"], job["company"] if job["company"] != job["slug"] else job["slug"].title())
        job["company"] = company
        fingerprint = hashlib.md5(re.sub(r"\W+", "", job["text"][:1500].lower()).encode()).hexdigest()
        key = (company.lower(), re.sub(r"[^a-z]", "", job["title"].lower()), fingerprint)
        if key in unique:
            unique[key]["location"] += " / " + job["location"]
        else:
            unique[key] = job
    jobs = list(unique.values())

    rows = []
    must_counts = defaultdict(Counter)
    nice_counts = defaultdict(Counter)
    any_counts = defaultdict(Counter)
    role_totals = Counter()

    for job in jobs:
        rtype = role_type(job["title"])
        yoe = min_years(job["text"])
        required_text, nice_text = split_required_nice(job["text"])
        must = skills_in(required_text)
        nice = [s for s in skills_in(nice_text) if s not in must]
        india, bengaluru, remote = location_flags(job["location"], job["text"])
        early = accepts_early(job["title"], job["text"], yoe)
        switcher = "yes" if SWITCHER_RE.search(job["text"]) else "not stated"

        role_totals[rtype] += 1
        for group in (rtype, "ALL"):
            must_counts[group].update(must)
            nice_counts[group].update(nice)
            any_counts[group].update(set(must) | set(nice))

        rows.append({
            "company": job["company"],
            "role_title": job["title"].strip(),
            "role_type": rtype,
            "location_remote": job["location"][:200],
            "india": india, "bengaluru": bengaluru, "remote": remote,
            "remote_open_to_india": remote_open_to_india(job["location"]),
            "seniority_stated": seniority(job["title"]),
            "years_experience_min": "" if yoe is None else yoe,
            "salary_stated": salary_text(job),
            "posting_url": job["url"],
            "date_fetched": job.get("date_fetched", ""),
            "source": job["ats"],
            "required_skills": "; ".join(must),
            "nice_to_have_skills": "; ".join(nice),
            "accepts_0_1_yrs_or_new_grad": early,
            "career_switcher_language": switcher,
        })

    rows.sort(key=lambda r: (r["role_type"], r["company"].lower(), r["role_title"]))
    with open(JD_DIR / "jds.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # Skill frequency table
    groups = ["ALL"] + sorted(role_totals)
    with open(JD_DIR / "skill-frequency.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["group", "postings_in_group", "skill", "mentioned_pct", "required_pct", "nice_to_have_pct"])
        for group in groups:
            total = len(rows) if group == "ALL" else role_totals[group]
            for skill, count in any_counts[group].most_common():
                writer.writerow([group, total, skill, round(100 * count / total, 1),
                                 round(100 * must_counts[group][skill] / total, 1),
                                 round(100 * nice_counts[group][skill] / total, 1)])

    # Headline numbers
    def pct(part, whole):
        return round(100 * part / whole, 1) if whole else 0.0

    by_role = {}
    for group in sorted(role_totals):
        subset = [r for r in rows if r["role_type"] == group]
        by_role[group] = {
            "count": len(subset),
            "early_yes": sum(r["accepts_0_1_yrs_or_new_grad"] == "yes" for r in subset),
            "early_possible": sum(r["accepts_0_1_yrs_or_new_grad"] == "possible" for r in subset),
            "senior": sum(r["seniority_stated"] == "senior+" for r in subset),
            "switcher_language": sum(r["career_switcher_language"] == "yes" for r in subset),
            "india": sum(r["india"] for r in subset),
            "remote": sum(r["remote"] for r in subset),
        }
    summary = {
        "raw_matching_postings": raw_count,
        "after_relevance_filter": relevant_count,
        "unique_postings": len(rows),
        "companies": len({r["company"] for r in rows}),
        "boards_probed_found": len(boards),
        "india_postings": sum(r["india"] for r in rows),
        "bengaluru_postings": sum(r["bengaluru"] for r in rows),
        "remote_postings": sum(r["remote"] for r in rows),
        "remote_open_to_india": sum(r["remote_open_to_india"] for r in rows),
        "bengaluru_or_remote_india": sum(r["bengaluru"] or r["remote_open_to_india"] for r in rows),
        "with_salary": sum(bool(r["salary_stated"]) for r in rows),
        "early_yes": sum(r["accepts_0_1_yrs_or_new_grad"] == "yes" for r in rows),
        "early_possible": sum(r["accepts_0_1_yrs_or_new_grad"] == "possible" for r in rows),
        "by_role": by_role,
        "top_skills_overall": [
            {"skill": s, "mentioned_pct": pct(c, len(rows)),
             "required_pct": pct(must_counts["ALL"][s], len(rows)),
             "nice_pct": pct(nice_counts["ALL"][s], len(rows))}
            for s, c in any_counts["ALL"].most_common(30)
        ],
    }
    (JD_DIR / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: v for k, v in summary.items() if k != "top_skills_overall"}, indent=1))
    for s in summary["top_skills_overall"]:
        print(f"{s['mentioned_pct']:5.1f}%  req {s['required_pct']:5.1f}%  nice {s['nice_pct']:5.1f}%  {s['skill']}")


if __name__ == "__main__":
    main()
