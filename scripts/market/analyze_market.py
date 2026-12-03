"""
analyze_market.py — turn every raw post in research/market/raw/*.jsonl into one clean, de-duplicated,
classified dataset and the tables the roadmap is built from.

Steps
 1. Load all sources; drop exact duplicates (same company + title + location) keeping the richest copy.
 2. Role family from the title (FDE, AI Solutions/Deployment, MTS, Founding, AI/LLM Eng, ML Eng, ...).
 3. Keep a post only if it is AI-relevant: an AI word in the title, or (for generic titles such as
    Software / Solutions / Founding Engineer) an AI word in the description or tags.
 4. Seniority + minimum years asked; geography (Bengaluru / India / remote-open-to-India / US / other).
 5. Skills: a fixed list of patterns counted once per post.
 6. Pay: USD (annual) and INR (LPA) ranges where the post states one.

Outputs (research/market/):
  jobs_clean.csv      one row per AI-relevant post (no descriptions)
  summary.json        all counts used in the report
  skill_tables.md     skill share by role family, by entry-level, by India

Run: python3 scripts/market/analyze_market.py
"""
import csv
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
RAW = ROOT / "research" / "market" / "raw"
OUT = ROOT / "research" / "market"

# ---------------- role families (first match wins, order matters) ----------------
FAMILIES = [
    ("Forward Deployed Engineer", r"forward[- ]deployed|\bfde\b|deployed engineer"),
    ("Founding Engineer", r"founding"),
    ("Member of Technical Staff", r"member of (the )?technical staff|\bmts\b"),
    ("AI Solutions / Deployment Engineer", r"solutions? (engineer|architect|consultant)|deployment (engineer|strategist)|implementation (engineer|consultant|specialist)|"
                                           r"sales engineer|pre[- ]?sales|customer engineer|technical (account|success|consultant)|integration engineer|"
                                           r"field engineer|ai deployment|ai strategist|engagement manager, technical"),
    ("Data Scientist", r"data scien"),
    ("Research Engineer / Scientist", r"research|(applied|ml|ai|machine learning|research) scientist"),
    ("ML Engineer", r"machine learning|\bml\b|mlops|deep learning|computer vision|\bnlp\b|recommend"),
    ("AI / Applied AI / LLM Engineer", r"\bai\b|a\.i\.|applied ai|\bllm|genai|gen ai|generative|agent|prompt|artificial intelligence|\brag\b"),
    ("DevRel / Developer Advocate", r"devrel|developer (advocate|relations|experience)|evangelist|developer educat"),
    ("Software Engineer (AI product)", r"engineer|developer|\bsde\b|programmer|architect"),
]
FAMILIES = [(name, re.compile(p, re.I)) for name, p in FAMILIES]
NOT_ENGINEERING = re.compile(
    r"\b(recruit|talent|sales (development|representative|manager|director|executive)|account executive|account manager|"
    r"marketing|counsel|legal|designer|accountant|finance|payroll|hr\b|people partner|office|executive assistant|"
    r"business development|bdr|sdr|copywriter|content writer|customer support|support specialist|operations (manager|associate)|"
    r"product manager|program manager|project manager|director|head of|vp\b|vice president|chief|cto|ceo|coo|"
    r"electrical|mechanical|civil|hardware|firmware|fpga|asic|rf |analog|manufacturing|technician|nurse|physician|teacher|tutor|"
    r"annotator|data labell?er|trainer\b|rater)", re.I)

AI_TEXT = re.compile(
    r"\bllms?\b|large language model|generative ai|gen ?ai|genai|\bgpt|openai|anthropic|claude|gemini|langchain|llamaindex|"
    r"\brag\b|retrieval[- ]augmented|vector (db|database|store|search)|embeddings?|prompt engineering|ai agents?|agentic|"
    r"machine learning|deep learning|\bnlp\b|pytorch|tensorflow|hugging ?face|fine[- ]tun|transformer|"
    r"\bai[- ](powered|native|first|products?|systems?|applications?|models?|features?|platform)", re.I)

# ---------------- skills (counted once per post) ----------------
SKILLS = {
    # languages / core
    "Python": r"\bpython\b",
    "TypeScript / JavaScript": r"typescript|javascript|\bnode(\.js)?\b|\breact\b|next\.js",
    "Java / Kotlin / Scala": r"\bjava\b|kotlin|scala\b",
    "Go / Rust / C++": r"\bgolang\b|\bgo\b(?= |,|/)(?=.*(language|backend|services))|\brust\b|c\+\+",
    "SQL": r"\bsql\b|postgres|mysql",
    "DSA / algorithms / CS fundamentals": r"data structures|algorithms|computer science fundamentals|cs fundamentals|leetcode|problem[- ]solving skills",
    "System design / distributed systems": r"system design|distributed systems|scalab|high[- ]availability|microservices",
    # backend / infra
    "APIs / backend (REST, FastAPI...)": r"\bapis?\b|rest(ful)?\b|fastapi|flask|django|graphql|grpc|backend",
    "Cloud (AWS / GCP / Azure)": r"\baws\b|amazon web services|\bgcp\b|google cloud|azure",
    "Docker / Kubernetes": r"docker|kubernetes|\bk8s\b|container",
    "CI/CD / DevOps": r"ci/cd|ci ?cd|github actions|jenkins|devops|terraform|infrastructure as code",
    "Databases / data pipelines": r"database|data pipeline|etl|airflow|spark|kafka|snowflake|databricks|dbt\b",
    # LLM application skills
    "LLM APIs / foundation models": r"\bllms?\b|large language model|foundation model|openai|anthropic|claude|gemini|gpt-?\d|\bgpt\b",
    "Prompt / context engineering": r"prompt(ing| engineering| design)|context engineering|few[- ]shot|chain[- ]of[- ]thought",
    "RAG / retrieval / search": r"\brag\b|retrieval|semantic search|hybrid search|rerank|information retrieval|search relevance",
    "Vector DBs / embeddings": r"vector (db|database|store|search)|embeddings?|pinecone|weaviate|qdrant|pgvector|chroma|milvus|faiss",
    "Agents / tool use / MCP": r"ai agents?|llm agents?|autonomous agents?|agentic|tool[- ](use|calling)|function[- ]calling|\bmcp\b|model context protocol|multi[- ]agent|langgraph|crewai|autogen|agent (framework|workflow|orchestration|harness)|coding agents?|build(ing)? agents",
    "Agent / LLM frameworks (LangChain etc.)": r"langchain|llamaindex|langgraph|dspy|haystack|semantic kernel|crewai|autogen|pydantic ?ai|openai agents sdk",
    "Evals / testing AI systems": r"\bevals?\b|evaluation|llm[- ]as[- ]a?[- ]?judge|benchmark|golden (set|dataset)|red[- ]team|ragas|deepeval|braintrust|langsmith|error analysis",
    "LLMOps / observability / monitoring": r"observability|monitoring|\btracing\b|langfuse|langsmith|arize|datadog|grafana|prometheus|llmops|opentelemetry",
    "Guardrails / AI safety / LLM security": r"guardrail|prompt injection|jailbreak|ai safety|responsible ai|\bpii\b|red[- ]team|hallucination|content (moderation|safety)|data leakage|ai governance",
    "Security / compliance (general)": r"\bsecurity\b|compliance|soc ?2|gdpr|hipaa|iso 27001",
    "Fine-tuning / training (LoRA, RLHF)": r"fine[- ]?tun|lora\b|qlora|rlhf|dpo\b|post[- ]training|\bsft\b|distillation|train(ing)? (models|llms)",
    "Model serving / inference (vLLM...)": r"vllm|\btgi\b|triton|tensorrt|inference (optimization|serving|server)|model serving|ollama|quantiz|onnx|sglang",
    "ML fundamentals / PyTorch": r"pytorch|tensorflow|scikit|sklearn|\bjax\b|keras|machine learning fundamentals|statistics|probability|linear algebra|xgboost",
    "Deep learning / transformers / NLP": r"deep learning|transformers?\b|neural network|\bnlp\b|natural language processing|attention mechanism",
    "Computer vision / multimodal / speech": r"computer vision|multimodal|image (models|generation|recognition)|speech|voice ai|\basr\b|\btts\b|\bocr\b|video (models|generation|understanding)",
    "Data analysis (pandas, notebooks)": r"pandas|numpy|jupyter|notebook|data analysis|analytics",
    "Coding agents (Cursor, Claude Code...)": r"cursor|claude code|copilot|codex|ai[- ](assisted|native) (coding|development)|coding agents?|windsurf",
    # customer / business
    "Customer-facing work": r"customer[- ]facing|client[- ]facing|work(ing)? (directly|closely|hand in hand|side by side) with (our )?(customers|clients|users)|customers? directly|embedded with (customers|clients)|customer (environments|deployments|success)|on[- ]?site with",
    "Communication skills (stated)": r"communication skills|communicat(e|ing) (clearly|complex|technical)|written and verbal|verbal and written|excellent communicator|storytelling",
    "Pre-sales / demos / POCs": r"\bdemos?\b|proof[- ]of[- ]concept|\bpocs?\b|pre[- ]?sales|pilot|technical discovery|rfp",
    "Enterprise integrations (CRM, SSO, data)": r"integrations? (with|into)|third[- ]party (integrations|apis|systems)|enterprise (integrations|systems|data)|salesforce|\bcrm\b|\bsso\b|\bsaml\b|oauth|\berp\b|webhooks?|\bsap\b|zendesk|servicenow|hubspot|workday",
    "Product sense / ownership": r"product (sense|thinking|intuition|mindset)|high ownership|take ownership|own (features|projects|problems|outcomes)|0 ?(to|->) ?1|zero[- ]to[- ]one|ship(ping)? fast|move fast|bias (to|for) action",
    "Startup / fast-paced": r"startup|fast[- ]paced|ambiguity|early[- ]stage",
    "Travel / on-site at customer": r"travel|on[- ]site (with|at) (customers|clients)",
}
SKILLS = {name: re.compile(p, re.I) for name, p in SKILLS.items()}

INDIA = re.compile(r"india|bengaluru|bangalore|hyderabad|pune|mumbai|delhi|gurgaon|gurugram|noida|chennai|kolkata|ahmedabad|kochi|jaipur|\bblr\b", re.I)
BLR = re.compile(r"bengaluru|bangalore|\bblr\b", re.I)
GLOBAL_REMOTE = re.compile(r"anywhere|worldwide|global|apac|apj|asia|\bemea\b.*apac|international", re.I)
US = re.compile(r"united states|\busa?\b|, (ca|ny|wa|tx|ma|il|co|ga|fl|nc|va|or|pa|nj|az|ut|mn|md|dc)\b|san francisco|new york|seattle|austin|boston|chicago|los angeles|denver|palo alto|mountain view|sunnyvale|menlo park|bay area|remote - us|us remote|north america", re.I)
REMOTE = re.compile(r"\bremote\b|anywhere|work from home|wfh|distributed", re.I)

ENTRY_TITLE = re.compile(r"\b(intern(ship)?|new grad|graduate|junior|jr\.?|entry|associate|trainee|fresher|early career|university|campus|apprentice|sde[- ]?(i|1)\b|engineer (i|1)\b|level 1|l1\b|l3\b)", re.I)
SENIOR_TITLE = re.compile(r"\b(senior|sr\.?|staff|principal|lead|distinguished|architect|manager|head|director|ii+\b|iii|iv|l[5-9]\b|sde[- ]?(ii|2|3))", re.I)
YEARS = re.compile(r"(\d{1,2})\s*(?:\+|plus)?\s*(?:-|–|to)?\s*(?:\d{1,2})?\s*\+?\s*(?:years?|yrs?)\b(?:\s*of)?(?:\s*(?:professional|relevant|industry|hands[- ]on|work|software|engineering|experience))", re.I)
EXP_FIELD = re.compile(r"(\d{1,2})\s*(?:\+|-|–|to|yrs|years)", re.I)


def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def family_of(title):
    if NOT_ENGINEERING.search(title) and not re.search(r"forward[- ]deployed|solutions? (engineer|architect)|engineer", title, re.I):
        return None
    for name, pattern in FAMILIES:
        if pattern.search(title):
            return name
    return None


def min_years(row):
    candidates = []
    if row.get("experience"):
        m = EXP_FIELD.search(str(row["experience"]))
        if m:
            candidates.append(int(m.group(1)))
    for m in YEARS.finditer(row.get("description", "")[:12000]):
        value = int(m.group(1))
        if value <= 20:
            candidates.append(value)
    return min(candidates) if candidates else None


def seniority(row, years):
    title = row["title"]
    if re.search(r"\bintern(ship)?\b", title, re.I):
        return "Intern"
    if ENTRY_TITLE.search(title) or (years is not None and years <= 1):
        return "Entry (0-1 yrs)"
    if SENIOR_TITLE.search(title) or (years is not None and years >= 5):
        return "Senior (5+ yrs / senior title)"
    if years is not None and years <= 3:
        return "Early (2-3 yrs)"
    if years is not None:
        return "Mid (4 yrs)"
    return "Unstated"


def geography(row):
    loc = f"{row.get('location','')} {row.get('title','')}"
    remote = row.get("remote") is True or bool(REMOTE.search(loc))
    if BLR.search(loc):
        return "Bengaluru"
    if INDIA.search(loc):
        return "India (other city)"
    if remote and (GLOBAL_REMOTE.search(loc) or loc.strip().lower() in ("remote", "anywhere", "")):
        return "Remote (global / APAC / unspecified)"
    if remote and US.search(loc):
        return "Remote (US only)"
    if remote:
        return "Remote (other country)"
    if US.search(loc):
        return "US on-site"
    return "Other on-site"


USD = re.compile(r"(?:usd|\$)\s*([\d,.]+)\s*(k)?\s*(?:-|–|to)\s*(?:usd|\$)?\s*([\d,.]+)\s*(k)?", re.I)
INR = re.compile(r"(?:₹|inr|rs\.?)\s*([\d,.]+)\s*(l|lakh|lpa|k)?\s*(?:-|–|to)\s*(?:₹|inr|rs\.?)?\s*([\d,.]+)\s*(l|lakh|lpa|k|cr)?", re.I)
LPA = re.compile(r"([\d.]+)\s*(?:-|–|to)\s*([\d.]+)\s*(?:lpa|lakhs?|l\b)", re.I)


def to_number(text, k):
    value = float(text.replace(",", ""))
    return value * 1000 if k else value


def pay(row):
    """Returns (usd_low, usd_high) annual, (inr_low_lpa, inr_high_lpa); (None, None) if unreadable."""
    try:
        return _pay(row)
    except ValueError:
        return None, None


def _pay(row):
    text = f"{row.get('salary','')} || {row.get('description','')[:15000]}"
    usd = inr = None
    m = USD.search(text)
    if m:
        lo, hi = to_number(m.group(1), m.group(2)), to_number(m.group(3), m.group(4) or m.group(2))
        if lo < 1000 and "hour" not in text[m.start():m.end() + 20].lower():
            lo, hi = lo * 1000, hi * 1000
        if 30_000 <= lo <= 600_000 and lo <= hi <= 1_000_000:
            usd = (lo, hi)
    m = INR.search(text)
    if m:
        lo, hi = float(m.group(1).replace(",", "")), float(m.group(3).replace(",", ""))
        unit = (m.group(4) or m.group(2) or "").lower()
        if unit in ("l", "lakh", "lpa"):
            pass
        elif lo > 100000:
            lo, hi = lo / 100000, hi / 100000
        else:
            lo = hi = None
        if lo and 2 <= lo <= 200 and lo <= hi <= 300:
            inr = (lo, hi)
    if not inr:
        m = LPA.search(text)
        if m and INDIA.search(row.get("location", "")):
            lo, hi = float(m.group(1)), float(m.group(2))
            if 2 <= lo <= 200 and lo <= hi:
                inr = (lo, hi)
    return usd, inr


def load():
    rows = []
    for path in sorted(RAW.glob("*.jsonl")):
        for line in path.open():
            rows.append(json.loads(line))
    return rows


def main():
    raw = load()
    by_source_raw = Counter(r["source"] for r in raw)

    # 1. de-duplicate (keep the copy with the longest description)
    best = {}
    for r in raw:
        if not r.get("title"):
            continue
        key = (norm(r["company"]), norm(r["title"]), norm(r["location"])[:40])
        if key not in best or len(r.get("description", "")) > len(best[key].get("description", "")):
            best[key] = r
    unique = list(best.values())

    # 2-3. family + AI relevance
    kept = []
    for r in unique:
        fam = family_of(r["title"])
        if not fam:
            continue
        text = f"{r['title']} {r.get('description','')} {' '.join(r['tags']) if isinstance(r.get('tags'), list) else r.get('tags','')}"
        title_ai = bool(re.search(r"\bai\b|\bllm|genai|gen ai|generative|applied ai|machine learning|\bml\b|agent|forward[- ]deployed", r["title"], re.I))
        if fam in ("Software Engineer (AI product)", "AI Solutions / Deployment Engineer", "Founding Engineer",
                   "Member of Technical Staff", "Data Scientist", "DevRel / Developer Advocate", "Research Engineer / Scientist"):
            distinct_ai_terms = {m.group(0).lower() for m in AI_TEXT.finditer(text)}
            needed = 3 if fam == "Software Engineer (AI product)" else 1
            if not (title_ai or len(distinct_ai_terms) >= needed):
                continue
        r["family"] = fam
        r["years_min"] = min_years(r)
        r["seniority"] = seniority(r, r["years_min"])
        r["geo"] = geography(r)
        r["has_description"] = len(r.get("description", "")) > 300
        skill_text = text
        r["skills"] = [name for name, p in SKILLS.items() if p.search(skill_text)]
        r["usd"], r["inr"] = pay(r)
        kept.append(r)

    # ---------------- tables ----------------
    def share(rows, name):
        with_text = [r for r in rows if r["has_description"] or r.get("tags")]
        return round(100 * sum(name in r["skills"] for r in with_text) / max(1, len(with_text)))

    def skill_table(rows):
        with_text = [r for r in rows if r["has_description"] or r.get("tags")]
        return {name: share(rows, name) for name in SKILLS} | {"_n_with_text": len(with_text)}

    families = Counter(r["family"] for r in kept)
    entry_like = [r for r in kept if r["seniority"] in ("Intern", "Entry (0-1 yrs)", "Early (2-3 yrs)")]
    india_open = [r for r in kept if r["geo"] in ("Bengaluru", "India (other city)", "Remote (global / APAC / unspecified)")]
    target = [r for r in india_open if r["seniority"] in ("Intern", "Entry (0-1 yrs)", "Early (2-3 yrs)", "Unstated")]

    def usd_median(rows):
        vals = [statistics.mean(r["usd"]) for r in rows if r["usd"]]
        return (round(statistics.median(vals)), len(vals)) if vals else (None, 0)

    def inr_median(rows):
        vals = [statistics.mean(r["inr"]) for r in rows if r["inr"]]
        return (round(statistics.median(vals), 1), len(vals)) if vals else (None, 0)

    summary = {
        "raw_posts_by_source": dict(by_source_raw.most_common()),
        "raw_total": len(raw),
        "unique_posts": len(unique),
        "ai_relevant_posts": len(kept),
        "ai_relevant_by_source": dict(Counter(r["source"] for r in kept).most_common()),
        "ai_relevant_by_source_type": dict(Counter(r["source_type"] for r in kept).most_common()),
        "companies": len({norm(r["company"]) for r in kept}),
        "with_description_or_tags": sum(1 for r in kept if r["has_description"] or r.get("tags")),
        "families": dict(families.most_common()),
        "seniority": dict(Counter(r["seniority"] for r in kept).most_common()),
        "geo": dict(Counter(r["geo"] for r in kept).most_common()),
        "family_x_seniority": {f: dict(Counter(r["seniority"] for r in kept if r["family"] == f)) for f in families},
        "family_x_geo": {f: dict(Counter(r["geo"] for r in kept if r["family"] == f)) for f in families},
        "skills_all": skill_table(kept),
        "skills_by_family": {f: skill_table([r for r in kept if r["family"] == f]) for f in families},
        "skills_entry_early": skill_table(entry_like),
        "skills_india_open": skill_table(india_open),
        "skills_target_pool": skill_table(target),
        "target_pool_size": len(target),
        "target_pool_by_family": dict(Counter(r["family"] for r in target).most_common()),
        "pay_usd_median_by_family": {f: usd_median([r for r in kept if r["family"] == f]) for f in families},
        "pay_usd_median_entry_early": usd_median(entry_like),
        "pay_inr_lpa_median_by_family": {f: inr_median([r for r in kept if r["family"] == f]) for f in families},
        "pay_inr_lpa_all_india": inr_median([r for r in kept if r["geo"] in ("Bengaluru", "India (other city)")]),
        "inr_ge_25_lpa_share_india": None,
        "years_min_distribution": dict(Counter(("unstated" if r["years_min"] is None else min(r["years_min"], 10)) for r in kept)),
        "top_companies_india_open": Counter(r["company"] for r in india_open).most_common(60),
    }
    india_pay = [r for r in kept if r["inr"] and r["geo"] in ("Bengaluru", "India (other city)")]
    if india_pay:
        summary["inr_ge_25_lpa_share_india"] = round(100 * sum(r["inr"][1] >= 25 for r in india_pay) / len(india_pay))
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))

    with open(OUT / "jobs_clean.csv", "w", newline="") as f:
        cols = ["source", "source_type", "company", "title", "family", "seniority", "years_min", "geo", "location",
                "remote", "posted", "salary", "usd", "inr", "skills", "url"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in kept:
            w.writerow({**r, "skills": "; ".join(r["skills"]), "usd": r["usd"] or "", "inr": r["inr"] or ""})

    # markdown skill table
    fams = [f for f, _ in families.most_common()]
    lines = ["# Skill share (% of posts with a description or skill tags)", "",
             "| Skill | All | Entry+Early (0-3 yrs) | India-open | Target pool | " + " | ".join(fams) + " |",
             "|---" * (5 + len(fams)) + "|"]
    for name in sorted(SKILLS, key=lambda n: -summary["skills_all"][n]):
        cells = [summary["skills_all"][name], summary["skills_entry_early"][name], summary["skills_india_open"][name],
                 summary["skills_target_pool"][name]] + [summary["skills_by_family"][f][name] for f in fams]
        lines.append(f"| {name} | " + " | ".join(f"{c}%" for c in cells) + " |")
    ns = [summary["skills_all"]["_n_with_text"], summary["skills_entry_early"]["_n_with_text"],
          summary["skills_india_open"]["_n_with_text"], summary["skills_target_pool"]["_n_with_text"]] + \
         [summary["skills_by_family"][f]["_n_with_text"] for f in fams]
    lines.append("| *n (posts with text)* | " + " | ".join(str(n) for n in ns) + " |")
    (OUT / "skill_tables.md").write_text("\n".join(lines) + "\n")

    print(f"raw {len(raw)} -> unique {len(unique)} -> AI-relevant {len(kept)} at {summary['companies']} companies")
    print("families:", summary["families"])
    print("seniority:", summary["seniority"])
    print("geo:", summary["geo"])
    print("target pool (India-open, <=3 yrs or unstated):", len(target), summary["target_pool_by_family"])


if __name__ == "__main__":
    main()
