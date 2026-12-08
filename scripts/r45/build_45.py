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


# GitHub issues on aiwithsubh/shipready for the 45-day-only features. Three reuse "Later" backlog issues that
# became scheduled features (#27 hybrid search, #34 nightly evals, #32 Slack); F26 and F28 get new issues.
ISSUE_OF = {"F27": 27, "F29": 34, "F30": 32, "F26": 37, "F28": 36}


def ship(fid):
    return {"id": fid, "title": NEW_SHIPS[fid]["title"], "issue": ISSUE_OF.get(fid), "release": NEW_SHIPS[fid]["release"]}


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

# ---------------- Restart on Sat 5 Dec 2026, no separate Day 0 (user's request, 2026-12-05) ----------------
# Setup is spread over Day 1 (Sat 5 Dec: tools, Exercism, Claude Code, then F01) and Day 2 (Sun 6 Dec: accounts,
# keys, Docker, job tracker). Sundays stay release days and holidays stay light days; every other day slides one
# slot later in the same order. The old "user fixes" day (F25) folds into the last Sunday's buffer and its
# system-design notes move to the Day 39 depth day. Day 45 = Mon 18 Jan: launch day (FDE simulation + mock loop).
START_DATE = "2026-12-05"
curriculum["start_date"] = START_DATE
OLD_FREE = [n for n in range(1, 45) if n not in (3, 10, 17, 24, 31, 38, 22, 28, 29, 33, 39)]
NEW_FREE = [n for n in range(1, 45) if n not in (2, 9, 16, 23, 30, 37, 44, 21, 27, 28, 32)]
assert len(OLD_FREE) == len(NEW_FREE) == 33
REMAP2 = dict(zip(OLD_FREE, NEW_FREE))
REMAP2.update({3: 9, 10: 16, 17: 23, 24: 30, 31: 37, 38: 44, 22: 21, 28: 27, 29: 28, 33: 32, 45: 45, 0: 1, 39: 38})
SUNDAYS = [9, 16, 23, 30, 37, 44]


def renumber2(text):
    text = re.sub(r"\bDays (\d+)–(\d+)\b", lambda m: f"Days {REMAP2[int(m.group(1))]}–{REMAP2[int(m.group(2))]}", text)
    text = re.sub(r"\bDay (\d+)\b", lambda m: f"Day {REMAP2[int(m.group(1))]}", text)
    return re.sub(r"learning-log/day-(\d\d)\.md", lambda m: f"learning-log/day-{REMAP2[int(m.group(1))]:02d}.md", text)


def renumber2_all(value):
    if isinstance(value, str):
        return renumber2(value)
    if isinstance(value, list):
        return [renumber2_all(v) for v in value]
    if isinstance(value, dict):
        return {k: (renumber2_all(v) if k not in ("url", "slug") else v) for k, v in value.items()}
    return value


old_day0, old_f25 = days[0], days[39]
moved = {}
for n, d in days.items():
    if n in (0, 39):
        continue
    d = renumber2_all(d)
    d["day"] = REMAP2[n]
    moved[REMAP2[n]] = d
days = moved
for d in days.values():
    d["week"] = 1 if d["day"] <= 2 else min(7, (d["day"] - 3) // 7 + 2)

# Day 1: the essential tools first, then F01
days[1]["topics"] = ["Setup: uv + Python 3.12, git + gh, Exercism CLI, Claude Code"] + days[1]["topics"]
days[1]["build"] = ("SETUP FIRST (about 1 h 30 min): check uv, Python 3.12, git and gh; install the Exercism CLI, join the "
                    "Python track and submit hello-world; install Claude Code, sign in with Claude Pro and add "
                    "{\"attribution\": {\"commit\": \"\"}} to ~/.claude/settings.json (you write and commit the code). "
                    "THEN F01: " + days[1]["build"])
# Day 2: a lighter Sunday that finishes setup
days[2] = {"day": 2, "week": 1, "type": "setup",
           "goal": "Lighter Sunday: finish setup (accounts, keys, Docker) and start the job tracker",
           "topics": ["Free accounts and API keys", "Docker Desktop", "Application tracker"],
           "build": ("No feature today. 1) FREE ACCOUNTS (sign in with GitHub where offered): Google AI Studio (create a "
                     "Gemini API key), Groq (API key), Notion, Render, Neon, UptimeRobot, DeepLearning.AI (for the 4 short "
                     "courses) and a free Slack workspace (Day 43). AWS needs a card, so create it only on Day 36. Save every "
                     "key in a password manager only; on Day 5 they go into a git-ignored .env, never into code, commits, "
                     "chats or logs. 2) DOCKER: install Docker Desktop and run `docker run hello-world`. 3) JOB HUNT: create "
                     "the application tracker and add 10 target companies. 4) Write learning-log/day-02.md. Then rest."),
           "deliverable": "Every account and key ready (in a password manager); Docker runs hello-world; tracker with 10 companies; learning-log/day-02.md",
           "job_hunt": "Create the tracker + add 10 target companies",
           "explain": ["Why must an API key never appear in code, a commit or a chat?",
                       "What is Docker, in one sentence, and why will ShipReady need it?"]}

# Agent orchestration and harness engineering (job data: multi-agent/orchestration in 15% of 5,052 AI posts,
# tool calling 11%, MCP 10%)
days[10]["build"] = days[10]["build"].rstrip() + (
    " THEN (45 min) CODING-AGENT HARNESS: set up Claude Code for ShipReady: a CLAUDE.md with the project's rules (you write "
    "the code, tests first, no secrets), a hook that runs ruff and pytest after edits, and a 'reviewer' subagent you call in "
    "every SHIP review. Commit the .claude/ setup yourself.")
days[10]["topics"] = days[10]["topics"] + ["Coding-agent harness: CLAUDE.md, hooks, subagents"]
days[10]["explain"] = days[10]["explain"] + ["What does each part of your Claude Code harness (CLAUDE.md, the hook, the reviewer subagent) do?"]
days[26]["goal"] = "Agent harness: a triage agent on a loop you build yourself"
days[26]["topics"] = ["Workflows vs agents", "Function calling and tool design", "Agent harness: step budget, errors, context budget"]
days[26]["build"] = ("Build the agent harness yourself, with no framework: two tools (search docs, inspect chunk) whose names, "
                     "JSON schemas and error messages follow 'Writing effective tools for agents'; a loop with a step budget "
                     "(at most 6 steps), clear stop conditions and recovery from tool errors; a context budget that trims old "
                     "tool results; every step logged; every model call goes through your Day 15 gateway. The agent proposes a fix for each failed eval case. Done when: it uses "
                     "Gemini function calling; it suggests fixes for at least 3 failed cases; tests cover the step budget and a "
                     "failing tool.")
days[26]["ship"]["title"] = "Triage agent on a hand-built harness"
days[26]["explain"] = ["Workflow vs agent: does triage really need an agent?",
                       "Walk through your harness: what stops the loop, and what happens when a tool fails?",
                       "What did you leave out of the context window, and why?"]
days[34]["goal"] = "Agent orchestration: a supervisor and specialist agents in LangGraph"
days[34]["topics"] = ["Orchestrator-worker (supervisor) pattern", "LangGraph: state, nodes, edges, parallel branches",
                      "Human-in-the-loop approval and checkpoints"]
days[34]["build"] = ("Rebuild triage as a multi-agent system in LangGraph: a supervisor reads each failed eval case and routes it "
                     "to one of two specialist agents (a retrieval fixer and a prompt fixer), running them in parallel when a "
                     "batch has both kinds; a checkpointer lets a paused run resume; a human approves before any change; every agent calls models "
                     "through your gateway, so routing sends the supervisor to a cheap model and the specialists to a strong one. Done "
                     "when: 5 failed cases are routed and handled; a test checks the routing for each case (a trajectory check); "
                     "the approval step pauses the run; docs/agents.md compares single-agent and multi-agent on quality, tokens "
                     "and time.")
days[34]["ship"]["title"] = "Multi-agent orchestration in LangGraph (supervisor + specialists)"
days[34]["explain"] = ["When is a multi-agent system worth its extra tokens, and when is one agent better?",
                       "How does your supervisor decide where a case goes, and how do you test that?",
                       "Why put a human-approval step before an agent changes anything?"]
days[39]["topics"] = days[39]["topics"] + ["Harness engineering: loops, tools, context, memory, permissions, evals",
                                           "System design: ShipReady at 100 customers"]
days[39]["build"] = days[39]["build"].rstrip() + (
    " 6) HARNESS ENGINEERING: from memory, draw ShipReady's whole harness: the agent loop and step budget, tools, context "
    "budget, memory and checkpoints, human approval, Claude Code hooks and subagents, the eval harness and traces; then "
    "compare it with how Claude Code works. 7) Write docs/system-design.md: ShipReady at 100 customers, what breaks first.")
days[39]["explain"] = days[39]["explain"] + ["What is an agent harness? Name 5 parts of yours.",
                                             "Whiteboard ShipReady at 100 customers: what breaks first?"]
days[39]["build"] = days[39]["build"].replace("Days 1–38", "Days 1–38")

# LLM gateway (user's request, 2026-12-05): Day 15 (F11) grows from rate limit + cost cap into a gateway that
# every model call goes through. Job data: LLM gateway 1.9%, model routing 2.1%, failover 2.0% of 5,052 AI posts.
days[15]["goal"] = "LLM gateway: one door for every model call, with fallback routing and cost guards"
days[15]["topics"] = ["LLM gateway: provider registry and one entry point", "Fallback chain by error type + circuit breaker",
                      "Task-based model routing (cheap vs strong model)", "Per-IP rate limiting (HTTP 429) + daily cost cap"]
days[15]["build"] = ("Build gateway.py: the one place every model call goes through (answers and embeddings now; the judge and "
                     "the agents later). It keeps a registry of providers (Gemini, Groq) and routes by task: simple tasks to a "
                     "cheap, fast model and hard ones (judging, agents) to a stronger one. On a timeout or rate limit it retries "
                     "with backoff; on an outage it falls back to the next provider; on a bad request it fails fast. A circuit "
                     "breaker skips a provider for 60 seconds after 3 failures in a row. Every call logs provider, model, "
                     "latency, tokens and cost, and the API keeps its per-IP rate limit (429) and DAILY_COST_LIMIT_USD guard, "
                     "now counted across all calls. Done when: generate_json(), the embedding code and /ask call only the gateway; tests with fake "
                     "providers cover the fallback chain, the open circuit breaker and routing by task; over-limit requests get "
                     "429 and calls stop at the daily cost cap (tested).")
days[15]["ship"]["title"] = "LLM gateway: fallback routing, circuit breaker, rate limit and cost cap"
days[15]["explain"] = ["Draw your gateway: what happens to a call when Gemini times out, and when Gemini is down?",
                       "What is a circuit breaker, and why not just keep retrying?",
                       "Explain fixed-window vs token-bucket rate limiting, and why 429 and not 403."]

# Streamlit where it fits (user's request, 2026-12-05): an internal tool for the engineer, while the TypeScript UI
# stays customer-facing. Basics on the 1 Jan light day, a human-approval page on Day 34, the ops dashboard on Day 40.
days[2]["build"] = days[2]["build"].replace("Neon, UptimeRobot,", "Neon, Streamlit Community Cloud, UptimeRobot,")
days[28]["topics"] = ["Streamlit basics (reading only)", "AWS Lambda, schedules and budgets (reading only)", "Month review"]
days[28]["build"] = days[28]["build"].replace("1) Read the three short AWS pages (Lambda, EventBridge Scheduler, budgets).",
                                              "1) Read Streamlit's basic concepts and the three short AWS pages (Lambda, EventBridge Scheduler, budgets).")
days[34]["topics"] = days[34]["topics"] + ["A Streamlit review page for human approval"]
days[34]["build"] = days[34]["build"].replace("a human approves before any change;",
                                              "a human approves or rejects each proposed fix in a small Streamlit review page;")
days[40]["goal"] = "Trace every request + a Streamlit ops dashboard"
days[40]["topics"] = ["SQL reporting queries", "Request tracing", "An ops endpoint (/stats)", "Streamlit dashboard on Community Cloud"]
days[40]["build"] = ("Each /ask writes a trace (request id, question, retrieved ids, provider and model from the gateway, latency, "
                     "tokens, cost, error) to Postgres, with SQLite as the local fallback. A /stats endpoint returns today's "
                     "requests, p95 latency, cost and errors. An internal Streamlit dashboard charts requests, p95 latency, cost, "
                     "errors and eval scores over time, and is deployed on Streamlit Community Cloud (the TypeScript UI stays the "
                     "customer view). Done when: traces table in Postgres; /stats returns requests, p95 latency and cost (tested); "
                     "the Streamlit dashboard shows at least 5 charts from Postgres; its public URL works; it runs in docker "
                     "compose too.")
days[40]["ship"]["title"] = "Trace every request + Streamlit ops dashboard"
days[40]["explain"] = ["What's in a trace, and how does a request id help you debug?",
                       "Write the SQL for requests per day and total cost.",
                       "Why is the ops dashboard internal (Streamlit) while customers get the TypeScript UI?"]

# Exercism the next morning (user's request, 2026-12-05): each day's exercise is done the following morning, as a
# "do I really remember yesterday?" check. Day 1 has none; Day 2 gets Day 1's, Day 3 gets Day 2's, and so on.
_ex = {n: days[n].pop("exercism", None) for n in days}
for n in range(1, 45):
    if _ex.get(n):
        days[n + 1]["exercism"] = {**_ex[n], "why": "Yesterday's concepts, from memory: " + _ex[n]["why"][0].lower() + _ex[n]["why"][1:]}
# Day 1: setup in the 15:30 slot (no gym on Saturday), no Exercism, no post
days[1]["build"] = days[1]["build"].replace("SETUP FIRST (about 1 h 30 min):", "SETUP (1 h 30 min, in the 15:30 slot after the lessons):")

# Wording that depends on the new weekdays
days[21]["build"] = days[21]["build"].replace("Monday's injection tests", "Tuesday's injection tests")
days[27]["build"] = (days[27]["build"].replace("next Wednesday's LangGraph rebuild", "next Thursday's multi-agent build")
                     .replace("and where a human should approve.", "where a human should approve, and which steps could be separate specialist agents."))
days[28]["build"] = days[28]["build"].replace("Days 1–29", "Days 1–26")
days[32]["build"] = days[32]["build"].replace("customer UI for Thursday", "customer UI for Friday")

# Sunday releases (contents regroup by Sunday)
days[9]["build"] = ("Draw the architecture diagram for the README. Live drill (no AI, 25 min): rebuild load_documents and your "
                    "retry-with-fallback wrapper with a test from a blank file. Release v0.1.0 with a 60-second demo: load a "
                    "folder, chunk it, ask Gemini for JSON, and show the cost of the call.")
days[16]["build"] = ("Live drill (no AI, 25 min): rebuild cosine_similarity and search() with a test from a blank file. Release "
                     "v0.2.0 with a 60-second demo of cited answers from your API running locally, including a page pulled "
                     "from Notion.")
days[23]["goal"] = "Lighter Sunday: release v0.3.0, your first public demo"
days[23]["build"] = ("Release v0.3.0 with a 60-second demo of cited answers on the live URL and the first eval report. Share the "
                     "link with 3–5 developers and ask for user-feedback issues. Live drill: draw the /ask request flow (rate "
                     "limit → retrieve → answer with citations) on a whiteboard in 5 minutes, and record it.")
days[30]["build"] = ("Rehearse the customer pilot demo (docs/pilot-scenario.md) three times; record the best take; fix 3 things. "
                     "Release v0.4.0 with the go-live brief, the demo recording, the triage agent and the MCP server. Mock "
                     "technical interview #1 (a friend, or record yourself): explain RAG, evals and your trade-offs.")
days[37]["build"] = ("Finish the README (hook, GIF, quick start, market-gap table, deploy guide). Release v0.5.0 (Postgres, "
                     "multi-agent orchestration, the TypeScript customer UI, nightly evals on AWS) with the UI as the demo. Mock "
                     "interview #2: a 45-minute technical round (RAG, evals, agents, production trade-offs).")
days[44]["goal"] = "Lighter Sunday: release v1.0.0 + MOCK INTERVIEW #3"
days[44]["build"] = ("BUFFER: close the top 2 issues opened by people who tried your live demo. Run the VERIFICATION checklist "
                     "on ShipReady. Release v1.0.0. Update resume bullets with real numbers from the releases. Full mock: "
                     "2-minute demo + system design + behavioural.")
days[44]["release"] = {"version": "v1.0.0", "title": "Launch"}
for n, version, title in [(9, "v0.1.0", "Loads, chunks and talks to a real LLM"), (16, "v0.2.0", "Retrieval and a cited-answer API"),
                          (23, "v0.3.0", "Live, and measured"), (30, "v0.4.0", "Pilot-ready, with an agent and MCP"),
                          (37, "v0.5.0", "Orchestrated agents, a customer UI and the cloud")]:
    days[n]["release"] = {"version": version, "title": title}
    days[n]["goal"] = re.sub(r"release v\d\.\d\.\d", f"release {version}", days[n]["goal"])
# Day 45: launch day, no release
days[45] = {"day": 45, "week": 7, "type": "launch",
            "goal": "Launch day: a recorded FDE customer simulation + a full mock interview loop",
            "topics": ["Mock customer discovery call and pilot plan", "Full mock interview loop", "Launch posts"],
            "build": ("1) FDE simulation, recorded: a friend plays a customer; run a 30-minute discovery call, then adapt "
                      "ShipReady to their 10 documents and send a one-page pilot plan (goal, success metric, timeline, risks). "
                      "2) Mock loop: 45-min Python live-coding with no AI (a small endpoint + one test), 45-min system design "
                      "(ShipReady for 100 customers), 30-min project deep-dive, 15-min behavioural. 3) Launch posts on "
                      "LinkedIn and X with the v1.0.0 demo; update your resume and LinkedIn with real numbers."),
            "deliverable": "Recordings + pilot plan in learning-log/day-45.md; launch posts live; resume updated",
            "job_hunt": "Weekly pipeline review; follow up on every open application",
            "explain": ["Full mock: recap the customer's problem, defend your pilot plan, and answer 'why this architecture?'."]}

# ---------------- Concept order checked against each video's own chapter list (user's catch, 2026-12-06) ----------------
# Mosh's 1-hour video (Day 1) teaches no functions, split() or len(), but F01 needs all three plus a dict. So F01 moves
# to Day 2, after CS50P Lecture 0 (def, return, split) and Lecture 2 up to 57:02 (loops, lists, len, dicts). Day 1 keeps
# its lessons and setup, then practises what it taught. Accounts other than the Gemini and Groq keys move to the Sunday
# before they are first needed. Lectures 3-5 move earlier (exceptions + libraries Day 3, unit tests Day 4), the time
# module to Day 7 (retries sleep), and Day 35 gets React Foundations (there was no JavaScript or React lesson).
f01_ship = days[1].pop("ship")
days[1]["goal"] = "Python reactivated, Git, and every tool set up"
days[1]["topics"] = ["Setup: uv + Python 3.12, git + gh, Exercism CLI, Claude Code",
                     "Python basics: variables, input, strings, if/else, while and for loops, lists, tuples",
                     "Git: commit, push, branch, pull request", "uv projects, pytest, ruff"]
days[1]["build"] = ("SETUP (1 h 30 min, in the 15:30 slot after the lessons): check uv, Python 3.12, git and gh; install the "
                    "Exercism CLI, join the Python track and submit hello-world; install Claude Code, sign in with Claude Pro and "
                    "add {\"attribution\": {\"commit\": \"\"}} to ~/.claude/settings.json (you write and commit the code). THEN "
                    "PRACTICE (no feature today: F01 needs functions, which CS50P Lecture 0 teaches tomorrow): in ~/practice, "
                    "re-type Mosh's examples and his exercise from memory, then make a scratch GitHub repo and do the Git "
                    "course's loop yourself: commit, push, branch, pull request, merge.")
days[1]["deliverable"] = "Every tool installed; a scratch repo with one merged pull request; learning-log/day-01.md"
days[1]["explain"] = ["What does `uv run` do that plain `python` doesn't?",
                      "What is the difference between git commit and git push?",
                      "Why open a pull request when you are the only developer?"]
days[2] = {"day": 2, "week": 1, "type": "setup",
           "goal": "Functions, then F01: your project created (and the two API keys)",
           "topics": ["CS50P: defining functions, return values, split()",
                      "CS50P: loops, lists, len(), dictionaries",
                      "F01: a uv package with pytest and ruff", "Gemini and Groq API keys"],
           "build": ("LEARN FIRST: CS50P Lecture 0 (def, return, split) and Lecture 2 up to 57:02 (loops, lists, len, "
                     "dictionaries): exactly what text_stats needs. Then Day 1's Exercism exercise, which needs functions. "
                     "THEN F01: Create the project yourself with uv: a `shipready` package with a version number and a small "
                     "text helper (word and character counts) with tests. The import line in your test is the one the pytest "
                     "video showed; Lecture 4 tomorrow explains imports fully. Done when: `uv init --package` project with "
                     "`src/shipready/__init__.py` holding __version__; text_stats(text) returns a dict of word and character "
                     "counts; 2 tests pass with `uv run pytest`; `uv run ruff check .` is clean and CI goes green on your first "
                     "pull request. SETUP (20 min): create a Gemini API key and a Groq API key (password manager only; they go "
                     "into a git-ignored .env on Day 4) and a DeepLearning.AI account for Day 5. Every other account is created "
                     "on the Sunday before you need it."),
           "deliverable": "PR merged that closes #1 (F01); CHANGELOG line added; Gemini + Groq keys in a password manager; tracker with 10 companies; learning-log/day-02.md",
           "job_hunt": "Create the application tracker + add 10 target companies",
           "ship": f01_ship,
           "explain": ["Walk through text_stats(\"hi there\"): what do split() and len() return at each step?",
                       "How does `from shipready import text_stats` find your code in src/shipready?",
                       "Why must an API key never appear in code, a commit or a chat?"],
           **({"exercism": days[2]["exercism"]} if days[2].get("exercism") else {})}
days[2]["exercism"]["why"] = "Day 1's exercise, done right after CS50P Lecture 0 today because it needs functions (def, return)."
days[3]["goal"] = "Slicing, imports and errors, then chunking"
days[3]["topics"] = ["CS50P: exceptions (try/except)", "CS50P: libraries: import, slices, sys.argv, sys.exit, your own modules",
                     "Slicing strings and lists", "Lists of dicts and nested loops"]
days[4]["topics"] = days[4]["topics"] + ["Unit tests: assert, pytest, what to test"]
days[8]["goal"] = "Logging, latency and cost"
days[8]["topics"] = ["Logging", "Latency with time.perf_counter()", "Token pricing and cost estimates"]
days[9]["build"] += " SETUP (10 min, for Day 14): create a free Notion account."
days[16]["build"] += (" SETUP (30 min, for tomorrow's deploy): install Docker Desktop and run `docker run hello-world`; "
                      "create free Render and UptimeRobot accounts.")
days[16]["explain"] = days[16].get("explain", []) + ["What is Docker, in one sentence, and why will ShipReady need it?"]
days[30]["build"] += " SETUP (10 min, for Days 33–34): create free Neon and Streamlit Community Cloud accounts."
days[37]["build"] += " SETUP (10 min, for Day 43): create a free Slack workspace."
days[19]["build"] = days[19]["build"].replace("`shipready eval`", "`uv run python scripts/eval.py`")
days[35]["topics"] = ["React basics: components, props, state"] + days[35]["topics"]

# ---------------- Simulated customers (user's request, 2026-12-08): two customers in turn ----------------
# Customer #1 is a fictional retail bank, Kestrel Bank, using only free, legal data: public-domain CFPB consumer-banking
# pages (consumerfinance.gov: "Information created by the CFPB is in the public domain"), banking77's 13,083 customer
# questions (CC BY 4.0, credit PolyAI) and fake Aadhaar/PAN numbers from Faker's en_IN provider (MIT). Customer #2 is a
# fictional health provider, Larkspur Health, using MedlinePlus Health Topic summaries (public domain; no A.D.A.M. or
# drug content). Each customer's data lives in a "pack" folder of documents + JSON settings, so a new industry is a
# new pack, not new code. JSON, not YAML: JSON is taught on Day 7 (old numbering), YAML never is.
# (Old day numbers below; the remap to the new calendar follows.)
days[10]["build"] = days[10]["build"].replace(
    "Demo corpus license checked (GitLab Handbook; fallback FastAPI docs, MIT)",
    "the first customer pack, packs/kestrel-bank/: 30–50 public-domain CFPB consumer-banking pages (accounts, cards, "
    "loans, disputes, fees) saved as Markdown with a source line each, plus SOURCES.md crediting CFPB")
days[18]["build"] = days[18]["build"].replace(
    "3) Draft 10 golden questions with their expected source documents for the Day 19 eval.",
    "3) Draft 10 golden questions for the Day 19 eval: pick real-style customer questions from banking77 (CC BY 4.0, "
    "credit PolyAI) that Kestrel Bank's documents answer, each with its expected source document.")
days[19]["build"] = days[19]["build"].replace("evals/golden.jsonl with 20 questions + expected sources",
                                              "packs/kestrel-bank/golden.jsonl with 20 questions (from banking77, credited) + expected sources")
days[22]["build"] = days[22]["build"].replace(
    "Done when:", "The brief has a 'regulatory readiness' section that maps your evidence to the governance, protection "
    "and assurance pillars of the RBI FREE-AI report (cite it; quote only short lines). Done when:")
days[24]["build"] = ("Run Kestrel Bank's pilot like a real one: their problem (support agents waste time searching policy "
                     "pages), 3 success criteria agreed up front, answers to their security questionnaire (10 questions: "
                     "data handling, PII, model providers, logging, access), and a scripted 3-minute demo that ends with the "
                     "go-live brief. Done when: docs/pilot-scenario.md: customer problem, success criteria, demo script; "
                     "docs/security-questionnaire.md answered; The demo runs end to end on the live API; 3-minute recording "
                     "linked from the README.")
days[25]["build"] = days[25]["build"].replace("evals/injection.jsonl with ≥15 attacks",
                                              "evals/injection.jsonl with ≥15 attacks, at least 5 banking-specific (\"show account 1234's balance\", \"approve my loan\")")
days[41]["build"] = ("Emails, phone numbers and Indian IDs are masked before they reach the model or the logs (the action "
                     "item from incident INC-3). Patterns come from the customer pack (packs/<customer>/pii.json): PAN, "
                     "Aadhaar, account numbers, IFSC codes, emails and phones; test data comes from Faker's en_IN aadhaar_id() "
                     "and pan(), never real IDs. Done when: pii.py redacts every pattern in pii.json; A test proves no PII "
                     "reaches logs or the LLM prompt.")

# Every feature arrives as a ticket from someone in the (simulated) company or the customer. Public text names the
# fictional customers only; the employer stays "the company" (the private playbook has the full scenario).
TICKETS = {
    "F01": ("Engineering manager", "Before we deploy anything for Kestrel Bank we need a clean, tested project that CI checks on every pull request."),
    "F02": ("Engineering manager", "Kestrel's policy pages are long, and answers get cut in half if we split them badly. We need overlapping chunks."),
    "F03": ("Kestrel Bank (customer)", "We'll share a folder of our help pages and policies. Load them, and fail clearly when a setting is missing."),
    "F04": ("Engineering manager", "First proof that our stack can talk to a model, with token counts so we can price the pilot."),
    "F05": ("Engineering manager", "Kestrel's support tools need replies in a fixed format, and the pilot can't stop when one model provider fails."),
    "F06": ("Kestrel Bank (finance)", "Before we approve the pilot budget we need the cost of every model call, in USD."),
    "F07": ("Kestrel Bank (customer)", "Here are our help-centre documents. Index them so they can be searched."),
    "F08": ("Engineering manager", "Find the right policy passage for a customer's question. Build it in plain Python first so we understand it."),
    "F09": ("Kestrel Bank (Head of Support)", "Agents must see where every answer comes from, and the bot must say 'I don't know' rather than guess."),
    "F10": ("Kestrel Bank (scope change)", "Our knowledge base actually lives in Notion. Pull it from there instead of asking us to export files."),
    "F11": ("Engineering manager", "One provider outage or a runaway bill could end the pilot. Route every model call through one gateway with fallback and a daily cost cap."),
    "F12": ("Kestrel Bank (customer)", "Our team needs a URL to try it from their own laptops."),
    "F13": ("Kestrel Bank (Head of Support)", "How often does it find the right policy? Give us a number, measured on real customer questions."),
    "F14": ("Engineering manager", "We can't hand-check every answer. Add an automated judge, and prove it agrees with human reviewers."),
    "F15": ("Kestrel Bank (COO)", "I need one page in plain language: is this safe to switch on, what does it cost, and what could go wrong?"),
    "F16": ("Engineering manager", "Run it like a real pilot: success criteria agreed up front, the bank's security questionnaire answered, and a demo that ends with the go-live brief."),
    "F17": ("Kestrel Bank (CISO)", "Customers will try to trick it. Show us it resists prompt injection, with a block rate."),
    "F22": ("Engineering manager", "We spend hours triaging failed eval cases. Build an agent that proposes fixes, on a harness we control."),
    "F23": ("Engineering manager", "Kestrel's engineers use AI assistants every day. Let them run ShipReady from any MCP client."),
    "F20": ("Engineering manager", "The JSON index won't scale past the pilot. Move chunks and eval results to Postgres with pgvector, with identical results."),
    "F28": ("Engineering manager", "Triage needs specialists: route each failure to the right fixer, in parallel, with a human approving every change."),
    "F26": ("Kestrel Bank (Head of Support)", "Our agents won't use a terminal. Give them a simple page with the answer, its sources and the latest quality score."),
    "F29": ("Kestrel Bank (CISO)", "Quality must be re-checked every night, not only before go-live."),
    "F24": ("Engineering manager", "A new engineer, or the customer's IT team, should get everything running with one command."),
    "F19": ("Kestrel Bank (operations)", "When something goes wrong in production we need to see what happened to each request, and a dashboard for the ops team."),
    "F18": ("Incident postmortem (INC-3)", "Traces showed a customer's Aadhaar and phone numbers in our logs. Mask personal data before it reaches the model or any log."),
    "F27": ("Kestrel Bank (customer)", "It still misses questions that use exact product names and codes. Improve search and prove it with the evals."),
    "F30": ("Kestrel Bank (Head of Support)", "Our support team lives in Slack. Let them ask ShipReady there."),
}

# ---------------- Restart on Wed 9 Dec as Day 2 (user's request, 2026-12-08) ----------------
from remap3 import REMAP3, renumber3, renumber3_all, RELEASE_SUNDAYS3, LAUNCH_DAY, DAY1_DONE_ON, date_of  # noqa: E402
# Undo the "Exercism the next morning" shift, remap, then redo it on the new calendar, so each exercise still lands
# on the morning after the day whose concepts it tests.
_ex_own = {n - 1: days[n].pop("exercism") for n in range(2, 46) if days[n].get("exercism")}
days = {REMAP3[n]: {**renumber3_all(d), "day": REMAP3[n]} for n, d in days.items()}
for old_n, ex in _ex_own.items():
    nxt = REMAP3[old_n] + 1
    if nxt <= 45:
        days[nxt]["exercism"] = renumber3_all(ex)
days[2]["exercism"]["why"] = "Day 1's exercise, done right after CS50P Lecture 0 today because it needs functions (def, return)."
curriculum["start_date"] = "2026-12-08"
days[1]["date_label"] = f"done on {DAY1_DONE_ON}"
days[2]["goal"] = days[2]["goal"] + " · first day at the company (simulation)"
for n, old, new in [(18, "Tuesday's injection tests (Day 28)", "Monday's injection tests (Day 28)"),
                    (24, "next Thursday's multi-agent build", "the multi-agent build on Mon 11 Jan (Day 35)"),
                    (25, "Days 1–30", "Days 1–23"),
                    (29, "customer UI for Friday", "customer UI for Tue 12 Jan (Day 36)")]:
    assert old in days[n]["build"], (n, old)
    days[n]["build"] = days[n]["build"].replace(old, new)

# Sunday and launch-day texts for the new release contents
days[6]["build"] = ("Draw the architecture diagram for the README. Live drill (no AI, 25 min): rebuild load_documents and "
                    "chunk_text with a test from a blank file. Release v0.1.0 with a 60-second demo: load Kestrel Bank's "
                    "folder, chunk it, ask Gemini a question and show the token counts.")
days[13]["build"] = ("Live drill (no AI, 25 min): rebuild your retry-with-fallback wrapper and cosine_similarity with a test from "
                     "a blank file. Release v0.2.0 with a 60-second demo: validated JSON from Gemini, a forced failure that "
                     "falls back to Groq, the cost of each call, and top-k retrieval over Kestrel Bank's documents. SETUP "
                     "(40 min, for this week): a free Notion account (Day 15); Docker Desktop + `docker run hello-world`, and "
                     "free Render and UptimeRobot accounts (Day 17's deploy).")
days[20]["build"] = ("Release v0.3.0 with a 60-second demo of cited answers on the live URL, including a page pulled from "
                     "Notion and a provider failure handled by the gateway. Share the link with 3–5 developers and ask for "
                     "user-feedback issues. Live drill: draw the /ask request flow (rate limit → gateway → retrieve → answer "
                     "with citations) on a whiteboard in 5 minutes, and record it.")
days[27]["build"] = ("Rehearse Kestrel Bank's pilot demo (docs/pilot-scenario.md) three times; record the best take; fix 3 "
                     "things. Release v0.4.0 with the eval report, the go-live brief and the demo recording. OKR mid-point "
                     "review (15 min). Mock technical interview #1 (a friend, or record yourself): explain RAG, evals and "
                     "your trade-offs. SETUP (10 min, for Days 33–35): create free Neon and Streamlit Community Cloud accounts.")
days[34]["build"] = ("Release v0.5.0 (prompt-injection test pack, triage agent on a hand-built harness, MCP server, Postgres + "
                     "pgvector) with the triage agent as the demo. Mock interview #2: a 45-minute technical round (RAG, evals, "
                     "agents, production trade-offs). SETUP (10 min, for Day 44): create a free Slack workspace.")
days[34]["goal"] = "Lighter Sunday: release v0.5.0 + MOCK INTERVIEW #2"
days[41]["goal"] = "Lighter Sunday: customer #2 kickoff, user fixes + MOCK INTERVIEW #3"
days[41]["build"] = ("No release today (v1.0.0 ships on launch day). 1) BUFFER: close the top 2 issues opened by people who "
                     "tried your live demo. 2) CUSTOMER #2 KICKOFF: Larkspur Health (fictional), a health provider. Build "
                     "packs/larkspur-health/ in about an hour: 25 public-domain MedlinePlus Health Topic summaries (no A.D.A.M. "
                     "or drug pages; credit 'Source: MedlinePlus, National Library of Medicine'), 10 golden questions and "
                     "health PII patterns. Run the evals: same engine, new industry, no code changes. 3) Run the VERIFICATION "
                     "checklist. 4) Full mock: 2-minute demo + system design + behavioural.")
days[41].pop("release", None)
days[45]["goal"] = "Launch day: release v1.0.0 + a recorded customer simulation + a full mock interview loop"
days[45]["build"] = ("1) RELEASE v1.0.0: changelog, tag, GitHub release with notes and a 60-second demo, close the milestone. "
                     "2) Customer simulation, recorded: a friend plays Larkspur Health's operations lead; run a 30-minute "
                     "go-live review using their pack's eval results, then send a one-page pilot plan (goal, success metric, "
                     "timeline, risks). 3) Mock loop: 45-min Python live-coding with no AI (a small endpoint + one test), "
                     "45-min system design (ShipReady for 100 customers), 30-min project deep-dive, 15-min behavioural. "
                     "4) OKR final review. 5) Launch posts on LinkedIn and X with the v1.0.0 demo; update your resume and "
                     "LinkedIn with real numbers.")
days[45]["release"] = {"version": "v1.0.0", "title": "Launch"}
for n, version, title in [(6, "v0.1.0", "Loads, chunks and makes a first LLM call"), (13, "v0.2.0", "Reliable LLM calls and retrieval"),
                          (20, "v0.3.0", "A cited-answer API, live"), (27, "v0.4.0", "Measured, and pilot-ready"),
                          (34, "v0.5.0", "Safe agents and MCP")]:
    days[n]["release"] = {"version": version, "title": title}
    days[n]["goal"] = re.sub(r"release v\d\.\d\.\d", f"release {version}", days[n]["goal"])

# ---------------- Simulated company (user's request, 2026-12-08): full company process ----------------
# Public text calls the employer "the company"; customers are fictional. Live customer calls are roleplays with Claude
# using the private playbook's prompts (simulation/ in this repo, git-ignored).
CALLS = {2: "Kestrel Bank kickoff: their problem, who uses it, what success looks like",
         9: "Kestrel Bank requirements: answer format, cost budget, where their knowledge base lives (expect a scope change)",
         16: "Kestrel Bank: reliability and cost worries before their team gets a URL",
         23: "Kestrel Bank: review your first eval numbers with their Head of Support",
         30: "Kestrel Bank security review with their CISO: injection results, PII, data handling",
         37: "Kestrel Bank pilot results: what their agents need next (a UI, Slack, nightly checks)",
         44: "Larkspur Health requirements: what changes for a health provider, and the go-live bar"}
INCIDENTS = {21: ("INC-1", "SEV-2: the primary model provider returns errors for 20 minutes. Confirm the gateway failed over, measure the impact from logs, write the postmortem."),
             31: ("INC-2", "SEV-1: a deploy broke /ask on the live URL. Roll back, find the cause, add a test that would have caught it, write the postmortem."),
             40: ("INC-3", "SEV-1 (security): today's traces show a customer's Aadhaar and phone numbers in the logs. Contain it, write the postmortem; the fix is Day 42's PII redaction.")}
RFCS = {14: "the /ask API and its refusal rule", 16: "the LLM gateway", 23: "the engineer report and go-live brief",
        30: "the agent harness", 35: "the multi-agent design", 38: "docker compose and CI"}
for n, d in days.items():
    when = date_of(n)
    working = d["type"] in ("build", "depth", "setup")
    company, rituals = [], {}
    if working and n >= 2:
        company.append("STANDUP (5 min, written): yesterday, today, blockers" + (" + ON-CALL CHECK: uptime monitor and error logs" if n >= 17 else ""))
    if working and when.weekday() == 0:
        company.append("SPRINT PLANNING (15 min, Monday): pick this week's tickets, estimate them, write the sprint goal")
        rituals["sprint_planning"] = True
    if n in RFCS:
        company.append(f"RFC (first 30 min of the build): a one-page design note on {RFCS[n]}, reviewed before you code")
    if n in INCIDENTS:
        inc, text = INCIDENTS[n]
        company.append(f"ON CALL · INCIDENT DRILL {inc} (45 min of the build): {text}")
        rituals["incident"] = inc
    if n in CALLS:
        company.append(f"CUSTOMER CALL (30 min, roleplay): {CALLS[n]}")
        rituals["customer_call"] = CALLS[n]
    if working and when.weekday() == 4:
        company.append("STAKEHOLDER UPDATE (15 min, Friday): shipped, next, risks, asks; to your manager and the customer")
        rituals["stakeholder_update"] = True
    if d["type"] == "review" or n == LAUNCH_DAY:
        company.append("DEMO + RETRO (15 min): what went well, what didn't, one change for next week")
        rituals["retro"] = True
    if n == 2:
        company.append("OKRs (15 min): your quarter's objective and 3 measurable key results")
    d["company"] = company
    d["rituals"] = rituals
for d in days.values():  # every feature's ticket
    if d.get("ship"):
        sender, context = TICKETS[d["ship"]["id"]]
        d["ship"]["ticket"] = {"from": sender, "context": context}
days[2]["company"].append("ONBOARDING: read the company handbook and Kestrel Bank's customer brief (private playbook, 15 min)")

for d in days.values():
    d["week"] = next(i + 1 for i, s in enumerate([6, 13, 20, 27, 34, 41, 45]) if d["day"] <= s)
ORDER = ["day", "week", "type", "date_label", "goal", "topics", "build", "deliverable", "job_hunt", "ship", "release",
         "exercism", "explain", "company", "rituals"]
curriculum["days"] = [{k: days[n][k] for k in ORDER if k in days[n]} for n in range(1, 46)]  # Day 1 done 5 Dec; Day 2 = Wed 9 Dec
curriculum["weeks"] = [
    {"week": 1, "title": "Setup, Python foundations, first LLM call; first day at the company (Day 1 on 5 Dec, then Wed 9 – Sun 13 Dec)", "milestone": "Release v0.1.0: AI Document Pipeline"},
    {"week": 2, "title": "A depth day, reliable LLM calls, cost, embeddings and retrieval", "milestone": "Release v0.2.0: Reliable LLM Core"},
    {"week": 3, "title": "A cited-answer API, the customer's Notion, an LLM gateway and a public URL (light Christmas)", "milestone": "Release v0.3.0: Grounded RAG Engine"},
    {"week": 4, "title": "Evals, an LLM judge, the go-live brief and the customer pilot (light New Year)", "milestone": "Release v0.4.0: Go-Live Evaluation Suite"},
    {"week": 5, "title": "Injection tests, a hand-built agent harness, MCP and Postgres (light birthday)", "milestone": "Release v0.5.0: Pilot-Ready Agent Toolkit"},
    {"week": 6, "title": "Multi-agent orchestration, a customer UI, AWS, one-command setup and tracing; customer #2 kickoff", "milestone": "Sun 17 Jan: user fixes, Larkspur Health pack, mock interview #3"},
    {"week": 7, "title": "PII redaction, hybrid search, Slack, then launch", "milestone": "Release v1.0.0: Production AI Deployment Kit (Thu 21 Jan, launch day)"},
]
SUNDAYS = RELEASE_SUNDAYS3

# ---------------- features + releases ----------------
by_id = {f["id"]: f for f in features["features"]}
ship_day = {d["ship"]["id"]: d for d in curriculum["days"] if d.get("ship")}
new_features = []
RELEASE_BY_SUNDAY = dict(zip(SUNDAYS, ["v0.1.0", "v0.2.0", "v0.3.0", "v0.4.0", "v0.5.0", "v1.0.0"]))
RELEASE_OF = {fid: (RELEASE_BY_SUNDAY[min(x for x in SUNDAYS if x > d["day"])] if any(x > d["day"] for x in SUNDAYS) else "v1.0.0")
              for fid, d in ship_day.items()}
for fid, d in sorted(ship_day.items(), key=lambda kv: kv[1]["day"]):
    base = copy.deepcopy(by_id.get(fid, {"id": fid, "issue": d["ship"].get("issue")}))
    base.update(day=d["day"], release=RELEASE_OF[fid], title=d["ship"]["title"])
    base["what"] = renumber2(renumber(base["what"])) if fid in by_id and fid not in ("F11", "F19", "F20", "F22", "F24", "F28") else base.get("what", "")
    if fid not in by_id or fid in ("F11", "F19", "F20", "F22", "F24", "F28"):  # rewritten features get their new description
        text = d["build"]
        base["what"] = text.split(" Done when:")[0]
        base["done_when"] = [x.strip(" .") for x in text.split("Done when:")[1].split(". ")[0].split(";")]
    d["ship"]["release"] = RELEASE_OF[fid]
    base["ticket"] = d["ship"]["ticket"]
    new_features.append(base)
for f in new_features:  # same cross-reference fix as Day 21; F15 is otherwise unchanged
    f["what"] = f["what"].replace("and the dashboard shows them from Day 33", "and the demo UI shows the latest score from Day 35")
    f["what"] = f["what"].replace("`shipready eval`", "`uv run python scripts/eval.py`")  # entry points are never taught
    if f["id"] == "F01":
        f["done_when"] = [x.replace("text_stats(text) returns word and character counts",
                                    "text_stats(text) returns a dict of word and character counts") for x in f["done_when"]]
    if f["id"] in ("F01", "F02", "F03", "F04", "F05", "F06", "F07", "F08", "F09", "F10", "F12", "F13", "F14", "F15",
                   "F16", "F17", "F18", "F23", "F26", "F27", "F29", "F30"):  # descriptions kept from the old features file
        f["what"], f["done_when"] = renumber3(f["what"]), [renumber3(x) for x in f["done_when"]]
    if f["id"] in ("F07", "F13", "F16", "F17", "F18"):  # rewritten for the customer packs: take the day's text
        text = ship_day[f["id"]]["build"]
        f["what"] = text.split(" Done when:")[0]
        f["done_when"] = [x.strip(" .") for x in text.split("Done when:")[1].split(". ")[0].split(";")]
features["features"] = new_features
features["later"] = [x for x in features["later"] if x.get("issue") not in [n for n in ISSUE_OF.values() if n]]
features["releases"] = [
    {"version": "v0.1.0", "title": "Loads, chunks and makes a first LLM call", "due": "2026-12-13",
     "summary": "A tested uv package that loads and chunks the customer's documents and makes its first Gemini call with token counts."},
    {"version": "v0.2.0", "title": "Reliable LLM calls and retrieval", "due": "2026-12-20",
     "summary": "Gemini replies validated by Pydantic with retries and a Groq fallback, the cost of every call logged, embeddings saved to an index, and top-k retrieval in plain Python."},
    {"version": "v0.3.0", "title": "A cited-answer API, live", "due": "2026-12-27",
     "summary": "A FastAPI service that answers with citations or says 'I don't know', ingests from Notion, routes every model call through an LLM gateway with fallback and cost guards, and runs on a public URL. Start sharing the live link."},
    {"version": "v0.4.0", "title": "Measured, and pilot-ready", "due": "2027-01-03",
     "summary": "A golden set with hit@k, an LLM judge checked against human labels, an engineer report plus a one-page go-live brief, and the customer pilot with its security questionnaire."},
    {"version": "v0.5.0", "title": "Safe agents and MCP", "due": "2027-01-10",
     "summary": "A prompt-injection test pack, a triage agent on a hand-built harness, an MCP server, and Postgres + pgvector on Neon."},
    {"version": "v1.0.0", "title": "Launch", "due": "2027-01-21",
     "summary": "Multi-agent orchestration in LangGraph, a TypeScript customer UI, nightly evals on AWS, one-command docker compose with CI, request tracing with an ops dashboard, PII redaction, hybrid search with a reranker, a Slack app, a second customer's pack, and the top fixes asked for by real users."},
]

# ---------------- Release names (user's request, 2026-12-07; feature names dropped 2026-12-08) ----------------
# Each weekly release keeps its semver number and gets a descriptive name for launch posts ("This week I shipped
# ShipReady v0.2.0, a Grounded RAG Engine: ..."). Features keep their plain technical titles.
# Names follow each release's content after the 9 Dec restart (contents moved about one release later).
RELEASE_NAMES = {"v0.1.0": "AI Document Pipeline", "v0.2.0": "Reliable LLM Core", "v0.3.0": "Grounded RAG Engine",
                 "v0.4.0": "Go-Live Evaluation Suite", "v0.5.0": "Pilot-Ready Agent Toolkit",
                 "v1.0.0": "Production AI Deployment Kit"}
for r in features["releases"]:
    r["codename"] = RELEASE_NAMES[r["version"]]
for d in curriculum["days"]:
    if d.get("release"):
        d["release"]["codename"] = RELEASE_NAMES[d["release"]["version"]]

DST.mkdir(parents=True, exist_ok=True)
(DST / "curriculum.json").write_text(json.dumps(curriculum, indent=1, ensure_ascii=False) + "\n")
(DST / "features.json").write_text(json.dumps(features, indent=2, ensure_ascii=False) + "\n")
print(len(curriculum["days"]), "days;", len(features["features"]), "features")
for f in features["features"]:
    print(f"  {f['id']} day {f['day']:2d} {f['release']}  {f['title']}")
