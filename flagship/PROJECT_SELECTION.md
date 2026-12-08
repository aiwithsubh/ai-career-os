# Flagship selection (Phase 3)

Inputs: `research/market-problems.md` (P1–P6), `research/jd-analysis.md` (the 13-skill core), the budget (≤ ₹1,000) and the free tiers verified on 2026-11-29 (see §4).

## 1. Top 3 candidates
- **C1 ShipReady.** A pre-deployment quality gate for RAG assistants. You give it documents and a few test questions. It builds the RAG bot, auto-generates more test questions, then runs evals: retrieval hit-rate, faithfulness, answer relevance, PII leakage, prompt-injection resistance, and cost/latency. The output is a **ship / don't-ship scorecard**, plus a live operations dashboard. It solves P1 and folds in P3, P4 and P5.
- **C2 RAG Doctor.** It diagnoses *why* a RAG answer failed (chunking, embedding or query) and suggests a fix. It solves P2.
- **C3 SafeRAG Gateway.** A proxy in front of any RAG bot that redacts PII and blocks prompt injection, with a test suite. It solves P4.

## 2. Scoring (1–5 each; weighted out of 100)
| Criterion | Weight | C1 ShipReady | C2 RAG Doctor | C3 SafeRAG |
|---|---|---|---|---|
| Real, evidenced market problem (quality = #1 blocker; evals 52% vs observability 89%) | 20 | 5 | 4 | 3 |
| Maps onto the core skills (Python, APIs, LLM APIs, agents/MCP, evals, security, integrations) | 20 | 5 | 3 | 3 |
| Realistic for a beginner in 30 days | 20 | 4 | 2 | 4 |
| RAG is a meaningful component (required) | 10 | 5 | 5 | 3 |
| Runs on free tiers + ≤ ₹1,000 | 10 | 4 | 4 | 5 |
| Open-source potential for 100+ stars | 10 | 4 | 3 | 3 |
| Demoable in 2 minutes | 10 | 5 | 3 | 4 |
| **Weighted total** | 100 | **92** | 67 | 70 |

(Weighted total = Σ weight × score / 5.)

## 3. Decision: **C1 ShipReady**
**Problem → solution → why it gets you hired**
1. **Problem:** enterprises can't prove a RAG assistant is accurate and safe before launch. Quality is the top production blocker (LangChain survey, 32%), and only 52% of teams run evals.
2. **Solution:** a self-hostable tool that turns *your documents + 10 questions* into an evaluated RAG bot and a one-page ship-readiness report. It includes PII and prompt-injection tests, cost and latency, model-swap regression, and a live dashboard of every operation.
3. **Why it gets you hired:** it's exactly what an FDE or AI Solutions Engineer does in week one at a customer: deploy RAG on the customer's data, prove it works, show the numbers to a non-technical buyer. It exercises the 7 non-negotiable core skills, and your sales background makes the "report for the buyer" part credible.

**Why not just use promptfoo or Langfuse?** They're excellent *engineer* tools: libraries and self-hosted platforms. ShipReady is opinionated and end-to-end, and its output is a stakeholder-readable verdict. It can export promptfoo-compatible test cases instead of competing with promptfoo. (The gap table is in the flagship README.)

**Demo data:** the **GitLab Handbook**, a large public company handbook (HR, security, engineering policies), so the demo is a realistic "employee policy assistant". The license is to be confirmed on Day 8 before ingesting; if it's unsuitable, fall back to the FastAPI docs (MIT).

## 4. Stack and cost (every free-tier claim fetched 2026-11-29)
| Need | Choice | Free-tier evidence | Trade-off |
|---|---|---|---|
| LLM (answers + judge) | Gemini 2.5 Flash / 3.8 Flash (free tier) | https://ai.google.dev/gemini-api/docs/pricing: input "Free of charge" on the free tier; free-tier content is "used to improve our products" | Demo only; never send private data. Rate limits apply. |
| Fallback LLM | Groq `openai/gpt-oss-20b` | https://console.groq.com/docs/rate-limits: 30 RPM, 1K RPD, 200K TPD | Low daily cap |
| Embeddings | Gemini Embedding (free tier) | same pricing page | Same data caveat |
| Vector store | Week 1: plain NumPy (learn the idea) → Week 3: Postgres + pgvector on **Neon Free** | https://neon.com/pricing: "Free plan" exists | Free plan size limits not captured (`UNVERIFIED`); the demo corpus is small |
| API server | FastAPI on **Render Free web service** | https://render.com/docs/free: free web services; "spins down" after 15 min idle; ~1 min to wake; 750 free hours/month; ephemeral disk | Cold start of ~1 min, so open it before an interview |
| Dashboard | Streamlit on **Streamlit Community Cloud** | https://docs.streamlit.io/deploy/streamlit-community-cloud (free hosting for public GitHub repos) | Public repo required |
| CI | GitHub Actions | Phase 6 check: GitHub's billing docs page (`UNVERIFIED` until then) | none |
| Roadmap site | GitHub Pages | Phase 6 check: GitHub Pages docs | none |
| **Not used** | Hugging Face Spaces | https://huggingface.co/docs/hub/spaces-overview: "creating a Space that runs on compute (Gradio or Docker) requires a paid plan" | Would cost money |
| **Not used** | Render Free Postgres | "expire 30 days after creation" | Would vanish before interviews |

**Planned spend: ₹0.** The ₹1,000 is held as a reserve, used only if free Gemini limits break the live demo (then ~₹500 of paid Gemini Flash credit). Itemised in `VERIFICATION.md`.

## 5. Progressive build: one feature a day, one release a week
*(Restructured 2026-11-29. Earlier this section listed eight modules, M0–M7; the same scope is now split into 25 daily features and five weekly releases.)*

Every feature is a GitHub issue in a release milestone on aiwithsubh/shipready. Merging its pull request closes the issue, and `ROADMAP.md` regenerates itself (shipped / shipping now / next / later). The full list with "done when" checklists is in `roadmap-site/45/data/features.json`; the daily loop and release checklist are in the repo's `docs/RELEASING.md`.

| Release | Due | Features (one per day) | Core skills practised |
|---|---|---|---|
| v0.1.0 AI Document Pipeline | Day 6 (Sun 13 Dec) | F01 project setup · F02 chunking · F03 document loader · F04 first Gemini call | Python, Git, testing, LLM APIs |
| v0.2.0 Reliable LLM Core | Day 13 (Sun 20 Dec) | F05 JSON + retries + Groq fallback · F06 cost logging · F07 embeddings + index · F08 retrieval | Pydantic, reliability, embeddings, vector maths |
| v0.3.0 Grounded RAG Engine | Day 20 (Sun 27 Dec) | F09 FastAPI app + cited answers · F10 Notion ingestion · F11 LLM gateway (routing, fallback, circuit breaker, rate + cost limits) · F12 deploy to Render (live Thu 24 Dec) | APIs, integrations, reliability, cloud |
| v0.4.0 Go-Live Evaluation Suite | Day 27 (Sun 3 Jan) | F13 hit@k · F14 LLM judge · F15 report + one-page go-live brief · F16 customer pilot + security questionnaire | Evals, customer communication |
| v0.5.0 Pilot-Ready Agent Toolkit | Day 34 (Sun 10 Jan) | F17 injection pack · F22 triage agent on a hand-built harness · F23 MCP server · F20 Postgres + pgvector | Guardrails, agents, harness engineering, MCP, SQL |
| v1.0.0 Production AI Deployment Kit | Day 45 (Thu 21 Jan, launch day) | F28 multi-agent orchestration · F26 TypeScript customer UI · F29 nightly evals on AWS · F24 docker compose + CI · F19 traces + Streamlit ops dashboard · F18 PII redaction · F27 hybrid search + reranker · F30 Slack app · customer #2 pack · top fixes requested by real users | Orchestration, TypeScript, AWS, Docker, CI/CD, observability, privacy, retrieval, integrations |
| Later | after 21 Jan | Model-swap comparison, PR-check GitHub Action, more providers, versioned eval sets, multi-tenant keys, PDF ingestion, incremental ingestion | (labelled `later` on GitHub) |

**Now following the 45-day plan, restarted 2026-12-08: Day 1 was done on Sat 5 Dec, Day 2 is Wed 9 Dec, launch day Thu 21 Jan 2027** (every Day N from 2 on is 8 Dec + N − 1). It runs as a simulated customer engagement: every feature is a ticket from the customer (Kestrel Bank, fictional, on public-domain CFPB data; then Larkspur Health on MedlinePlus) or the engineering manager. ([roadmap](https://aiwithsubh.github.io/ai-career-os/45/)). It is built from 10,137 AI job posts (`research/market/`): agents, MCP, multi-agent orchestration, a TypeScript UI and AWS land before the January hiring push; Day 15 is an LLM gateway; Streamlit is used for internal tools; setup is spread over Days 1–2. The table above shows the 45-day releases; the notes below record the earlier 40-day versions.

**Extended 2026-12-01 to 37 days (Wed 2 Dec 2026 – Thu 7 Jan 2027).** Six depth days (Days 6, 11, 17, 24, 28, 36) add no feature: they cover what the builds use in more depth (classes, type hints, HTTP, async, cosine maths, recursion, Cohen's kappa, SQL, percentiles, pgvector indexes, pandas, LLM internals, team Git), then test it with a timed live drill (no AI, no notes). Every day ends with "Explain it" interview questions answered out loud. Same 25 features and final scope; releases moved so each lands on a real Sunday.

**Updated 2026-12-01 to 40 days (ends Sun 10 Jan 2027).** 25 Dec, 31 Dec, 1 Jan and 5 Jan are light days (about 2 hours each, no feature). The Christmas depth day's SQL and percentile lessons moved to Days 27–28, so 5 depth days remain (6, 11, 17, 28, 39). Features from those dates moved 2–3 days later, and F22–F23 moved from v0.5.0 to v1.0.0. Every day now states its LEARN and BUILD time, worked out from the length of its resources (course lengths from each course's own page).

**Updated 2026-12-01: Day 0 setup on Wed 2 Dec; Day 1 is Thu 3 Dec; last day Mon 11 Jan.** Sundays and holidays kept their dates and the other days moved one slot later, so each release ships one feature less and the next one picks it up (v0.1.0 no longer includes the first LLM call). Day 40 (Mon 11 Jan) is the interview deep-dive day after the v1.0.0 launch. Every day except Sundays has one Exercism Python exercise, in prerequisite order so each is unlocked in learning mode.

**Reframed 2026-11-29 as a pilot-to-production kit.** Evals are asked for in 70% of Applied AI and 45% of FDE posts but only 11% of Solutions Engineer posts, which ask for demos (81%), enterprise integrations (62%) and proofs of concept (43%) (our 696-post data, `research/market-problems.md`, validation section). So F10 became Notion ingestion, F16 a customer pilot demo, F15 adds a buyer go-live brief, and model-swap comparison moved to Later.

**Why it changed:** a live public API by Day 16 (v0.3.0), so applications from Week 2 carry a working link. A weekly tagged release with notes and a demo is the unit a reviewer actually reads; the daily issue/PR trail shows how the work happens. Daily ships must be real changes: recruiters discount padded contribution graphs ([kairne.dev](https://www.kairne.dev/blog/github-contribution-graph-recruiters)).

## 6. Distribution plan (aiming for 100+ GitHub stars; a target, not a promise)
- **README hook:** "Is your RAG bot safe to ship? Point ShipReady at your docs and get a scorecard in 5 minutes." Then a demo GIF above the fold and a one-command quickstart (`docker compose up`).
- **Launch channels:** LinkedIn build-in-public posts (weekly from Week 1, launch post on Day 39), Show HN, r/LocalLLaMA, r/Rag, r/MachineLearning (weekend self-promo thread), Dev.to article on "How I evaluated a RAG bot before shipping it", and an MCP-server directory listing (M6).
- **Hooks for stars:** an MCP server, promptfoo-compatible export, and a "test your own bot via API URL" mode, so people can use it without adopting the whole tool.
- **Honest note:** stars depend on reach. The plan gives the best odds, but 100+ in 30 days is not guaranteed.
