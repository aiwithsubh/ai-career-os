# Early-career FDE / Applied-AI / AI-engineering tracks (verified 2026-11-28)

**Method:** `scripts/find_programs.py` scanned every job title, not just AI titles, on the 158 live Greenhouse/Lever/Ashby boards. It looked for new grad, graduate, residency, fellowship, apprentice, early career, university, junior and associate titles. It found 208 titles. I removed non-engineering ones and then read the key postings' text. Raw list: `research/programs_raw.json`.

**Your eligibility filter:** B.Tech 2025 graduate · Bengaluru or remote only · no visa.

## Verdict on "few exist"
**Confirmed, with nuance.**
- *Explicit* new-grad **FDE** tracks exist at Palantir, Composio, Giga, Legora and LangChain, and they are open now.
- But all of them are on-site in the US, UK or Seoul, and Palantir's are also tied to graduation year.
- I found **one** structured graduate program in Bengaluru with deployment/consulting work: **Celonis Galaxy**.
- I found **zero** remote new-grad FDE or AI-engineer tracks open to India.

## A. Open, and you are plausibly eligible
| Company / program | Link | Eligibility (quoted or summarised from the posting) | Location | Pay |
|---|---|---|---|---|
| **Celonis: Associate Technology Consultant, Galaxy Graduate Program** | https://job-boards.greenhouse.io/celonis/jobs/8203121003 | "A recent graduate (or final year student)" in CS/Data/Engineering; a 12-month program that develops grads into "Services professionals". The role text describes the "Discover-and-Build" journey for customers, which is close to deployment engineering. | Bangalore, India (hybrid) | Not stated |
| **Lyzr: Solutions Architect – Applied AI – India** | from `jds.csv` (Lyzr, Ashby) | 1+ yrs mentioned; Series A enterprise-agent company | India | Not stated |
| **Ema: Solutions Engineer** | https://jobs.ashbyhq.com/ema/5224df3c-9bef-406d-8b0c-381f2055c6c4 | ~2 yrs mentioned; Ema builds "AI Employees" (the same pitch as auttomat) | Bengaluru / Remote | Not stated |
| **Canonical: Graduate Software Engineer (Ubuntu)** | https://job-boards.greenhouse.io/canonical/jobs/8379825 | "hiring 2026 and 2027 Graduate Software Engineers"; "Globally remote"; CS/STEM degree. Not an AI role, and you're a 2025 grad, so eligibility is **borderline**. Apply only as a fallback. | Remote, worldwide | Not stated |

## B. Open, but you are NOT eligible (and why)
| Program | Link | Blocker |
|---|---|---|
| Palantir Forward Deployed SWE, New Grad (several) | https://jobs.lever.co/palantir/2e6b0ac8-83e9-4be5-a3aa-cf319f751728 | "Must be graduating in December 2026 or Spring 2027"; US/UK/Seoul on-site. Pay $135k–$145k. |
| Anthropic Fellows Program (3 tracks) | https://job-boards.greenhouse.io/anthropic/jobs/5183051008 | Remote only in "the UK, US, or Canada"; "not currently able to sponsor visas for fellows". Research track. Stipend $4,615/week, 4 months, Jan 2027 start. |
| Perplexity MTS (New Grad) / Early Career / Research Fellowship | https://jobs.ashbyhq.com/Perplexity/5a4cec8b-5688-497c-a5ec-884f75d09511 | San Francisco; elite CS bar ("extremely competitive") |
| Composio FDE (New Grad) | https://jobs.ashbyhq.com/composio/f83a19a0-8188-4100-9dd5-b259efb342e6 | SF. *Composio also has a Bangalore team. See their Bangalore MTS role in `jds.csv`.* |
| LangChain Deployed Engineer (Early Career, SF) | https://jobs.ashbyhq.com/langchain/0f35c8e1-9318-411d-929b-04c60e6d8522 | SF; still asks "1-3 years"; $160K–$185K |
| Sierra Software Engineer, Agent (New Grad 2027) | https://jobs.ashbyhq.com/Sierra/149f368c-52d5-408f-ba26-ad888f318a00 | SF/London/Singapore; 2027 grads; $160K–$190K |
| Giga FDE I/II, Legora Junior/Mid FDE | in `jds.csv` | US on-site |
| Databricks "Associate Forward Deployed Engineer" | https://databricks.com/company/careers/open-positions/job?gh_jid=8907988002 | **Despite the title, it requires "2+ years"**; US |
| Celonis Orbit Program (Associate Applied AI Value Engineer) | in `programs_raw.json` | Madrid/Munich/US |
| Ema AI Resident | in `programs_raw.json` | SF Bay Area / UK remote. Eligibility text not fetched (`UNVERIFIED`). |
| Scale AI "Human Frontier Collective" fellowships | in `programs_raw.json` | US/UK/Canada; expert-contractor roles |

## C. Not verified this session (could not fetch)
- YC Work at a Startup, Wellfound and LinkedIn need a login or block bots, so I made no claims from them.
- Indian big-tech campus/new-grad programs (Google, Microsoft, Amazon India) aren't on these ATS boards and weren't verified. They're also SWE tracks, not FDE.
