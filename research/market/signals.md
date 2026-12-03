# Skill and hiring signals from posts and articles (collected 2026-12-03)

Qualitative evidence to sit next to the job-post counts. Each item names its source; figures quoted second-hand are marked.

## Published analyses of job postings

| Source | Sample | Finding |
|---|---|---|
| Axial Search, "Inside the AI Engineering Job Market" (updated 13 Oct 2026), https://axialsearch.com/insights/ai-engineering-jobs | 43,480 US AI-engineering postings since Jan 2026 | Python 62%, cloud 55%, foundation models 51%; observability and RAG next. 66% individual-contributor roles; 28% of postings from professional-services firms, 47% from 10,000+ employee enterprises. "A portfolio of shipped systems carries more weight than the credential." |
| Andrew Ng, "The AI Engineering Skills Map" (14 Aug 2026), https://www.linkedin.com/pulse/ai-engineering-skills-map-andrew-ng-m479c | 10,000+ postings + interviews with hiring managers and recruiters | Four most important skills: (1) building and deploying AI applications, with "disciplined evals and error analysis loops" at the core; (2) software-engineering fundamentals (trade-offs, security, testing, data stores); (3) using coding agents; (4) shaping the build. His follow-up on X: evaluation-driven development is "the most important trait" that separates people great at building AI systems (https://x.com/AndrewYNg/article/2090840747738374568, snippet only). |
| PwC 2026 Global AI Jobs Barometer, https://www.pwc.com/gx/en/issues/artificial-intelligence/job-barometer/2026/2026-global-ai-jobs-barometer-full-report.pdf | 1bn+ job ads | (search snippet, not read in full) Entry-level jobs exposed to AI increasingly ask for traditionally senior capabilities: 52% of new skills. |
| Northeastern University, "AI in the Hiring Room" (1 Nov 2026) | 8,174 US hiring decision makers | (second-hand, via a LinkedIn post by Kumaresh Bhuyan) 26% hiring fewer entry-level people vs 7% more; 54% use AI to screen CVs; 46% do not look for AI skills at all. UNVERIFIED (report not opened). |
| Weekday, "AI Engineer Salary in India 2026" (Oct 2026), https://www.weekday.works/post/ai-engineer-salary-in-india-2026 | salary guide (method not stated) | Fresher AI engineer ₹8–14 LPA total comp (₹14–28 LPA at top product companies); 2–4 yrs ₹22–38 LPA; Bengaluru AI/ML average ₹26–36 LPA; IT services freshers ₹4–7 LPA. Biggest pay lever named: hands-on LLM work (RAG, fine-tuning, evaluation, production deployment). |
| Quess Corp, India AI Workforce Analysis Report, https://www.quesscorp.com/reports-pdf/India-AI-Workforce-Analysis-Report.pdf | 350k AI-skill job postings, last 90 days (snippet) | PDF is 12 MB and could not be read; only the snippet ("structural gap of ~900K") is known. UNVERIFIED. |

## LinkedIn hiring posts (user's LinkedIn session, past month, read 2026-12-03)

- **Dodge AI** (Bengaluru, HSR; backed by Accel and Google): Forward Deployed Engineer 2–3+ yrs **₹25–40L CTC**, Senior FDE 4–5+ yrs ₹40–50L, FDE intern (final year) ₹1–1.5L/month. On-site 6 days. Applications close 6 Dec.
- **SpaceX**: "Forward Deployed Engineer, India", Bengaluru (verified job post).
- **Finoco AI** (debt-market AI): Senior FDE, 4–7 yrs, Mumbai/Gurgaon/Bengaluru; asks for production AI systems, data pipelines, agent memory, enterprise integrations, working directly with customers.
- **CallKaro AI** (Gurgaon): FDE – Voice AI, freshers, 6-month internship ₹25k/month, PPO ₹7–8 LPA; skills: Python, LLMs, prompt engineering, API/CRM integration, dashboards, production debugging.
- **Wipro AI-Native Business & Platforms**: FDEs in India & US, 5–12 yrs, agentic AI + GenAI + cloud + customer ownership. **LTM**: "FDE" roles that are really AWS/Java full-stack, 5–20 yrs.
- **Lever AI** (Bengaluru, angel-funded): founding engineers; work = MCP servers, agent harnesses, browser automation, Kubernetes, directing coding agents, scoping customer pilots, sitting in enterprise deals.
- **FiduraAI** (Mumbai/Bengaluru): Founding Engineer SDE1/SDE2, up to 3 yrs or final-year interns; "solid fundamentals in DSA, APIs and full-stack".
- An ML Research Engineer post (Bengaluru, via a recruiter) asks for PyTorch/JAX, RAG, RL, LoRA, implementing papers, 2+ yrs.

**Pattern:** Indian AI startups open FDE / founding roles to 0–3 yrs and final-year students; services firms use the same "FDE" title for 5–20 yr enterprise roles. Startup posts repeat four things: Python + APIs, LLM/agents (MCP, tool use), customer-facing delivery, and ownership. DSA appears in founding-engineer SDE posts.

## X / practitioner posts

- vas (@vasuman), "Forward Deployed Engineering 101" (May 2026), https://x.com/vasuman/article/2057177266984226892 (snippet): evals prove value to a skeptical customer; build a golden set by starting with 20 real queries and labelling the ideal output yourself.
- Uber Engineering (23 Nov 2026), https://x.com/UberEng/status/2125008806249930999 (snippet): evaluates ~1M agent "skill" invocations a month; trajectory evals.
- Eyad (@eyad_khrais), "How to become an applied AI engineer" (snippet): "the AI engineer has to build a measurement layer around the agent."
- A LinkedIn post shared by the user (Kalpit Borkar, Founding AI Research Engineer): Python properly (classes, async, types, FastAPI), LLM fundamentals, RAG (hybrid search, reranking), agents/MCP, fine-tuning basics, evals, cost/latency, serving (vLLM/Ollama/Docker), LLMOps, AI security.

## Wellfound (user's logged-in session; 675 posts, page 1 of each search) — see wellfound_summary.json

- India AI/ML engineer posts: 90; 13 accept 0–1 yrs, 34 ask 2–3 yrs. Stated ranges span ₹5–60L; many ₹20–45L ranges for 2–4 yrs.
- India FDE posts: 10, ranges ₹6–14L up to ₹25–50L; none for 0–1 yrs.
- India founding-engineer posts: 20; ranges up to ₹40–75L and ₹50–70L (senior), 3 accept 0–1 yrs.

## LinkedIn Jobs sample (user's LinkedIn session, "AI engineer Bengaluru", past month, first 50 of 99+ results, 2026-12-03)

- 8 of 50 are **Forward Deployed Engineer** titles: Refold AI, Isomorph AI, BT Group ("Forward Deployed AI Engineer"), Whatfix ("Forward Deployed Engineer-AI"), Recruiterflow, TerraTern ("AI FDE"), InCommon.
- 3 founding roles: Luckd (Founding AI Engineer), Isomorph AI ×2 (one shows **₹36L–₹1Cr/yr**).
- Solutions-type: IBM "Technical Consultant – AI Integration", "AI Solution Engineer" (The Career Company, **₹18L/yr**), Dover India "AI Solution Engineer".
- The rest are "AI / GenAI / Agentic AI Engineer" at product companies and GCCs (MRI Software, Docusign, eBay, BNP Paribas, HP, HPE, Texas Instruments, Sandisk, Ecolab) and services firms (Wipro "AI Engineer L1", HCLTech, Persistent, UST, Ascendion).
- LinkedIn's job search shows titles, not full descriptions, so these 50 are counted in this note only, not in the 5,000-post skill tables.
