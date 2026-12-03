"""
build_45.py — build the separate 45-day roadmap's data (roadmap-site/45/data) from the 40-day plan.

The 40-day roadmap (roadmap-site/, scripts/*.py) is never modified. This script:
  1. copies Days 0-25 unchanged from the 40-day plan (evals F13-F17 on Days 19-24 stay exactly as they are),
  2. re-sequences Days 26-45 so the most-asked skills land before the January hiring push,
  3. writes roadmap-site/45/data/curriculum.json and features.json.

Why this order (research/market/summary.json, 10,137 AI job posts, 2026-12-03):
  Agents / tool use / MCP   58% of AI Engineer posts, 44% of FDE posts  -> Days 26, 27, 33 (was 35-36, 43)
  TypeScript                46% of FDE posts                           -> Day 35 (was 41)
  Cloud (AWS / GCP / Azure) 29-36% of posts                            -> Day 36 (was 44)
  Integrations              27% of FDE, 36% of Solutions Engineer posts-> Day 44 Slack app (new)
  Streamlit dashboard       not asked for in the data                  -> folded into F19 (/stats + ops panel)
  Traces, PII, hybrid search-> Week 7 (Days 41-43), after launch

Run order:  python3 scripts/r45/build_45.py
            python3 scripts/r45/verify_resources_45.py
            python3 scripts/r45/plan_day_times_45.py
"""
import copy
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = ROOT / "roadmap-site" / "data"
DST = ROOT / "roadmap-site" / "45" / "data"

curriculum = json.loads((SRC / "curriculum.json").read_text())
features = json.loads((SRC / "features.json").read_text())
old = {d["day"]: d for d in curriculum["days"]}


def week_of(day):
    """Same week numbers as the 40-day plan for Days 0-40; Days 41-45 are week 7."""
    return old[day]["week"] if day in old else 7


def exercism(slug, why):
    return {"slug": slug, "why": why, "url": f"https://exercism.org/tracks/python/exercises/{slug}"}


def feature_day(new_day, from_day, **changes):
    """Move the feature built on `from_day` of the 40-day plan to `new_day`; the job-hunt slot stays with the date."""
    d = copy.deepcopy(old[from_day])
    d.update(changes)
    d["day"] = new_day
    d["week"] = week_of(new_day)
    d["job_hunt"] = old[new_day]["job_hunt"] if new_day in old else "5 applications + 5 outreach"
    d["deliverable"] = re.sub(r"learning-log/day-\d\d\.md", f"learning-log/day-{new_day:02d}.md", d["deliverable"])
    d.pop("times", None)
    d.pop("schedule", None)
    return d


def new_day(day, **fields):
    d = {"day": day, "week": week_of(day), "job_hunt": old[day]["job_hunt"] if day in old else "5 applications + 5 outreach"}
    d.update(fields)
    return d


days = {n: copy.deepcopy(old[n]) for n in range(0, 26)}  # Days 0-25: unchanged (incl. evals F13-F17)

# Cross-references to the dropped Streamlit dashboard (F21); the eval feature F15 itself is unchanged.
days[0]["build"] = days[0]["build"].replace(
    "Neon, Streamlit Community Cloud, UptimeRobot and DeepLearning.AI (for the 3 short courses)",
    "Neon, UptimeRobot, DeepLearning.AI (for the 4 short courses) and a free Slack workspace (Day 44); AWS needs a card, so create it only when you reach Day 36")
days[21]["build"] = days[21]["build"].replace("and the dashboard shows them from Day 29", "and the demo UI shows the latest score from Day 35")

# ---------------- Week 5: agents, MCP and a real database ----------------
days[26] = feature_day(26, 35, goal="Agents and tool use: triage your failed eval cases",
                       topics=["Workflows vs agents", "Function calling"],
                       exercism=exercism("robot-simulator", "A loop that reads commands and changes state: the core of every agent."))
days[27] = feature_day(27, 36, goal="MCP server: use ShipReady from any AI client",
                       topics=["What MCP is: servers, clients, tools", "Building an MCP server"],
                       exercism=exercism("circular-buffer", "A fixed-size queue: the kind of structure tools and servers use for recent requests."))
days[28] = copy.deepcopy(old[28])
days[28]["build"] = ("No new feature today. 1) LEARN. 2) LIVE DRILL (no AI, 45 min): write, from memory, the SQL for an "
                     "eval_results table (create table, insert, 3 reporting queries: average score per run, failures per "
                     "category, slowest cases). 3) Compute p95 by hand for 20 latency numbers, then check it with "
                     "statistics.quantiles. 4) Load your eval results into a pandas DataFrame, group by run and draw one line "
                     "chart of scores. 5) Create a free Neon project and enable pgvector, so Day 31 (Postgres) starts with a "
                     "working database.")
days[28]["deliverable"] = "Drill notes and the p95 check in learning-log/day-28.md; one pandas chart of your eval scores; Neon project ready"
days[28]["explain"] = ["What does an HNSW index give up to be fast?", "Why are query parameters safer than f-strings in SQL?",
                       "What is a DataFrame, and why do chart libraries want one?", "Why report p95 latency instead of the average?"]
days[29] = new_day(29, type="light", goal="New Year's Eve: light day (about 2 hours)",
                   topics=["Why agent frameworks exist (reading only)", "Sketching a graph"],
                   build=("No feature today. 1) Read 'Why LangGraph'. 2) On paper, draw your Day 26 triage agent as a graph: "
                          "the state it carries, each step as a node, and where a human should approve. This makes Monday's "
                          "LangGraph rebuild much faster. Then stop."),
                   deliverable="The graph sketch (photo is fine) in learning-log/day-29.md",
                   exercism=old[29]["exercism"],
                   explain=["What would a framework give your agent that your own loop doesn't?"])
days[30] = new_day(30, type="light", goal="New Year's Day: light day (about 2 hours)",
                   topics=["AWS Lambda, schedules and budgets (reading only)", "Month review"],
                   build=("No feature today. 1) Read the three short AWS pages (Lambda, EventBridge Scheduler, budgets). "
                          "2) Month review: skim learning logs Days 1–28, copy your 5 shakiest 'Explain it' answers into "
                          "learning-log/shaky.md, and update the application tracker. Then stop."),
                   deliverable="learning-log/shaky.md with 5 questions; tracker up to date",
                   exercism=old[30]["exercism"],
                   explain=["In your own words: what is a serverless function, and how is it billed?"])
days[31] = copy.deepcopy(old[31])
days[31]["build"] = (days[31]["build"].replace("Chunks and traces move", "Chunks and eval results move")
                     .replace("(SQLite stays as the local fallback)", "(the JSON index stays as the local fallback)"))
days[32] = copy.deepcopy(old[32])
days[32]["build"] = re.sub(r"Release v0\.5\.0 \([^)]*\)[^.]*\.", "Release v0.5.0 (triage agent, MCP server, Postgres + pgvector) with an MCP client running an eval as the demo.", days[32]["build"])

# ---------------- Week 6: LangGraph, TypeScript UI, AWS, launch ----------------
NEW_SHIPS = {
    "F28": {"title": "LangGraph triage agent with human approval", "release": "v1.0.0"},
    "F26": {"title": "Customer demo UI in TypeScript (Next.js)", "release": "v1.0.0"},
    "F29": {"title": "Nightly evals on AWS Lambda + EventBridge", "release": "v1.0.0"},
    "F27": {"title": "Hybrid search + reranker, measured with hit@k", "release": "v1.1.0"},
    "F30": {"title": "Slack app: ask ShipReady from Slack", "release": "v1.1.0"},
}


def ship(fid):
    return {"id": fid, "title": NEW_SHIPS[fid]["title"], "issue": None, "release": NEW_SHIPS[fid]["release"]}


days[33] = new_day(33, type="build", goal="Agent frameworks: rebuild the triage agent in LangGraph",
                   topics=["LangGraph: state, nodes, edges", "Tool calling and loops inside a framework",
                           "Human-in-the-loop approval and memory (checkpoints)"],
                   build=("Rebuild the Day 26 triage agent (F22) as a LangGraph graph: a state holding the failed eval case, "
                          "nodes for diagnose -> suggest a fix -> human approval, and a checkpointer so a paused run can "
                          "resume. Compare it with your hand-written version (lines of code, clarity, control). Done when: "
                          "the graph runs on 5 failed eval cases; the approval step pauses the run; docs/agents.md has the "
                          "comparison."),
                   deliverable="PR merged that adds F28; CHANGELOG line added; learning-log/day-33.md",
                   ship=ship("F28"),
                   exercism=exercism("rest-api", "Handle requests and JSON state: what an agent's tools do all day."),
                   explain=["What did LangGraph give you that your hand-written loop didn't, and what did it cost?",
                            "Why put a human-approval step before an agent changes anything?",
                            "When is a plain script better than an agent?"])
days[34] = new_day(34, type="light", goal="Your birthday: light day (about 2 hours)",
                   topics=["TypeScript in 5 minutes (reading only)", "Sketching the customer UI"],
                   build=("No feature today. 1) Read 'TypeScript for JavaScript programmers' (5 minutes). 2) In "
                          "learning-log/day-34.md, sketch the one-page customer UI for Wednesday: question box, answer with "
                          "citations, latest eval score. List the API fields it needs. No code. Then celebrate."),
                   deliverable="UI sketch + list of API fields in learning-log/day-34.md",
                   exercism=old[34]["exercism"],
                   explain=["What is a type, and why would a customer-facing UI want them?"])
days[35] = new_day(35, type="build", goal="TypeScript for FDEs: a customer-facing demo UI",
                   topics=["TypeScript: everyday types, async/await", "Next.js: pages and data fetching",
                           "Calling your API from a web UI (CORS, where keys live)"],
                   build=("A small Next.js (TypeScript) page where a customer types a question and sees ShipReady's answer, "
                          "its citations and the latest eval score, calling your public API. Add CORS for localhost:3000 to "
                          "the API; keep every key on the server. Done when: the page runs with npm run dev; it shows an "
                          "answer + citations from the live API; one typed API-client function; a screenshot in the README."),
                   deliverable="PR merged that adds F26; CHANGELOG line added; learning-log/day-35.md",
                   ship=ship("F26"),
                   exercism=exercism("wordy", "Turn a messy sentence into a calculation: the same skill as turning a customer's request into code."),
                   explain=["What does TypeScript catch that JavaScript doesn't? Give one bug it caught today.",
                            "Why does a Forward Deployed Engineer often put a small UI on top of an API?",
                            "Where must an API key live: in the browser or on the server? Why?"])
days[36] = new_day(36, type="build", goal="AWS basics: run your eval suite on a schedule in the cloud",
                   topics=["Docker course, part 1: containers and main commands", "AWS Lambda container images",
                           "EventBridge Scheduler, IAM roles and budgets"],
                   build=("First create a $1 AWS budget alarm. Then package the eval runner as a Lambda container image, push "
                          "it to ECR and trigger it nightly with EventBridge Scheduler; results go to your Neon database. "
                          "Give the Lambda an IAM role with only the permissions it needs. Done when: a scheduled run writes "
                          "a new eval row; the budget alarm is active; the README has a 'Running on AWS' section. No AWS "
                          "account (it needs a card)? Do the same with a GitHub Actions cron and note what would change on AWS."),
                   deliverable="PR merged that adds F29; CHANGELOG line added; learning-log/day-36.md",
                   ship=ship("F29"),
                   exercism=exercism("grep", "Search files line by line: the shape of every log or eval-result scan."),
                   explain=["Walk through what happens from the schedule firing to a new row in your database.",
                            "What is an IAM role, and why give it the least privilege?",
                            "How would you keep this job's monthly cost close to zero?"])
days[37] = feature_day(37, 37, goal="One command to run it all: docker compose + CI",
                       topics=["Docker course, part 2: Docker Compose, Dockerfiles, volumes", "GitHub Actions",
                               "Compose networking and secrets"],
                       build=("`docker compose up` runs the API, Postgres with pgvector and the demo UI from a fresh clone; "
                              "CI builds the image and runs the tests on every pull request. Done when: docker compose up "
                              "starts API + database + UI from a fresh clone; CI builds the image on every PR; the README "
                              "quick start is 3 commands."),
                       explain=["How does the UI container reach the API container in compose?",
                                "How do secrets reach containers without being committed?",
                                "What does your CI check on every pull request?"])
days[37]["ship"]["title"] = "docker compose (API + database + UI) and CI"
days[38] = copy.deepcopy(old[38])
days[39] = copy.deepcopy(old[39])
days[40] = copy.deepcopy(old[40])

# ---------------- Week 7: production hardening ----------------
days[41] = feature_day(41, 27, goal="Trace every request + an ops panel",
                       topics=["SQL reporting queries", "Request tracing", "An ops endpoint (/stats)"],
                       build=("Each /ask writes a trace (request id, question, retrieved ids, latency, tokens, cost, error) to "
                              "Postgres, with SQLite as the local fallback. A /stats endpoint returns today's requests, p95 "
                              "latency, cost and errors, and the demo UI shows them in a small ops panel (this replaces a "
                              "separate dashboard). Done when: traces table in Postgres; /stats returns requests, p95 latency "
                              "and cost; the UI shows the ops panel; a test covers /stats."),
                       explain=["What's in a trace, and how does a request id help you debug?",
                                "Write the SQL for requests per day and total cost.",
                                "Why put ops numbers in the customer UI instead of a separate dashboard?"])
days[41]["ship"]["title"] = "Trace every request + ops panel (/stats)"
days[42] = feature_day(42, 26)  # PII redaction, unchanged content
days[43] = new_day(43, type="build", goal="Hybrid search and reranking, proven with your evals",
                   topics=["Keyword (full-text) search vs vector search", "Reciprocal rank fusion", "Cross-encoder rerankers"],
                   build=("Add Postgres full-text search next to pgvector, merge the two result lists with reciprocal rank "
                          "fusion, then rerank the top 20 with a small free cross-encoder (sentence-transformers). Run your "
                          "hit@k eval before and after. Keep the reranker behind a setting (it may be too heavy for Render "
                          "Free). Done when: hybrid + rerank switchable by a setting; a before/after hit@k table in the "
                          "README; the added p95 latency measured."),
                   deliverable="PR merged that adds F27; CHANGELOG line added; learning-log/day-43.md",
                   ship=ship("F27"),
                   exercism=exercism("anagram", "Compare words by their letters: the idea behind keyword matching."),
                   explain=["When does keyword search beat embeddings? Give an example from your own documents.",
                            "Explain reciprocal rank fusion in two sentences.",
                            "Your reranker adds 300 ms. Is it worth it? How do you decide with data?"])
days[44] = new_day(44, type="build", goal="Meet customers where they work: a Slack integration",
                   topics=["Slack apps with Bolt for Python", "Verifying Slack request signatures",
                           "Replying within Slack's 3-second limit"],
                   build=("A Slack app (in a free workspace) where a customer's team asks ShipReady a question with a slash "
                          "command and gets the answer with citations in a thread. Acknowledge within 3 seconds, then post the "
                          "answer. Done when: the slash command returns an answer with citations; Slack's signing secret is "
                          "verified; tokens live only in .env; a 30-second screen recording is in the README."),
                   deliverable="PR merged that adds F30; CHANGELOG line added; learning-log/day-44.md",
                   ship=ship("F30"),
                   exercism=exercism("markdown", "Refactor a Markdown parser: Slack messages are formatted with a Markdown-like syntax."),
                   explain=["How do you verify a request really came from Slack?",
                            "Slack wants a reply in 3 seconds but your answer takes 5. What do you do?",
                            "Why do FDEs build integrations into tools the customer already uses?"])
days[45] = new_day(45, type="review", goal="Release v1.1.0 + a full Forward Deployed Engineer mock loop",
                   topics=["Release v1.1.0", "Mock customer discovery call and pilot plan", "Full mock interview loop"],
                   build=("1) Release v1.1.0 (traces + ops panel, PII redaction, hybrid search, Slack app) with notes and a "
                          "60-second demo in Slack. 2) FDE simulation, recorded: a friend plays a customer; run a 30-minute "
                          "discovery call, then adapt ShipReady to their 10 documents and send a one-page pilot plan (goal, "
                          "success metric, timeline, risks). 3) Mock loop: 45-min Python live-coding with no AI (a small "
                          "endpoint + one test), 45-min system design (ShipReady for 100 customers), 30-min project "
                          "deep-dive, 15-min behavioural. 4) Update your resume and LinkedIn with v1.1.0 numbers."),
                   deliverable="GitHub release v1.1.0 published; milestone closed; recordings + pilot plan in learning-log/day-45.md; LinkedIn post",
                   job_hunt="Weekly pipeline review; follow up on every open application",
                   release={"version": "v1.1.0", "title": "Production hardening"},
                   explain=["Full mock: recap the customer's problem, defend your pilot plan, and answer 'why this architecture?'."])

# ---------------- Start on Fri 4 Dec 2026 (user's request, 2026-12-03) ----------------
# Day 0 = Thu 3 Dec (setup), Day 1 = Fri 4 Dec, Day 45 = Sun 17 Jan. Sundays stay release days and the four
# holidays stay light days (same dates as before); every other day slides one slot later, in the same order.
START_DATE = "2026-12-04"
OLD_PINNED = [4, 11, 18, 25, 32, 39, 45, 23, 29, 30, 34]      # Sundays, then holidays (old numbering)
NEW_PINNED = [3, 10, 17, 24, 31, 38, 45, 22, 28, 29, 33]      # the same dates in the new numbering
REMAP = {0: 0, **dict(zip(OLD_PINNED, NEW_PINNED))}
old_free = [n for n in range(1, 46) if n not in OLD_PINNED]
new_free = [n for n in range(1, 46) if n not in NEW_PINNED]
assert len(old_free) == len(new_free)
REMAP.update(dict(zip(old_free, new_free)))
SUNDAYS = [3, 10, 17, 24, 31, 38, 45]


def renumber(text):
    """Day references in texts follow the content to its new day."""
    text = re.sub(r"\bDays (\d+)–(\d+)\b", lambda m: f"Days {REMAP[int(m.group(1))]}–{REMAP[int(m.group(2))]}", text)
    text = re.sub(r"\bDay (\d+)\b", lambda m: f"Day {REMAP[int(m.group(1))]}", text)
    return re.sub(r"learning-log/day-(\d\d)\.md", lambda m: f"learning-log/day-{REMAP[int(m.group(1))]:02d}.md", text)


def renumber_all(value):
    if isinstance(value, str):
        return renumber(value)
    if isinstance(value, list):
        return [renumber_all(v) for v in value]
    if isinstance(value, dict):
        return {k: (renumber_all(v) if k not in ("url", "slug") else v) for k, v in value.items()}
    return value


moved = {}
for n, d in days.items():
    d = renumber_all(d)
    d["day"] = REMAP[n]
    moved[REMAP[n]] = d
days = moved
for d in days.values():
    d["week"] = 1 if d["day"] <= 3 else (d["day"] - 4) // 7 + 2

# Wording that depends on the weekday or on what a Sunday release contains
days[22]["build"] = days[22]["build"].replace("tomorrow's injection tests", "Monday's injection tests")
days[28]["build"] = days[28]["build"].replace("This makes Monday's LangGraph rebuild", "This makes next Wednesday's LangGraph rebuild")
days[29]["build"] = days[29]["build"].replace("Days 1–30", "Days 1–27")
days[33]["build"] = days[33]["build"].replace("customer UI for Wednesday", "customer UI for Thursday")
days[3]["build"] = ("Live drill: re-implement chunk_text from memory in 15 minutes (no AI, no notes). Then follow "
                    "docs/RELEASING.md: changelog, version bump, tag, release notes, and a demo that splits a sample "
                    "document into overlapping chunks and prints them.")
days[10]["build"] = ("Draw the architecture diagram for the README. Live drill (no AI, 25 min): rebuild load_documents and "
                     "your retry-with-fallback wrapper with a test from a blank file. Release v0.2.0 with a 60-second "
                     "demo: load a folder, ask Gemini for JSON, see the cost of the call, and build the embedding index.")
days[31]["build"] = days[31]["build"].replace("(triage agent, MCP server, Postgres + pgvector)",
                                              "(prompt-injection tests, triage agent, MCP server)")
days[45]["build"] = days[45]["build"].replace("(traces + ops panel, PII redaction, hybrid search, Slack app)",
                                              "(user fixes, traces + ops panel, PII redaction, hybrid search, Slack app)")
# Claude Code (included in Claude Pro): set up on Day 0, an AI review before every merge, the MCP client on Day 27.
days[0]["build"] = days[0]["build"].rstrip() + (" 6) CLAUDE CODE: install it, sign in with your Claude Pro account, and add "
    "{\"attribution\": {\"commit\": \"\"}} to ~/.claude/settings.json so it never adds co-author lines (you write and commit "
    "the code yourself). Ask it to explain one file of the Exercism CLI repo to see how it works. Rules for the whole plan: it "
    "reviews, explains and plans; you type the code; no AI on depth-day drills, Exercism or mock interviews.")
days[0]["topics"] = days[0]["topics"] + ["Claude Code: setup and working rules"]
days[27]["build"] = days[27]["build"].replace("Screenshot of an eval run through an MCP client",
                                              "Screenshot of an eval run through Claude Code as the MCP client")
days[27]["topics"] = days[27]["topics"] + ["Claude Code as an MCP client"]
curriculum["start_date"] = START_DATE

ORDER = ["day", "week", "type", "goal", "topics", "build", "deliverable", "job_hunt", "ship", "release", "exercism", "explain"]
curriculum["days"] = [{k: days[n][k] for k in ORDER if k in days[n]} for n in range(0, 46)]  # new numbering
curriculum["weeks"] = [
    {"week": 1, "title": "Setup day, Python, Git and the project skeleton", "milestone": "Release v0.1.0: Project skeleton and chunking"},
    {"week": 2, "title": "Files, a first LLM call, a depth day, reliable calls and embeddings", "milestone": "Release v0.2.0: Talks to a real LLM, reliably"},
    {"week": 3, "title": "Retrieval, a depth day, an API, real customer data and a public URL", "milestone": "Release v0.3.0: Cited answers, live on the internet"},
    {"week": 4, "title": "A depth day, evals and the ship-readiness report (with a light Christmas)", "milestone": "Release v0.4.0: Evals and the ship-readiness report"},
    {"week": 5, "title": "Injection tests, agents and MCP (with a light New Year)", "milestone": "Release v0.5.0: Injection tests, an agent and MCP"},
    {"week": 6, "title": "Postgres, LangGraph, a TypeScript customer UI, AWS and launch", "milestone": "Release v1.0.0: Launch"},
    {"week": 7, "title": "User fixes, interview depth, then production hardening: traces, PII, hybrid search, Slack", "milestone": "Release v1.1.0: Production hardening"},
]

# ---------------- features + releases ----------------
by_id = {f["id"]: f for f in features["features"]}
ship_day = {d["ship"]["id"]: d for d in curriculum["days"] if d.get("ship")}
new_features = []
RELEASE_BY_SUNDAY = dict(zip(SUNDAYS, ["v0.1.0", "v0.2.0", "v0.3.0", "v0.4.0", "v0.5.0", "v1.0.0", "v1.1.0"]))
RELEASE_OF = {fid: RELEASE_BY_SUNDAY[min(x for x in SUNDAYS if x > d["day"])] for fid, d in ship_day.items()}
for fid, d in sorted(ship_day.items(), key=lambda kv: kv[1]["day"]):
    base = copy.deepcopy(by_id.get(fid, {"id": fid, "issue": None}))
    base.update(day=d["day"], release=RELEASE_OF[fid], title=d["ship"]["title"])
    base["what"] = renumber(base["what"]) if fid in by_id and fid not in ("F19", "F20", "F24") else base.get("what", "")
    if fid not in by_id or fid in ("F19", "F20", "F24"):  # rewritten features get their new description
        text = d["build"]
        base["what"] = text.split(" Done when:")[0]
        base["done_when"] = [x.strip(" .") for x in text.split("Done when:")[1].split(". ")[0].split(";")]
    d["ship"]["release"] = RELEASE_OF[fid]
    new_features.append(base)
for f in new_features:  # same cross-reference fix as Day 21; F15 is otherwise unchanged
    f["what"] = f["what"].replace("and the dashboard shows them from Day 33", "and the demo UI shows the latest score from Day 35")
features["features"] = new_features
features["releases"] = [
    {"version": "v0.1.0", "title": "Project skeleton and chunking", "due": "2026-12-06",
     "summary": "A uv package with tests and CI that splits documents into overlapping chunks."},
    {"version": "v0.2.0", "title": "Talks to a real LLM, reliably", "due": "2026-12-13",
     "summary": "Loads a folder of Markdown documents, makes a first Gemini call with a fake provider for tests, validates JSON with Pydantic, retries with a Groq fallback, logs cost, and embeds the chunks into an index."},
    {"version": "v0.3.0", "title": "Cited answers, live on the internet", "due": "2026-12-20",
     "summary": "Top-k retrieval in plain Python and a FastAPI service that answers with citations or says 'I don't know', ingests from Notion, has rate and cost limits, and runs on a public URL. Start applying with this link."},
    {"version": "v0.4.0", "title": "Evals and the ship-readiness report", "due": "2026-12-27",
     "summary": "A golden set with hit@k, an LLM judge checked against human labels, an engineer report and a one-page go-live brief, and a customer pilot demo."},
    {"version": "v0.5.0", "title": "Injection tests, an agent and MCP", "due": "2027-01-03",
     "summary": "A prompt-injection test pack, an agent that triages failed eval cases, and an MCP server so any AI client can run ShipReady."},
    {"version": "v1.0.0", "title": "Launch", "due": "2027-01-10",
     "summary": "Postgres + pgvector on Neon, the agent rebuilt in LangGraph with human approval, a TypeScript customer demo UI, nightly evals on AWS, and one-command docker compose with CI."},
    {"version": "v1.1.0", "title": "Production hardening", "due": "2027-01-17",
     "summary": "First fixes requested by real users, every request traced with an ops panel, PII redaction, hybrid search with a reranker proven by evals, and a Slack app."},
]

DST.mkdir(parents=True, exist_ok=True)
(DST / "curriculum.json").write_text(json.dumps(curriculum, indent=1, ensure_ascii=False) + "\n")
(DST / "features.json").write_text(json.dumps(features, indent=2, ensure_ascii=False) + "\n")
print(len(curriculum["days"]), "days;", len(features["features"]), "features")
for f in features["features"]:
    print(f"  {f['id']} day {f['day']:2d} {f['release']}  {f['title']}")
