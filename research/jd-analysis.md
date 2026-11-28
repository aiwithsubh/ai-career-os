# JD analysis: AI Engineer, Applied AI, FDE, MTS, Founding, AI Solutions, LLM roles

Fetched 2026-11-28. Everything here is reproducible:

```bash
python3 scripts/fetch_jds.py
```

```bash
python3 scripts/analyze_jds.py
```

```bash
python3 scripts/make_skill_tables.py
```

## 1. What was actually analysed (honest count)

| Step | Count |
|---|---|
| Company slugs probed on Greenhouse / Lever / Ashby public APIs | 336 |
| Boards that really exist | 158 |
| Postings whose title matches a target role | 933 |
| After the relevance filter (drop "Strategist"/ops titles; generic "Solutions Engineer" kept only if the text is clearly about AI) | 824 |
| **After removing cross-posted duplicates (same company + title + description)** | **696 unique postings, 89 companies** |
| Extra India sample (Naukri, via the JobSpy MCP, listing-level only, *not* in the skill counts) | 25 → `jds/india_naukri_sample.csv` |

- `jds/jds.csv` has **696 data rows**, one per unique posting, each with its URL.
- **What did not work, and why:**
  - LinkedIn and Naukri block automated scraping, so I didn't scrape them. The safety check also blocked it.
  - Wellfound and YC Work at a Startup need a login.
  - Levels.fyi's ML/AI focus page returned 403.
  - So India-headquartered startups are under-represented. Many of them use Keka, Darwinbox or their own careers pages, which have no public API.
- **Caveat on "early-career":** the brief asks for 200+ early-career postings. Only **28** postings *explicitly* accept new grads or 0–1 years. Another **248** are "possible": non-senior titles with no stated years or exactly 2. The rest are mid/senior. I kept all 696 for the skills analysis, because the skills are the same at every level, and I report the early-career share separately below. I did not pad the numbers.

Method notes:
- Skills come from regex synonym groups in `scripts/analyze_jds.py`, so "LangChain", "LlamaIndex" and "CrewAI" all count as one group, "LLM frameworks".
- **Required** = found in the qualifications section, the text after a heading like "Requirements", "What you'll need" or "About you".
- **Nice-to-have** = found only after a "Nice to have", "Preferred" or "Bonus" heading.
- Regex extraction is approximate. Treat the percentages as ±5 points.

## 2. Role mix

| Role type | Postings | Explicitly accept 0–1 yrs | "Possible" (no yrs / 2 yrs) | Senior+ title | Career-switcher language* | India | Remote |
|---|---|---|---|---|---|---|---|
| Forward Deployed Engineer | 268 | 21 (7.8%) | 98 | 62 | 31 | 10 | 93 |
| AI / Applied AI Engineer | 210 | 4 (1.9%) | 83 | 51 | 23 | 15 | 77 |
| Member of Technical Staff | 107 | 3 (2.8%) | 54 | 3 | 7 | 1 | 37 |
| AI Solutions / Deployment Engineer | 79 | 2 (2.5%) | 10 | 47 | 24 | 7 | 25 |
| LLM / GenAI Engineer | 30 | 2 (6.7%) | 2 | 25 | 1 | 0 | 12 |
| Founding Engineer (AI) | 2 | 0 | 1 | 0 | 0 | 0 | 1 |
| **All** | **696** | **28 (4.0%)** | **248 (35.6%)** | | | **33** | **245** |

*Career-switcher language means phrases like "or equivalent experience", "non-traditional background" or "don't meet every requirement". No posting says it wants career-switchers specifically.

**Where you can actually work** (Bengaluru, or remote with India/APAC/Global in the location): **26 postings. 0 explicitly accept 0–1 years, 7 are "possible", and 0 state pay.** Those 7 are Anthropic Applied AI Architect (Beneficial Deployment), GitLab Applied AI Engineer, OpenAI Applied AI Architect, Supabase AI Platform Engineer, Ema Solutions Engineer, SpaceX FDE India, and Composio MTS Enterprise Platform. The full list with URLs is in `jds.csv` (filter `bengaluru` or `remote_open_to_india`).
- Outside that filter, Lyzr's "Solutions Architect – Applied AI – India" asks for 1+ years.

Only 7 of 245 "remote" postings are open to India. Remote mostly means remote within the US, the UK or the EU.

## 3. Top 25 skills overall (full per-role tables in `jds/skill-tables.md`)

| # | Skill group | Required % | Nice % | Class |
|---|---|---|---|---|
| 1 | Customer-facing / communication | 68.5 | 2.3 | must |
| 2 | Python | 59.2 | 2.2 | must |
| 3 | Product sense / ownership | 55.6 | 3.0 | must |
| 4 | APIs / backend services | 53.7 | 3.7 | must |
| 5 | LLM APIs & prompting | 48.1 | 4.6 | must |
| 6 | AI agents / tool use / MCP | 47.1 | 7.3 | must |
| 7 | Evals / testing of AI systems | 41.4 | 4.9 | must |
| 8 | Security / privacy / compliance | 39.5 | 3.6 | must |
| 9 | Prototyping / shipping fast | 39.1 | 2.6 | must |
| 10 | Enterprise integrations (CRM/SSO/etc.) | 38.2 | 2.2 | must |
| 11 | Distributed systems / scale | 35.1 | 2.3 | must |
| 12 | ML fundamentals / PyTorch | 33.6 | 4.2 | must |
| 13 | TypeScript/JavaScript | 32.8 | 2.4 | must |
| 14 | Travel / on-site with customers | 26.9 | 0.1 | must (FDE) |
| 15 | Go/Rust/Java/C++ | 23.7 | 2.4 | nice |
| 16 | CS degree / fundamentals | 23.3 | 1.9 | nice |
| 17 | Cloud (AWS/GCP/Azure) | 20.5 | 4.0 | nice |
| 18 | RAG / retrieval / search | 20.1 | 3.0 | nice |
| 19 | Model serving / inference | 20.1 | 2.2 | nice |
| 20 | Data pipelines / ETL | 19.4 | 2.4 | nice |
| 21 | Observability / monitoring | 17.8 | 4.9 | nice |
| 22 | Startup experience | 14.9 | 5.9 | nice |
| 23 | CI/CD / DevOps / IaC | 14.1 | 3.6 | nice |
| 24 | Docker / Kubernetes | 11.8 | 3.3 | nice |
| 25 | Fine-tuning / training | 11.4 | 2.3 | nice |

(Frontend 11.6%, SQL 11.2% and LLM frameworks 4.3% fall just outside the top 25.)

### Per-role headline (top required skills)
- **FDE (268):** Customer-facing 80% · Python 58% · Product sense 56% · APIs 56% · Prototyping 48% · Security 44% · Travel 44% · Agents 43% · TypeScript 42% · Evals 41%
- **AI / Applied AI Engineer (210):** Customer-facing 75% · LLM APIs 72% · APIs 71% · Product sense 68% · Evals 62% · Agents 62% · Python 61% · Enterprise integrations 49%
- **AI Solutions / Deployment (79):** Customer-facing 82% · Python 62% · Enterprise integrations 60% · CS degree 58% · Agents 47% · SQL 41%
- **LLM / GenAI Engineer (30):** LLM APIs 80% · Python 73% · Inference 67% · Evals 67% · ML/PyTorch 67%. **This is the most ML-heavy role and the worst fit for you now.**
- **MTS (107):** Python 52% · Product sense 45% · Distributed systems 39% · ML/PyTorch 35% · Systems languages 31%. **Strong engineering bar, and the worst fit for you now.**

## 4. The 70–75% overlap core

I ranked skills by how often they're required and added them one by one. **The top 13 skill groups account for 70.2% of all required-skill mentions, and cover 73% of the median posting's required skills.** That is the core:

1. Python
2. APIs / backend services (FastAPI, REST, webhooks)
3. LLM APIs and prompting (structured outputs, function calling)
4. AI agents / tool use / MCP
5. Evals and testing of AI systems
6. Customer-facing communication *(you already have this)*
7. Product sense / ownership *(partly have it)*
8. Prototyping / shipping fast
9. Security / privacy / compliance (PII, guardrails, auth)
10. Enterprise integrations (CRM, SSO, webhooks, sheets)
11. Distributed systems / scale (concepts: queues, retries, rate limits, caching)
12. ML fundamentals (conceptual: embeddings, eval metrics; *not* training models)
13. TypeScript/JavaScript (enough to read and ship a simple frontend)

Seven of these appear in the top 12 of at least 4 of the 5 main role types: Python, APIs, LLM APIs, agents, evals, customer-facing and product sense. **Those 7 are the non-negotiable centre.**

**Surprise worth acting on:** LangChain-style frameworks are named in only **4–6%** of postings at these companies. They want fundamentals (raw API calls, your own eval harness, tool calling), not framework fluency. Indian IT-services postings are the exception: Capgemini, Infosys and TCS on Naukri list LangChain/LangGraph explicitly.

## 5. Salary evidence

**Stated pay in the ATS data (mostly US pay-transparency ranges):**
- 281 postings state a USD figure. Median lower bound: **$197,000**.
- The 13 early-career postings with stated USD pay have a median lower bound of **$135,000**. Example: Palantir FDSE New Grad, *"$135,000 - $145,000/year"* (https://jobs.lever.co/palantir/2e6b0ac8-83e9-4be5-a3aa-cf319f751728). These are US on-site roles you can't access from Bengaluru without a visa.

**India:**
- **Levels.fyi, Entry Level Software Engineer, Greater Bengaluru:** median **total comp ₹19.1 LPA** (25th pct ₹11.3L, 75th ₹28.3L, 90th ₹34.5L), from 900+ self-reported salaries, updated 2026-11-28. https://www.levels.fyi/t/software-engineer/levels/entry-level/locations/greater-bengaluru
  - That's *total* comp (base + stock + bonus). Levels.fyi also skews toward top product companies, so the typical market is lower.
- **Naukri sample:** Capgemini Gen AI Engineer **₹18–20 LPA for 6–10 yrs**; Bridge Global Lead AI Engineer **₹10–20 LPA for 5–10 yrs** (URLs in `jds/india_naukri_sample.csv`). Only 1 of 25 Naukri listings accepted ≤1 year (Simpel Techlabs, 1–4 yrs, no pay stated).
- **Not used as evidence:** blog "salary guides" (360digitaltransformation, simpliaxis, prepzee and others) appear in search results quoting "₹18–28 LPA at 0–2 yrs for FDE". They're SEO content with no stated method, so they're `UNVERIFIED`. The Glassdoor "Forward Deployment Engineer Bengaluru avg ₹20.75L" figure was seen only as a search snippet (Glassdoor blocks fetches), so it's `UNVERIFIED`.
- **No posting in the Bengaluru/remote-India set states INR pay.** Indian employers rarely publish bands.

**How many roles realistically clear ₹25 LPA *base* for an early-career hire you could get?**
- **Directly evidenced: 0.** None of the 26 accessible postings states pay, and none explicitly accepts 0–1 years.
- **Inferred (judgement, not data):** the AI-native and frontier-lab India roles (Anthropic, OpenAI, Notion, Snowflake, Databricks, SpaceX India) almost certainly pay above ₹25L base. But every one asks for 2–10 years, or for strong engineering on a CS track.
- The Levels.fyi data puts ₹25L *total comp* at roughly the 65–70th percentile of entry-level engineers at top companies. **₹25L *base* is above that.**
