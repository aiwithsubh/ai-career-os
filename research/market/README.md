# What 10,137 AI job posts ask for (collected 2026-12-03)

This folder is the evidence behind the [45-day roadmap](../../roadmap-site/45/). Everything is re-runnable.

## Sources and counts

| Source type | Sources | AI-relevant posts |
|---|---|---|
| ATS job-board APIs | Greenhouse 2,474 · Ashby 2,750 · SmartRecruiters 443 · Lever 158 (871 company boards found by probing 6,341 company names, incl. ~4,400 active YC companies) | 5,825 |
| Tech hiring platform (India) | Instahyre (skill-filtered search) | 1,553 |
| Job boards | Indeed 859 · Naukri 410 · Glassdoor 237 (via JobSpy) | 1,506 |
| Remote boards | Arbeitnow, Himalayas, We Work Remotely, Jobicy, RemoteOK, Working Nomads, Remotive | 945 |
| Community | Hacker News "Who is hiring?", last 6 months | 237 |
| Startup directory | Y Combinator Work at a Startup | 71 |
| **Total** | 48,449 raw posts → 44,449 unique → **10,137 AI-relevant at 2,557 companies** | **10,137** |

Also read, but not counted in the tables: 675 Wellfound posts (see `wellfound_summary.json`), a LinkedIn Jobs sample and LinkedIn hiring posts, and published analyses (see `signals.md`). Not covered: Keka and Darwinbox (no public company list; Darwinbox blocks automated requests), Google Jobs (returned nothing), LinkedIn at scale (not scraped).

## Method (scripts/market/)

1. `collect_ats.py`, `collect_boards.py`, `collect_jobspy.py` download posts into `raw/` (git-ignored, ~70 MB).
2. `analyze_market.py` removes duplicates (same company + title + location), puts each title in a role family, keeps a post only if it is AI-relevant (an AI word in the title, or for generic titles AI terms in the text; generic Software Engineer posts need 3 distinct AI terms), reads minimum years asked, location, and 36 skill patterns, and parses stated pay.
3. Outputs: `jobs_clean.csv` (one row per post, no descriptions), `summary.json`, `skill_tables.md`.

## Role families

| Family | Posts | Accept 0–3 yrs | In India |
|---|---|---|---|
| AI / Applied AI / LLM Engineer | 3,068 | 12% | 1,338 |
| Software Engineer (AI product) | 2,035 | 9% | 309 |
| AI Solutions / Deployment Engineer | 1,590 | 6% | 242 |
| ML Engineer | 976 | 12% | 513 |
| Forward Deployed Engineer | 930 | **14%** | 178 |
| Research Engineer / Scientist | 499 | 10% | 90 |
| Data Scientist | 498 | 9% | 285 |
| Member of Technical Staff | 254 | 2% | 17 |
| Founding Engineer | 202 | 7% | 28 |

Only 206 posts (2%) are remote roles open worldwide or to APAC; most "remote" posts are limited to one country.

## Skills (share of posts with a description or skill tags)

| Skill | All (9,838) | Early-career 0–3 yrs (1,055) | India-open early-career "target pool" (1,234) | FDE (879) | AI Engineer (2,916) |
|---|---|---|---|---|---|
| Python | 54% | 60% | 66% | 60% | 53% |
| LLM APIs / foundation models | 56% | 57% | 55% | 45% | 64% |
| Agents / tool use / MCP | 51% | 53% | 40% | 44% | 58% |
| APIs / backend | 54% | 57% | 34% | 67% | 53% |
| RAG / retrieval / search | 22% | 25% | 32% | 17% | 34% |
| Cloud (AWS / GCP / Azure) | 29% | 33% | 29% | 36% | 26% |
| Evals / testing AI systems | 35% | 37% | 19% | 43% | 37% |
| System design | 36% | 32% | 19% | 38% | 33% |
| TypeScript / JavaScript | 23% | 30% | 15% | 46% | 23% |
| Agent frameworks (LangChain etc.) | 9% | 13% | 17% | 8% | 16% |
| ML fundamentals / PyTorch | 14% | 17% | 23% | 4% | 9% |
| DSA / algorithms | 11% | 22% | 9% | 13% | 9% |
| Fine-tuning | 10% | 13% | 7% | 7% | 9% |
| Customer-facing work | 27% | 27% | 8% | 70% | 18% |

Full table: `skill_tables.md`. India-open posts often carry only skill tags (Naukri, Instahyre), which under-counts soft skills there.

## Caveats

- Keyword patterns, not human reading: a skill is counted if the post mentions it, whether required or nice-to-have.
- "Accept 0–3 yrs" uses the title (intern, junior, associate, I) or the smallest number of years the text asks for; 64% of posts state no number.
- Most rupee figures in job-board posts are Glassdoor estimates, not employer-stated pay, so no rupee median is reported.
- Sources over-represent US AI-native companies (ATS) and Indian services firms (Naukri, Instahyre).
