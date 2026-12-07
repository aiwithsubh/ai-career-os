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

ORDER = ["day", "week", "type", "goal", "topics", "build", "deliverable", "job_hunt", "ship", "release", "exercism", "explain"]
curriculum["days"] = [{k: days[n][k] for k in ORDER if k in days[n]} for n in range(1, 46)]  # Day 1 = Sat 5 Dec
curriculum["weeks"] = [
    {"week": 1, "title": "Setup and the project skeleton (Sat 5 – Sun 6 Dec)", "milestone": "Every tool and both API keys ready; F01 shipped"},
    {"week": 2, "title": "Files, a first LLM call, a depth day and reliable calls", "milestone": "Release v0.1.0: Loads, chunks and talks to a real LLM"},
    {"week": 3, "title": "Embeddings, retrieval, a depth day, your API and real customer data", "milestone": "Release v0.2.0: Retrieval and a cited-answer API"},
    {"week": 4, "title": "Live on the internet, a depth day and evals (with a light Christmas)", "milestone": "Release v0.3.0: Live, and measured"},
    {"week": 5, "title": "Pilot demo, injection tests, a hand-built agent harness and MCP (with a light New Year)", "milestone": "Release v0.4.0: Pilot-ready, with an agent and MCP"},
    {"week": 6, "title": "Postgres, multi-agent orchestration, a TypeScript UI and AWS", "milestone": "Release v0.5.0: Orchestrated agents, a customer UI and the cloud"},
    {"week": 7, "title": "One-command setup, a harness deep dive, production hardening and launch", "milestone": "Release v1.0.0: Launch (Sun 17 Jan), then launch day (Mon 18 Jan)"},
]

# ---------------- features + releases ----------------
by_id = {f["id"]: f for f in features["features"]}
ship_day = {d["ship"]["id"]: d for d in curriculum["days"] if d.get("ship")}
new_features = []
RELEASE_BY_SUNDAY = dict(zip(SUNDAYS, ["v0.1.0", "v0.2.0", "v0.3.0", "v0.4.0", "v0.5.0", "v1.0.0"]))
RELEASE_OF = {fid: RELEASE_BY_SUNDAY[min(x for x in SUNDAYS if x > d["day"])] for fid, d in ship_day.items()}
for fid, d in sorted(ship_day.items(), key=lambda kv: kv[1]["day"]):
    base = copy.deepcopy(by_id.get(fid, {"id": fid, "issue": d["ship"].get("issue")}))
    base.update(day=d["day"], release=RELEASE_OF[fid], title=d["ship"]["title"])
    base["what"] = renumber2(renumber(base["what"])) if fid in by_id and fid not in ("F11", "F19", "F20", "F22", "F24", "F28") else base.get("what", "")
    if fid not in by_id or fid in ("F11", "F19", "F20", "F22", "F24", "F28"):  # rewritten features get their new description
        text = d["build"]
        base["what"] = text.split(" Done when:")[0]
        base["done_when"] = [x.strip(" .") for x in text.split("Done when:")[1].split(". ")[0].split(";")]
    d["ship"]["release"] = RELEASE_OF[fid]
    new_features.append(base)
for f in new_features:  # same cross-reference fix as Day 21; F15 is otherwise unchanged
    f["what"] = f["what"].replace("and the dashboard shows them from Day 33", "and the demo UI shows the latest score from Day 35")
    f["what"] = f["what"].replace("`shipready eval`", "`uv run python scripts/eval.py`")  # entry points are never taught
    if f["id"] == "F01":
        f["done_when"] = [x.replace("text_stats(text) returns word and character counts",
                                    "text_stats(text) returns a dict of word and character counts") for x in f["done_when"]]
features["features"] = new_features
features["later"] = [x for x in features["later"] if x.get("issue") not in [n for n in ISSUE_OF.values() if n]]
features["releases"] = [
    {"version": "v0.1.0", "title": "Loads, chunks and talks to a real LLM", "due": "2026-12-13",
     "summary": "A tested uv package that loads and chunks Markdown documents, makes Gemini calls with JSON validated by Pydantic, retries with a Groq fallback and logs the cost of every call."},
    {"version": "v0.2.0", "title": "Retrieval and a cited-answer API", "due": "2026-12-20",
     "summary": "Embeddings and top-k retrieval in plain Python, and a FastAPI service that answers with citations or says 'I don't know', ingests from Notion and has rate and cost limits."},
    {"version": "v0.3.0", "title": "Live, and measured", "due": "2026-12-27",
     "summary": "The API live on a public URL, a golden set with hit@k, an LLM judge checked against human labels, and an engineer report plus a one-page go-live brief. Start applying with the live link."},
    {"version": "v0.4.0", "title": "Pilot-ready, with an agent and MCP", "due": "2027-01-03",
     "summary": "A customer pilot demo, a prompt-injection test pack, a triage agent on a hand-built harness, and an MCP server."},
    {"version": "v0.5.0", "title": "Orchestrated agents, a customer UI and the cloud", "due": "2027-01-10",
     "summary": "Postgres + pgvector on Neon, multi-agent orchestration in LangGraph with human approval, a TypeScript customer UI, and nightly evals on AWS."},
    {"version": "v1.0.0", "title": "Launch", "due": "2027-01-17",
     "summary": "One-command docker compose with CI, every request traced with an ops panel, PII redaction, hybrid search with a reranker, a Slack app, and the top fixes asked for by real users."},
]

# ---------------- Product names (user's request, 2026-12-07): name releases and features like a real product ----------------
# Releases keep their semver number (engineering) and get a codename (a theme, like Android desserts or macOS places).
# ShipReady's theme is building a ship, from the keel to the maiden voyage. Each feature gets a customer-facing product
# name; issue numbers, branches and PR titles stay technical, the way product teams split the two.
CODENAMES = {"v0.1.0": "Keel", "v0.2.0": "Compass", "v0.3.0": "Sea Trials",
             "v0.4.0": "Harbor Pilot", "v0.5.0": "Fleet", "v1.0.0": "Maiden Voyage"}
CODENAME_WHY = {"Keel": "the first beam of a ship: everything else is built on it",
                "Compass": "finds the right source for every answer",
                "Sea Trials": "a ship is tested at sea before handover: live, and measured",
                "Harbor Pilot": "the pilot who guides a ship into port: ready for a customer pilot",
                "Fleet": "many agents working together, plus a console and the cloud",
                "Maiden Voyage": "the first real trip: v1.0.0, launch"}
FEATURE_NAMES = {"F01": "ShipReady Core", "F02": "Smart Chunking", "F03": "Folder Import", "F04": "Model Connect",
                 "F05": "Structured Replies", "F06": "Cost Meter", "F07": "Knowledge Index", "F08": "Source Finder",
                 "F09": "Cited Answers", "F10": "Notion Sync", "F11": "Model Gateway", "F12": "ShipReady Cloud",
                 "F13": "Retrieval Scorecard", "F14": "AI Judge", "F15": "Go-Live Brief", "F16": "Pilot Playbook",
                 "F17": "Injection Shield", "F22": "Triage Agent", "F23": "ShipReady MCP", "F20": "Vector Vault",
                 "F28": "Agent Crew", "F26": "Customer Console", "F29": "Night Watch", "F24": "Quickstart",
                 "F19": "Ops Radar", "F18": "PII Guard", "F27": "Precision Search", "F30": "ShipReady for Slack"}
assert set(FEATURE_NAMES) == {f["id"] for f in features["features"]}
for f in features["features"]:
    f["name"] = FEATURE_NAMES[f["id"]]
for r in features["releases"]:
    r["codename"] = CODENAMES[r["version"]]
    r["codename_why"] = CODENAME_WHY[r["codename"]]
for d in curriculum["days"]:
    if d.get("ship"):
        d["ship"]["name"] = FEATURE_NAMES[d["ship"]["id"]]
    if d.get("release"):
        d["release"]["codename"] = CODENAMES[d["release"]["version"]]

DST.mkdir(parents=True, exist_ok=True)
(DST / "curriculum.json").write_text(json.dumps(curriculum, indent=1, ensure_ascii=False) + "\n")
(DST / "features.json").write_text(json.dumps(features, indent=2, ensure_ascii=False) + "\n")
print(len(curriculum["days"]), "days;", len(features["features"]), "features")
for f in features["features"]:
    print(f"  {f['id']} day {f['day']:2d} {f['release']}  {f['title']}")
