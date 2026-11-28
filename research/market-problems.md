# Market problems enterprise AI teams actually report (2026-11-28)

## Evidence sources used
1. **The 696 job descriptions** (`research/jds/problem-mentions.json`, computed by regex over the full JD text). Hiring language shows what companies are paying people to fix.
2. **LangChain "State of Agent Engineering"** (June 2026, 1,300+ respondents): https://www.langchain.com/state-of-agent-engineering
   - "57% of respondents having agents in production"
   - "Quality is the production killer, with 32% citing it as a top barrier"
   - "Nearly 89% of respondents have implemented observability for their agents, outpacing evals adoption at 52%"
   - "Cost concerns dropped from last year"
3. **Hamel Husain, "Your AI Product Needs Evals"**: https://hamel.dev/blog/posts/evals/. A practitioner method: unit tests, then human and LLM-judge evals, then A/B tests, plus logging traces and evaluating RAG.
4. **OWASP GenAI Security Project**, LLM Top 10 (2025 and 2026 editions) and the Agentic Top 10 (2026): https://genai.owasp.org/llm-top-10/
5. **Anthropic, "Building effective agents"** (Dec 2024): https://www.anthropic.com/engineering/building-effective-agents. Covers when and when not to use agents, frameworks vs. direct API calls, and workflow patterns.
6. **Existing open-source tools** (GitHub API, fetched 2026-11-28, stars | license):
   - Observability and evals: langfuse/langfuse 37,951 · comet-ml/opik 23,521 · Arize-ai/phoenix 12,468 · Helicone 6,294 · truera/trulens 3,704
   - Evals and testing: promptfoo 27,785 (MIT) · confident-ai/deepeval 19,718 · ragas 16,447 · Giskard 5,974
   - Guardrails and PII: guardrails-ai 7,648 · NVIDIA NeMo Guardrails 7,599 · presidio 12,101 (MIT)
   - Gateway: BerriAI/litellm 64,075

## How often each problem appears in the 696 JDs
| Problem | % of JDs | Example JD |
|---|---|---|
| Enterprise integration / deploying into customer systems | 65.8% | https://jobs.ashbyhq.com/Abridge/097490e8-48c6-46e3-a0ce-882151fb4fa2 |
| Agent reliability / production-grade | 65.4% | https://jobs.ashbyhq.com/Abridge/c7f09dee-07ca-444f-803d-961e7f88056b |
| Observability / tracing / debugging | 31.3% | https://jobs.ashbyhq.com/amplitude/326944c1-7623-4ae4-bd92-fc0cc5b8b503 |
| Cost / latency | 29.2% | (same Abridge posting as above) |
| LLM evaluation / evals | 26.7% | https://jobs.ashbyhq.com/Abridge/03a3231f-8361-405e-87a6-192d710ca912 |
| RAG / retrieval quality | 23.6% | https://jobs.ashbyhq.com/Abridge/19598f60-fead-402a-b41e-b8bd9a2ff05d |
| Security / PII / guardrails | 16.2% | https://job-boards.greenhouse.io/assemblyai/jobs/4752670005 |
| Hallucination / grounding | 11.9% | https://job-boards.greenhouse.io/anthropic/jobs/5445760008 |
| Prompt / model regression testing | 6.8% | https://job-boards.greenhouse.io/anthropic/jobs/5483945008 |

(Broad words like "integrate" and "production" inflate the top two rows. Read them as "very common", not exact.)

## Candidate problems
| # | Problem | Who suffers | Existing tools and their gap (my assessment) | Beginner can ship a credible version in 30 days on ≤ ₹1,000? |
|---|---|---|---|---|
| P1 | **No evals before deploying RAG/agents.** Teams can't prove quality, and quality is the top blocker (32%). Evals adoption is 52% vs. 89% for observability. | FDEs and applied-AI engineers at every enterprise rollout; the enterprise buyer who must sign off | promptfoo/deepeval/ragas are libraries for engineers. Langfuse/Phoenix/Opik are platforms you self-host or pay for. **Gap:** none gives a non-engineer stakeholder a one-page "is this RAG bot safe to ship?" report built from *their* documents with *their* questions. | **Yes.** It's a RAG app plus an eval harness plus a report. The core is Python, LLM APIs and evals, the exact top skills. |
| P2 | **RAG retrieval quality**: wrong chunks, so answers are wrong or hallucinated | Anyone deploying "chat with your docs" | ragas measures this; vector DBs index. **Gap:** diagnosing *why* retrieval failed for a given question (chunking vs. embedding vs. query) is manual. | Partly. You can measure and visualise it; fixing it automatically is research-level. |
| P3 | **Observability: what did the agent do, what did it cost** | Ops and finance owners of AI features | Langfuse (38k★), Helicone and Phoenix already do this well. **Gap is small.** Competing head-on is pointless. | Yes to build, **no** to stand out. Use it as a feature inside P1, not as the product. |
| P4 | **PII leaking into prompts/logs; prompt injection** (OWASP LLM Top 10) | Regulated enterprises (finance, health, HR/recruitment) | presidio, guardrails-ai, NeMo. **Gap:** packaging them as a drop-in pre-flight check with a test suite that *proves* the guardrails work. | Yes, as a module (PII redaction plus injection test cases). |
| P5 | **Prompt / model regression** when a provider updates a model | Teams with prompts in production | promptfoo does this well (MIT, 27.8k★). **Gap is small.** | Yes, as a feature (re-run the eval set on model swap). |
| P6 | **Integrating AI into enterprise systems** (CRM, SSO, ticketing) | Every FDE job | Mostly bespoke work; MCP servers and connectors are emerging (Composio etc.) | Credible only as a demo connector (e.g. Google Sheets/Slack webhook). Hard to make "production-grade" alone. |

## Conclusion feeding Phase 3
- The evidence points to **P1 (evaluation / ship-readiness of RAG and agents) as the core**, with P3, P4 and P5 folded in as features.
- It's the problem that is (a) most cited as the blocker, (b) least adopted, so there's a real gap, (c) most aligned with the top JD skills, and (d) RAG-centric by nature.
- The crowded parts (observability dashboards, model gateways) should be *used* (Langfuse-style traces, LiteLLM-style routing ideas), not rebuilt as the headline.
