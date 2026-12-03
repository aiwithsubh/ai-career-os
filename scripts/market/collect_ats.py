"""
collect_ats.py — find company job boards on 6 public ATS APIs and download their engineering posts.

ATS = Applicant Tracking System (the software a company's careers page runs on).
Public, documented, no-login job-board APIs used here:
  Greenhouse      https://boards-api.greenhouse.io/v1/boards/<slug>/jobs?content=true
  Lever           https://api.lever.co/v0/postings/<slug>?mode=json
  Ashby           https://api.ashbyhq.com/posting-api/job-board/<slug>?includeCompensation=true
  Workable        https://apply.workable.com/api/v1/widget/accounts/<slug>?details=true
  SmartRecruiters https://api.smartrecruiters.com/v1/companies/<Name>/postings
  Recruitee       https://<slug>.recruitee.com/api/offers

Company slugs come from: the earlier 158 boards, ~4,400 active Y Combinator companies (yc-oss dataset),
and a hand list of AI-native, Indian and global tech companies. A wrong guess just returns 404.

Run: python3 scripts/market/collect_ats.py
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import ROOT, get, job, save  # noqa: E402
import fetch_jds  # noqa: E402  (reuse the earlier slug list)

# Titles we keep with full descriptions (broad on purpose; analysis narrows it down).
KEEP_TITLE = re.compile(
    r"\bai\b|\bml\b|machine learning|\bllm|genai|gen ai|generative|applied|forward[- ]deployed|deploy|"
    r"solutions?|implementation|member of (the )?technical staff|\bmts\b|founding|agent|prompt|\bnlp\b|"
    r"data scien|research (engineer|scientist)|sales engineer|customer engineer|developer (advocate|relations)|"
    r"devrel|software engineer|software developer|full[- ]?stack|back[- ]?end|platform engineer|"
    r"python|product engineer|technical (consultant|account|success)|integration engineer|"
    r"\bsde\b|engineer", re.I)

EXTRA_SLUGS = """
openai anthropic deepmind mistralai cohere perplexity xai characterai inflectionai adept reka
scaleai surgeai labelbox snorkelai turing invisible mercor micro1 handshake outlier
sierra decagon harvey glean hebbia writer jasper typeface ema lindy relevanceai dust crewai
langchain llamaindex pinecone weaviate qdrant zilliz chroma vectara unstructured
arize galileo braintrust humanloop langfuse helicone portkey patronus confident-ai ragas
modal baseten fireworks fireworksai togetherai together anyscale replicate octoai lamini predibase
groq cerebras sambanova lambda coreweave crusoe nebius vastdata
cursor anysphere cognition factory augment augmentcode codeium qodo tabnine sourcegraph replit
vercel supabase neon render railway netlify cloudflare
elevenlabs deepgram assemblyai cartesia livekit vapi retell bland synthflow hume tavus heygen synthesia
notion figma canva airtable asana linear retool zapier n8n workato make
ramp brex mercury plaid stripe rippling deel gusto
databricks snowflake mongodb elastic confluent datadog dbtlabs fivetran airbyte hightouch
okta gitlab atlassian hashicorp grafana posthog sentry
celonis uipath automationanywhere moveworks atomicwork kore
razorpay phonepe groww zerodha cred meesho swiggy zomato zepto flipkart myntra paytm ola rapido
freshworks chargebee browserstack postman hasura innovaccer darwinbox zoho leena
atlan composio sarvam sarvamai krutrim olakrutrim lyzr truefoundry simplismart gnani smallest
yellowai haptik gupshup uniphore observeai exotel plivo netcore moengage clevertap webengage
whatfix mindtickle sprinklr druva icertis spotdraft fyle zluri sprinto rocketlane superops juspay
hevodata hevo sigmoid fractal tredence quantiphi mathco themathcompany latentview
unacademy physicswallah upgrad scaler simplilearn byjus
ultrahuman healthifyme qure qureai tricog niramai
inmobi glance sharechat dream11 dreamsports games24x7 navi acko jar slice fampay jupiter
lambdatest pixxel skyroot agnikul zeta m2p perfios signzy hyperverge idfy bureau
eightfold sixsense 6sense gong outreach apollo clari
servicenow nutanix intuit adobe salesforce twilio hubspot zendesk intercom
remote oyster multiplier
cleanlab nomic anysphere magic poolside imbue contextual contextualai essentialai
hippocraticai abridge ambience suki nabla tempus pathai
ironclad evenup eve spellbook legora robin
mem0 letta zep e2b browserbase firecrawl tavily exa
cresta observe-ai ada forethought kustomer gorgias
""".split()

SMARTRECRUITERS = """Freshworks Visa Bosch ServiceNow Square Ubisoft Equinox Wipro Infosys HCLTech TechMahindra
Swiggy Zomato Meesho PhonePe Paytm Flipkart Myntra Razorpay Cred InMobi Publicis Sapient PublicisSapient
NielsenIQ Experian Ipsos Continental Siemens SiemensHealthineers Philips LinkedIn Atlassian Canva Gartner
Deloitte KPMG PwC EY Accenture Capgemini Cognizant TCS LTIMindtree Mphasis Persistent Zensar Hexaware
Ola OlaElectric Uber Grab Gojek Booking Expedia Sabre Amadeus Cisco IBM Oracle SAP Adobe Intel AMD Nvidia
Qualcomm Microsoft Google Amazon Meta Apple""".split()


def slug_variants(name):
    base = re.sub(r"[^a-z0-9 ]", "", name.lower()).strip()
    out = {base.replace(" ", ""), base.replace(" ", "-")}
    if base.endswith(" ai"):
        out.add(base[:-3].replace(" ", ""))
    return {s for s in out if len(s) >= 2}


def candidate_slugs():
    slugs = set(fetch_jds.SLUGS) | set(EXTRA_SLUGS)
    yc = get("https://yc-oss.github.io/api/companies/all.json") or []
    for company in yc:
        if company.get("status") in ("Active", "Public"):
            slugs.add(company["slug"])
            slugs |= slug_variants(company["name"])
    return sorted(slugs)


# ---------- one function per ATS: return a list of normalised jobs (or [] if no board) ----------

def greenhouse(slug):
    data = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true", timeout=40)
    out = []
    for j in (data or {}).get("jobs", []):
        keep = KEEP_TITLE.search(j.get("title", ""))
        pay = "; ".join(f"{r.get('currency_type','')} {r.get('min_cents',0)//100}-{r.get('max_cents',0)//100}"
                        for r in j.get("pay_input_ranges") or [])
        out.append(job("greenhouse", "ats", slug, j.get("title"), (j.get("location") or {}).get("name", ""),
                       j.get("absolute_url"), j.get("updated_at", ""), j.get("content", "") if keep else "", pay))
    return out


def lever(slug):
    data = get(f"https://api.lever.co/v0/postings/{slug}?mode=json", timeout=40)
    out = []
    for j in data if isinstance(data, list) else []:
        keep = KEEP_TITLE.search(j.get("text", ""))
        cats = j.get("categories") or {}
        desc = ""
        if keep:
            desc = (j.get("descriptionPlain") or "") + "\n" + "\n".join(
                (l.get("text", "") + "\n" + l.get("content", "")) for l in j.get("lists") or []) + "\n" + (j.get("additionalPlain") or "")
        rng = j.get("salaryRange") or {}
        pay = f"{rng.get('currency','')} {rng.get('min','')}-{rng.get('max','')}" if rng else ""
        posted = ""
        if j.get("createdAt"):
            import datetime
            posted = datetime.datetime.utcfromtimestamp(j["createdAt"] / 1000).date().isoformat()
        out.append(job("lever", "ats", slug, j.get("text"), cats.get("location", ""), j.get("hostedUrl"), posted, desc, pay,
                       remote=(j.get("workplaceType") == "remote") if j.get("workplaceType") else None))
    return out


def ashby(slug):
    data = get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true", timeout=40)
    out = []
    for j in (data or {}).get("jobs", []):
        keep = KEEP_TITLE.search(j.get("title", ""))
        comp = (j.get("compensation") or {}).get("compensationTierSummary") or ""
        loc = j.get("location", "")
        extra = ", ".join(s.get("location", "") for s in j.get("secondaryLocations") or [])
        out.append(job("ashby", "ats", slug, j.get("title"), loc + (" | " + extra if extra else ""), j.get("jobUrl"),
                       j.get("publishedAt", ""), j.get("descriptionHtml", "") if keep else "", comp,
                       remote=j.get("isRemote")))
    return out


def workable(slug):
    data = get(f"https://apply.workable.com/api/v1/widget/accounts/{slug}?details=true", timeout=40)
    out = []
    for j in (data or {}).get("jobs", []):
        keep = KEEP_TITLE.search(j.get("title", ""))
        loc = ", ".join(x for x in [j.get("city"), j.get("state"), j.get("country")] if x)
        out.append(job("workable", "ats", (data or {}).get("name") or slug, j.get("title"), loc, j.get("url") or j.get("shortlink"),
                       j.get("published_on") or j.get("created_at", ""),
                       (j.get("description", "") if keep else ""), experience=j.get("experience", ""),
                       remote=j.get("telecommuting")))
    return out


def recruitee(slug):
    data = get(f"https://{slug}.recruitee.com/api/offers", timeout=30, retries=0)
    out = []
    for j in (data or {}).get("offers", []):
        keep = KEEP_TITLE.search(j.get("title", ""))
        out.append(job("recruitee", "ats", j.get("company_name") or slug, j.get("title"), j.get("location", ""),
                       j.get("careers_url"), j.get("published_at", ""),
                       (j.get("description", "") + "\n" + j.get("requirements", "")) if keep else "",
                       experience=j.get("experience_code", ""), remote=j.get("remote")))
    return out


def smartrecruiters(name):
    out, offset = [], 0
    while offset < 1000:
        data = get(f"https://api.smartrecruiters.com/v1/companies/{name}/postings?limit=100&offset={offset}")
        content = (data or {}).get("content") or []
        for j in content:
            loc = j.get("location") or {}
            keep = KEEP_TITLE.search(j.get("name", ""))
            desc = ""
            if keep:
                detail = get(f"https://api.smartrecruiters.com/v1/companies/{name}/postings/{j['id']}") or {}
                sections = (detail.get("jobAd") or {}).get("sections") or {}
                desc = "\n".join((s or {}).get("text", "") for s in sections.values())
            out.append(job("smartrecruiters", "ats", (j.get("company") or {}).get("name") or name, j.get("name"),
                           ", ".join(x for x in [loc.get("city"), loc.get("country")] if x),
                           f"https://jobs.smartrecruiters.com/{name}/{j['id']}", j.get("releasedDate", ""), desc,
                           experience=(j.get("experienceLevel") or {}).get("label", ""), remote=loc.get("remote")))
        if len(content) < 100:
            break
        offset += 100
    return out


def probe(slug):
    """Try every slug-based ATS; a company can have at most one real board, but we keep all hits."""
    found = []
    for fetch in (ashby, greenhouse, lever, workable):
        rows = fetch(slug)
        if rows:
            found.append((fetch.__name__, slug, rows))
    return found


def main():
    slugs = candidate_slugs()
    print(f"probing {len(slugs)} slugs on Ashby, Greenhouse, Lever, Workable ...", flush=True)
    by_source = {"ashby": [], "greenhouse": [], "lever": [], "workable": [], "recruitee": [], "smartrecruiters": []}
    boards = []
    with ThreadPoolExecutor(max_workers=48) as pool:
        for i, hits in enumerate(pool.map(probe, slugs)):
            for ats, slug, rows in hits:
                by_source[ats].extend(rows)
                boards.append({"ats": ats, "slug": slug, "jobs": len(rows)})
            if i % 1000 == 0:
                print(f"  {i}/{len(slugs)} probed, {len(boards)} boards so far", flush=True)

    # Recruitee and SmartRecruiters: smaller candidate lists (Recruitee uses sub-domains, SR uses names).
    with ThreadPoolExecutor(max_workers=24) as pool:
        for slug, rows in zip(EXTRA_SLUGS, pool.map(recruitee, EXTRA_SLUGS)):
            if rows:
                by_source["recruitee"].extend(rows)
                boards.append({"ats": "recruitee", "slug": slug, "jobs": len(rows)})
        for name, rows in zip(SMARTRECRUITERS, pool.map(smartrecruiters, SMARTRECRUITERS)):
            if rows:
                by_source["smartrecruiters"].extend(rows)
                boards.append({"ats": "smartrecruiters", "slug": name, "jobs": len(rows)})

    for source, rows in by_source.items():
        save(source, rows)
    (ROOT / "research/market/raw/ats_boards.json").write_text(json.dumps(boards, indent=1))
    print(f"{len(boards)} boards found; {sum(len(r) for r in by_source.values())} posts in total")


if __name__ == "__main__":
    main()
