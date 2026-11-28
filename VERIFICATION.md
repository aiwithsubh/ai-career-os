# Verification report (Phase 6), run 2026-11-29

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | JDs actually analysed; CSV row count matches | ✅ **696 unique postings**; `research/jds/jds.csv` has 696 data rows. 933 title matches → 824 after the relevance filter → 696 after dedupe. | `scripts/analyze_jds.py` output; `research/jd-analysis.md` §1 |
| 1b | "200+ *early-career* JDs" | ⚠️ **Not met as literally worded.** Only 28 postings *explicitly* accept 0–1 years, with 248 "possible". No padding was done. | `jd-analysis.md` §1–2 |
| 2 | Every resource link re-checked | ✅ **47 / 47** verified on 2026-11-29 (YouTube via oEmbed plus video length from the watch page; other links fetched). 3 bad candidates were replaced: one dead CS50P link, one 14-hour course, one moved Presidio URL. | `scripts/verify_resources.py`; `roadmap-site/data/resources.json` |
| 3 | Salary, program and pricing claims have source URLs | ✅ Each claim in the research/strategy docs carries its URL. Blog salary guides and the Glassdoor snippet are explicitly labelled `UNVERIFIED` and not used as evidence. | `jd-analysis.md` §5, `programs.md`, `PROJECT_SELECTION.md` §4 |
| 4 | Tool spend ≤ ₹1,000 beyond Claude Pro | ✅ **Planned spend ₹0** (itemised below) | below |
| 5 | Site builds and deploys; curriculum links clickable; mobile | ✅ Live at **https://aiwithsubh.github.io/ai-career-os/**: 30 day modules, 47 resource links (all `target=_blank`), 30-day tracker. At 375px width there's no horizontal overflow and no console errors. | Checked in the in-app browser, locally and on the live URL |
| 6 | Flagship repo: README, tests, CI, Dockerfile, deploy guide | ✅ **Scaffold**: https://github.com/aiwithsubh/shipready has README (with market-gap table), DEPLOY.md, 6 tests passing, CI green (lint + tests + Docker build), Dockerfile (builds locally and in CI), MIT license. ⚠️ The *features* (RAG, evals, dashboard, live deploy) are built by you on Days 1–30. That's the learning plan, so they don't exist yet. | GitHub Actions "CI success"; local `pytest` 6 passed |
| 7 | `CLAUDE.md` updated | ✅ Updated with all decisions and next actions. **It's kept local-only** (git-ignored) because it holds your runway and salary target. | `CLAUDE.md` |

## Spend (beyond Claude Pro + Google AI Pro, which you already pay for)
| Item | Cost | Source / note |
|---|---|---|
| Gemini API (Flash models + embeddings, free tier) | ₹0 | https://ai.google.dev/gemini-api/docs/pricing ("Free of charge" on the free tier) |
| Groq API (gpt-oss-20b, free plan) | ₹0 | https://console.groq.com/docs/rate-limits (30 RPM / 1K RPD / 200K TPD) |
| Render free web service | ₹0 | https://render.com/docs/free |
| Neon Postgres free plan | ₹0 | https://neon.com/pricing |
| Streamlit Community Cloud | ₹0 | https://docs.streamlit.io/deploy/streamlit-community-cloud |
| GitHub Actions (public repos) | ₹0 | GitHub docs: "Public repositories: This usage remains free." |
| GitHub Pages | ₹0 | GitHub docs: published sites ≤ 1 GB, soft 100 GB/month bandwidth |
| Domain | ₹0 | Using github.io, as you asked |
| **Total planned** | **₹0** | Reserve: up to ₹1,000 of paid Gemini credit only if free-tier limits break a live demo |

## Left UNVERIFIED or not done, and why
- **LinkedIn, Naukri (bulk), Wellfound, YC Work at a Startup:** these block bot scraping or need a login, and the safety check blocked scraping attempts. India-HQ startups on other ATS systems are under-represented. One Naukri sample (25 listings) came from the JobSpy MCP.
- **Levels.fyi ML/AI page:** returned 403, so only the general entry-level SWE Bengaluru page is cited.
- **Exact INR pay for AI-native India roles:** no posting states it, so "₹25L+ at Tier A" is judgement.
- **Neon free-plan storage and compute limits:** the plan exists, but its exact quotas weren't captured.
- **Gemini free-tier rate limits (RPM/RPD) per model:** not captured. Check https://ai.google.dev/gemini-api/docs/rate-limits on Day 4.
- **GitLab Handbook license** for the demo corpus: to be confirmed on Day 8 (fallback: FastAPI docs, MIT).
- **Ema "AI Resident" eligibility text:** not fetched.
- **Article reading times:** computed from page word count, so they're rough for JavaScript-heavy docs pages.
- **Flagship live API URL and dashboard URL:** placeholders until v0.2.0 (Day 13, API) and v0.4.0 (Day 27, dashboard), by design.
- **100+ GitHub stars:** a goal with a distribution plan, not a guarantee.
