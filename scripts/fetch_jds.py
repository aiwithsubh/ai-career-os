"""
fetch_jds.py — collect real job postings from public ATS job-board APIs.

How it works (beginner notes):
1. We have a list of company "slugs" (the short name a company uses on its job board).
2. For each slug we try three public APIs: Greenhouse, Lever and Ashby.
   Whichever one answers with jobs is that company's board.
3. We keep only jobs whose TITLE matches our target roles (AI Engineer, FDE, ...).
4. We save the raw matching jobs to research/jds/raw_jobs.json.
   A second script (analyze_jds.py) turns them into the CSV and the skill counts.

Only Python's standard library is used, so there is nothing to install.
Run:  python3 scripts/fetch_jds.py
"""

import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

OUT_FILE = Path(__file__).resolve().parent.parent / "research" / "jds" / "raw_jobs.json"

# Company slugs to probe. A wrong guess is harmless: the API just returns 404 and we skip it.
SLUGS = """
anthropic openai xai scaleai databricks cohere mistral perplexity perplexityai harvey decagon sierra
langchain elevenlabs replit anysphere cursor notion ramp vercel pinecone weaviate writer hebbia
glean gleanwork postman razorpay atlan composio gigaml simplismart sarvam sarvamai krutrim lyzr
moveworks typeface hippocraticai abridge cresta baseten modal fireworksai anyscale cognition mercor
hex retool claylabs clay intercom airbyte temporal arize arizeai galileo braintrust braintrustdata
llamaindex wandb snorkelai palantir rubrik togetherai together runwayml runway character
characterai adept inflection imbue magic poolside reka huggingface stabilityai midjourney
assemblyai deepgram speechmatics synthesia descript jasper copyai tome gamma pika suno
lindy relevanceai crewai dust mistralai aleph-alpha contextualai vectara qdrant zilliz chroma
unstructured langfuse humanloop helicone portkey portkeyai truefoundry observeai uniphore
yellowai haptik gupshup rocketlane zeta cred meesho swiggy zomato phonepe groww zerodha
freshworks chargebee browserstack postman hasura innovaccer darwinbox leena leenaai
ema emaai rippling deel gusto brex mercury plaid stripe coinbase figma canva airtable asana
zapier make n8n workato tray celonis uipath automationanywhere gong outreach apollo
salesforce hubspot twilio datadog mongodb elastic confluent snowflake dbtlabs fivetran
cloudflare netlify supabase neon planetscale render railway fly flyio
sourcegraph tabnine codeium windsurf factory factoryai augmentcode qodo coderabbit
greptile graphite warp linear loom miro webflow framer bolt stackblitz lovable
mistral cartesia livekit vapi retellai bland blandai synthflow pipecat daily
hume humeai tavus heygen captions opusclip invideo
glean writer jasper you youcom phind kagi exa exaai tavily firecrawl browserbase
e2b mem0 letta zep pydantic instructor outlines
cerebras groq sambanova lambda lambdalabs coreweave crusoe nebius
tempus pathai ironclad evenup eve spellbook robin legora
hightouch census segment amplitude mixpanel posthog heap
mindtickle sprinklr freshworks druva icertis whatfix moengage clevertap webengage
unacademy physicswallah upgrad scaler simplilearn
smallest smallestai neysa gnani corover exotel sprinto zluri juspay atomicwork kapture ultrahuman
fyle spotdraft zocket wingify plivo madstreetden pixxel rapido zepto inmobi glance nykaa jar
sliceit sharechat dreamsports games24x7 urbancompany navi acko lambdatest qureai healthifyme
turing remote eightfold fractal sigmoid quantiphi tredence themathcompany hevodata netcore
gitlab canonical automattic doist toggl kore koreai rezo uniphore1 tricog unifyapps
superops chaos-labs scalekit sarvam-ai krutrimai olakrutrim bharatgen jupiter fampay
servicenow nutanix intuit adobe atlassian okta zscaler paloaltonetworks crowdstrike
""".split()
SLUGS = sorted(set(SLUGS))

# Target role titles. Lower-case regex, matched against the job title.
TITLE_PATTERNS = [
    r"\bai engineer",
    r"applied ai",
    r"\bapplied (ml|machine learning|research) engineer",
    r"forward[- ]deployed",
    r"member of (the )?technical staff",
    r"founding (ai |ml |software |full[- ]?stack |product )?engineer",
    r"\bllm\b",
    r"genai|gen ai|generative ai",
    r"\bai (solutions?|deployment|implementation|product|platform|agent|agents|automation) engineer",
    r"(solutions?|deployment|implementation) engineer",
    r"\bagent(s|ic)? engineer",
    r"ai/ml engineer|ml/ai engineer",
]
TITLE_RE = re.compile("|".join(TITLE_PATTERNS))

# Titles we drop: people-managers and non-engineering roles.
EXCLUDE_RE = re.compile(
    r"\b(manager|director|head of|vp|vice president|recruiter|sales|account executive|"
    r"marketing|counsel|designer|intern(ship)?\b)"
)


def get_json(url):
    """Download a URL and parse it as JSON. Returns None on any error."""
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (job research script)"})
        with urllib.request.urlopen(request, timeout=25) as response:
            return json.loads(response.read().decode("utf-8", errors="ignore"))
    except Exception:
        return None


def strip_html(text):
    """Very simple HTML -> plain text."""
    import html as html_lib
    text = html_lib.unescape(text or "")  # Greenhouse double-escapes HTML
    text = re.sub(r"<(br|/p|/li|/h\d|/div)[^>]*>", "\n", text)
    text = re.sub(r"<li[^>]*>", "\n- ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html_lib.unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n", text).strip()


def try_greenhouse(slug):
    data = get_json(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true")
    if not data or not data.get("jobs"):
        return []
    jobs = []
    for job in data["jobs"]:
        pay = ""
        if job.get("pay_input_ranges"):
            pay = "; ".join(
                f"{r.get('currency_type','')} {r.get('min_cents',0)//100}-{r.get('max_cents',0)//100}"
                for r in job["pay_input_ranges"]
            )
        jobs.append({
            "ats": "greenhouse", "slug": slug,
            "company": job.get("company_name") or slug,
            "title": job.get("title", ""),
            "location": (job.get("location") or {}).get("name", ""),
            "url": job.get("absolute_url", ""),
            "updated": job.get("updated_at", ""),
            "pay": pay,
            "text": strip_html(job.get("content", "")),
        })
    return jobs


def try_lever(slug):
    data = get_json(f"https://api.lever.co/v0/postings/{slug}?mode=json")
    if not isinstance(data, list) or not data:
        return []
    jobs = []
    for job in data:
        parts = [job.get("descriptionPlain", "")]
        for block in job.get("lists", []):
            parts.append(block.get("text", "") + "\n" + strip_html(block.get("content", "")))
        parts.append(job.get("additionalPlain", ""))
        pay = ""
        if job.get("salaryRange"):
            r = job["salaryRange"]
            pay = f"{r.get('currency','')} {r.get('min','')}-{r.get('max','')} {r.get('interval','')}"
        cats = job.get("categories") or {}
        jobs.append({
            "ats": "lever", "slug": slug, "company": slug,
            "title": job.get("text", ""),
            "location": cats.get("location", "") + (" | " + job.get("workplaceType", "") if job.get("workplaceType") else ""),
            "url": job.get("hostedUrl", ""),
            "updated": str(job.get("createdAt", "")),
            "pay": pay,
            "text": "\n".join(parts),
        })
    return jobs


def try_ashby(slug):
    data = get_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true")
    if not data or not data.get("jobs"):
        return []
    jobs = []
    for job in data["jobs"]:
        pay = ""
        comp = job.get("compensation") or {}
        if comp.get("compensationTierSummary"):
            pay = comp["compensationTierSummary"]
        location = job.get("location", "")
        if job.get("isRemote"):
            location += " | Remote"
        jobs.append({
            "ats": "ashby", "slug": slug, "company": slug,
            "title": job.get("title", ""),
            "location": location,
            "url": job.get("jobUrl", ""),
            "updated": job.get("publishedAt", ""),
            "pay": pay,
            "text": job.get("descriptionPlain") or strip_html(job.get("descriptionHtml", "")),
        })
    return jobs


def fetch_company(slug):
    """Try each ATS in turn. Return (slug, ats_name, total_jobs, matching_jobs)."""
    for fetcher in (try_ashby, try_greenhouse, try_lever):
        jobs = fetcher(slug)
        if jobs:
            matching = [
                j for j in jobs
                if TITLE_RE.search(j["title"].lower()) and not EXCLUDE_RE.search(j["title"].lower())
            ]
            return slug, jobs[0]["ats"], len(jobs), matching
    return slug, None, 0, []


def main():
    all_matching = []
    boards_found = []
    with ThreadPoolExecutor(max_workers=12) as pool:
        for slug, ats, total, matching in pool.map(fetch_company, SLUGS):
            if ats:
                boards_found.append({"slug": slug, "ats": ats, "total_jobs": total, "matching": len(matching)})
                all_matching.extend(matching)
                print(f"{slug:22s} {ats:10s} total={total:4d} matching={len(matching)}")

    today = date.today().isoformat()
    for job in all_matching:
        job["date_fetched"] = today

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps({"boards": boards_found, "jobs": all_matching}, indent=1))
    print(f"\nBoards found: {len(boards_found)} / {len(SLUGS)} slugs probed")
    print(f"Matching postings saved: {len(all_matching)} -> {OUT_FILE}")


if __name__ == "__main__":
    main()
