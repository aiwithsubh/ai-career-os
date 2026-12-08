"""
plan_day_times_45.py — (45-day roadmap) LEARN and BUILD times per day, and a timetable that follows the
user's own daily schedule (from 4 Dec 2026):

  02:00-09:00 sleep · 09:00-10:00 breakfast · 10:00-13:00 learn + build · 13:00-14:00 lunch
  14:00-16:00 learn + build · 16:00-17:30 gym (Mon, Tue, Thu, Fri; on a depth day it moves to that week's Wednesday) or extra learning · 17:30-18:00 rest · 18:00-19:00 LinkedIn/X + job connects
  19:00-21:00 learn + build · 21:00-21:45 dinner · 21:45-23:15 ship + job applications · 23:15-23:30 break
  23:30-02:00 own work (outside this plan)

LEARN time = the full length of every resource that day (resources.json plan_minutes), rounded up to 15 min.
The three learn + build blocks give 7 hours a day:
  build  (feature day): 30 min plan + Exercism, then LEARN, then BUILD = the rest of the 7 hours (at least 2 h)
  depth  (depth day):   30 min plan + Exercism, LEARN, then a live drill with no AI (up to 2 h)
  review (Sunday):      buffer 2 h + release 2 h, then the afternoon and evening are lighter
  setup  (Day 2):       CS50P lessons, Day 1's Exercism, F01 (2 h 30 min) and 20 min of setup
  light  (holiday):     a short reading + a 1h 15m task from 10:00, at most 3 hours, then the day is yours
A task that does not fit in one block continues in the next one ("part 1 of 2").

Writes "times", "schedule" and the schedule templates into roadmap-site/45/data/curriculum.json.
Run after verify_resources_45.py:  python3 scripts/r45/plan_day_times_45.py
"""
import json
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent.parent / "roadmap-site" / "45" / "data"
CURRICULUM_FILE = DATA / "curriculum.json"
RESOURCES_FILE = DATA / "resources.json"

LIGHT_DAY_LIMIT = 180  # minutes: holidays stay at 2-3 hours
WORK_BLOCKS = [(10 * 60, 13 * 60), (14 * 60, 16 * 60), (19 * 60, 21 * 60)]  # learn + build: 7 hours
WORK_MINUTES = sum(end - start for start, end in WORK_BLOCKS)
OWN_TIME = "Your own work (outside this plan)"


GYM_WEEKDAYS = {0, 1, 3, 4}  # Mon, Tue, Thu, Fri
EXTRA_LEARNING = ("EXTRA LEARNING (no gym today, this replaces the 16:00 slot): go deeper on today's topics: re-type the examples, "
                  "answer one extra 'Explain it' question, or read ahead for tomorrow")


def gym_dates(curriculum):
    """Gym 4 times a week on Mon, Tue, Thu and Fri. A depth day keeps its 16:00 slot for study, so that week's
    gym moves to Wednesday (or Saturday if Wednesday is taken)."""
    from datetime import date, timedelta
    start = date.fromisoformat(curriculum["start_date"])  # the date of Day 1
    by_date = {start + timedelta(days=d["day"] - 1): d for d in curriculum["days"]}
    gym = set()
    for when, d in by_date.items():
        if when.weekday() in GYM_WEEKDAYS and d["type"] != "depth":
            gym.add(when)
    for when, d in by_date.items():
        if when.weekday() in GYM_WEEKDAYS and d["type"] == "depth":
            monday = when - timedelta(days=when.weekday())
            for swap in (monday + timedelta(days=2), monday + timedelta(days=5)):  # Wednesday, then Saturday
                if swap in by_date and swap not in gym and by_date[swap]["type"] in ("build", "light"):
                    gym.add(swap)
                    break
    return {by_date[when]["day"] for when in gym}


def round_up_15(minutes):
    return math.ceil(minutes / 15) * 15


def label(minutes):
    """90 -> '1h 30m', 45 -> '45 min', 120 -> '2h'."""
    if minutes < 60:
        return f"{minutes} min"
    hours, rest = divmod(minutes, 60)
    return f"{hours}h {rest}m" if rest else f"{hours}h"


def clock(minutes_after_midnight):
    hours, minutes = divmod(minutes_after_midnight % (24 * 60), 60)
    return f"{hours:02d}:{minutes:02d}"


def span(start, end):
    return f"{clock(start)}-{clock(end)}"


NO_GYM_BLOCKS = [(10 * 60, 13 * 60), (14 * 60, 17 * 60 + 30), (19 * 60, 21 * 60)]  # 16:00-17:30 becomes study


def fill_work_blocks(tasks, blocks=WORK_BLOCKS):
    """Lay tasks [(minutes, text)] into the learn + build blocks, splitting a task across blocks if needed.
    Returns {block_start: [(start, end, text), ...]}."""
    capacity = sum(end - start for start, end in blocks)
    assert sum(m for m, _ in tasks) <= capacity, f"{sum(m for m, _ in tasks)} min do not fit in {capacity}"
    placed = {start: [] for start, _ in blocks}
    pieces = []  # (task index, start, end, block)
    block, now = 0, blocks[0][0]
    for index, (minutes, text) in enumerate(tasks):
        left = minutes
        while left > 0:
            start, end = blocks[block]
            if now >= end:
                block += 1
                now = blocks[block][0]
                continue
            take = min(left, end - now)
            pieces.append((index, now, now + take, blocks[block][0]))
            now += take
            left -= take
    counts = {}
    for index, *_ in pieces:
        counts[index] = counts.get(index, 0) + 1
    seen = {}
    for index, start, end, block_start in pieces:
        seen[index] = seen.get(index, 0) + 1
        text = tasks[index][1]
        if counts[index] > 1:
            name, _, rest = text.partition(":")
            text = f"{name} (part {seen[index]} of {counts[index]}):{rest}"
        placed[block_start].append((start, end, text))
    # whatever is left of the 7 hours is buffer time
    last_block_start, last_block_end = blocks[block]
    if now < last_block_end:
        placed[last_block_start].append((now, last_block_end, "BUFFER: catch up on anything unfinished, or stop early"))
    return placed


def weekday_timetable(tasks, content_text, evening_text, gym, extra_text=EXTRA_LEARNING, slot_text="Gym + meals"):
    """On gym days 16:00-17:30 is gym + meals. On other days 14:00-17:30 is one study block and the extra
    90 minutes go right after today's LEARN (go deeper first, then build or drill without a break)."""
    if not gym:
        at = next((i + 1 for i, (_, text) in enumerate(tasks) if text.startswith("LEARN")), 1)
        tasks = tasks[:at] + [(90, extra_text)] + tasks[at:]
    blocks = WORK_BLOCKS if gym else NO_GYM_BLOCKS
    work = fill_work_blocks(tasks, blocks)
    rows = [(9 * 60, 10 * 60, "Breakfast + fresh-up")]
    rows += work[10 * 60]
    rows.append((13 * 60, 14 * 60, "Lunch + break"))
    rows += work[14 * 60]
    if gym:
        rows.append((16 * 60, 17 * 60 + 30, slot_text))
    rows += [(17 * 60 + 30, 18 * 60, "Rest" if gym else "Rest + a snack"), (18 * 60, 19 * 60, content_text)]
    rows += work[19 * 60]
    rows += [(21 * 60, 21 * 60 + 45, "Dinner + break"), (21 * 60 + 45, 23 * 60 + 15, evening_text),
             (23 * 60 + 15, 23 * 60 + 30, "Break"), (23 * 60 + 30, 26 * 60, OWN_TIME)]
    return [[span(s, e), t] for s, e, t in rows]


CONTENT = "LINKEDIN / X + JOB CONNECTS: post about today's work (20 min), then connection and referral messages (40 min)"


# ---------------- Simulated company rituals (2026-12-08): read from day["rituals"], written by build_45.py ----------------
def plan_block(day):
    """Morning plan block: standup every working day, sprint planning on Mondays (+15 min), on-call check once live."""
    r = day.get("rituals", {})
    minutes = 45 if r.get("sprint_planning") else 30
    parts = ["STANDUP (5 min, written)" + (" + ON-CALL CHECK" if day["day"] >= 17 else "")]
    if r.get("sprint_planning"):
        parts.append("SPRINT PLANNING (15 min): this week's tickets and sprint goal")
    parts.append("open today's ticket")
    parts.append("yesterday's Exercism exercise (15–20 min, no AI)" if day.get("exercism") else "no Exercism this morning")
    return minutes, "PLAN: " + ", ".join(parts)


def content_block(day, default=None):
    call = day.get("rituals", {}).get("customer_call")
    if call:
        return (f"CUSTOMER CALL (30 min, roleplay with Claude; prompt in your private playbook): {call}. "
                "Then LINKEDIN / X: post about today's work (20 min) + connection messages (10 min)")
    return default or CONTENT


def evening_tail(day):
    """What follows SHIP in the 21:45-23:15 block: job applications, shortened by a postmortem or Friday update."""
    r = day.get("rituals", {})
    if r.get("incident"):
        return f"Then POSTMORTEM for {r['incident']} (20 min, blameless: timeline, cause, action items) + JOB APPLICATIONS (10 min)"
    if r.get("stakeholder_update"):
        return "Then STAKEHOLDER UPDATE (15 min: shipped, next, risks, asks) + JOB APPLICATIONS (15 min)"
    return "Then JOB APPLICATIONS (30 min)"


def plan_day(day, learn, gym):
    kind = day["type"]
    work_minutes = 0
    if kind == "build" and day["day"] == 1:
        # Day 1 (Sat 5 Dec): lessons first, setup in the 15:30 slot (no gym on Saturday), no Exercism (it moves to
        # Day 2's morning), no post (posting starts on Day 2), real breaks between blocks.
        build = 150
        assert learn == 240, f"Day 1 lessons changed to {learn} min: re-check the Day 1 timetable"
        rows = [(9 * 60, 10 * 60, "Breakfast + fresh-up"),
                (10 * 60, 10 * 60 + 15, "PLAN: read today's goal (no Exercism today: Day 1's exercise is tomorrow, after Lecture 0)"),
                (10 * 60 + 15, 13 * 60, "LEARN (part 1 of 2): today's resources, in order; notes in your own words; a 10-minute break every hour"),
                (13 * 60, 14 * 60, "Lunch + break"),
                (14 * 60, 15 * 60 + 15, "LEARN (part 2 of 2): finish today's resources"),
                (15 * 60 + 15, 15 * 60 + 30, "Break"),
                (15 * 60 + 30, 17 * 60, "SETUP (the gym slot; no gym on Saturdays): check uv, Python 3.12, git, gh; Exercism CLI + hello-world; Claude Code with co-author lines off"),
                (17 * 60, 18 * 60, "Rest + a snack (a real break: away from the screen)"),
                (18 * 60, 19 * 60, "PRACTICE (part 1 of 2): in ~/practice, re-type Mosh's examples and his exercise from memory; no post today (posting starts tomorrow). If setup ran over, finish it here first"),
                (19 * 60, 19 * 60 + 15, "Break"),
                (19 * 60 + 15, 20 * 60 + 45, "PRACTICE (part 2 of 2): a scratch GitHub repo: commit, push, branch, pull request, merge, as in the Git course. No feature today: F01 needs functions (tomorrow)"),
                (20 * 60 + 45, 21 * 60, "Stretch / buffer"),
                (21 * 60, 21 * 60 + 45, "Dinner + break"),
                (21 * 60 + 45, 23 * 60 + 15, "LEARNING LOG (30 min): learning-log/day-01.md and today's 'Explain it' answers; a first Claude Code session in your scratch repo (it explains, you type). Then JOB APPLICATIONS (30 min)"),
                (23 * 60 + 15, 23 * 60 + 30, "Break"),
                (23 * 60 + 30, 25 * 60, "BUFFER, only if setup or practice ran over; otherwise rest (no new work)"),
                (25 * 60, 26 * 60, "Wind down; sleep by 02:00")]
        schedule = [[span(a, b), t] for a, b, t in rows]
        build_label = f"PRACTICE - {label(build)} (+ 1h 30m setup at 15:30; F01 is tomorrow)"
        work_minutes = 15 + learn + 90 + build + 90
    elif kind == "build":
        plan_minutes, plan_text = plan_block(day)
        build = WORK_MINUTES - plan_minutes - learn
        assert build >= 120, f"Day {day['day']}: only {build} min left to build"
        first = []  # company work that comes out of the build time, as its own rows
        if day.get("rituals", {}).get("incident"):
            first.append((45, f"INCIDENT DRILL {day['rituals']['incident']} (45 min, you're on call): see today's company notes"))
        if any(x.startswith("RFC") for x in day.get("company", [])):
            first.append((30, "RFC (30 min): a one-page design note for today's ticket, reviewed before you code"))
        tasks = [(plan_minutes, plan_text),
                 (learn, "LEARN: today's resources, in order; notes in your own words"),
                 *first,
                 (build - sum(m for m, _ in first), "BUILD: today's ticket on a branch, with a test. Type it yourself; use AI only to explain errors")]
        evening = ("SHIP (60 min): lint + tests, then a code review: ask Claude Code to review your diff (it reviews, you fix); "
                   "CHANGELOG line, PR 'Closes #N', merge on green CI; 'Explain it' out loud; learning log. " + evening_tail(day))
        schedule = weekday_timetable([t for t in tasks if t[0] > 0], content_block(day), evening, gym)
        build_label = f"BUILD - {label(build)}"
        work_minutes = WORK_MINUTES + 60 + 90 + (0 if gym else 90)
    elif kind == "depth":
        # The timed drill gets 19:00-21:00 to itself; lessons fill the morning and afternoon, and any afternoon
        # time left over is extra learning. Depth days never have gym (that week's gym moves to Wednesday).
        day_blocks = (WORK_BLOCKS if gym else NO_GYM_BLOCKS)[:2]
        before_evening = sum(end - start for start, end in day_blocks)
        assert 30 + learn <= before_evening, f"Day {day['day']}: lessons run into the drill block"
        build = 120
        extra = before_evening - 30 - learn
        tasks = [(30, "PLAN: STANDUP (5 min, written)" + (" + ON-CALL CHECK" if day["day"] >= 17 else "") +
                      (", yesterday's Exercism exercise (15–20 min, no AI)" if day.get("exercism") else ", today's goal")),
                 (learn, "LEARN: today's resources, slowly; pause and type out every example")]
        if extra:
            tasks.append((extra, "EXTRA LEARNING (no gym on depth days): slow down on today's lessons, re-type the "
                                 "examples, and rehearse the drill task in your head"))
        work = fill_work_blocks([t for t in tasks if t[0] > 0], day_blocks)
        rows = [(9 * 60, 10 * 60, "Breakfast + fresh-up")] + work[10 * 60] + [(13 * 60, 14 * 60, "Lunch + break")] + work[14 * 60]
        if gym:
            rows.append((16 * 60, 17 * 60 + 30, "Gym + meals"))
        rows += [(17 * 60 + 30, 18 * 60, "Rest" if gym else "Rest + a snack"), (18 * 60, 19 * 60, content_block(day)),
                 (19 * 60, 21 * 60, "LIVE DRILL (2 h in one go): timer on, no AI, no notes; then compare with your real code and list the gaps"),
                 (21 * 60, 21 * 60 + 45, "Dinner + break"),
                 (21 * 60 + 45, 23 * 60 + 15, ("EXPLAIN (45 min): answer today's questions out loud (record yourself), write the "
                                              "learning log, mark shaky answers. Then SPRINT PLANNING (15 min): this week's tickets "
                                              "and sprint goal. Then JOB APPLICATIONS (30 min)")
                                             if day.get("rituals", {}).get("sprint_planning") else
                                             ("EXPLAIN (60 min): answer today's questions out loud (record yourself), write the "
                                              "learning log, mark shaky answers. " + evening_tail(day))),
                 (23 * 60 + 15, 23 * 60 + 30, "Break"), (23 * 60 + 30, 26 * 60, OWN_TIME)]
        schedule = [[span(a, b), t] for a, b, t in rows]
        build_label = f"BUILD (live drill, no AI) - {label(build)}"
        work_minutes = before_evening + build + 60 + 90
    elif kind == "review" and day["day"] == 45:
        build = 345  # release + FDE simulation + mock loop
        tasks = [(90, "RELEASE v1.1.0: changelog, tag, GitHub release with notes + 60-second demo, close the milestone"),
                 (120, "FDE SIMULATION: record it; a 30-min discovery call with a friend as the customer, then adapt ShipReady to their 10 docs and write a one-page pilot plan"),
                 (135, "MOCK LOOP: 45-min Python live-coding (no AI), 45-min system design, 30-min project deep-dive, 15-min behavioural")]
        schedule = weekday_timetable(tasks, "LINKEDIN / X: post the v1.1.0 release (demo + link)",
                                     "JOB HUNT (45 min): weekly pipeline review + follow-ups. Then resume + LinkedIn updated with v1.1.0 numbers (30 min); learning log",
                                     True, slot_text="Break: rest before the evening mock-loop round (no gym on Sundays)")
        build_label = f"BUILD - {label(build)} (release 1h 30m + FDE simulation 2h + mock loop 2h 15m)"
        work_minutes = 345 + 60 + 75
    elif kind == "review" and not day.get("release"):
        # Sun 17 Jan: buffer + customer #2 kickoff + mock #3; v1.0.0 ships on launch day
        build = 270
        rows = [(9 * 60, 10 * 60, "Breakfast + fresh-up"),
                *([(10 * 60, 10 * 60 + 20, "EXERCISM: yesterday's exercise, from memory (no AI)")] if day.get("exercism") else []),
                (10 * 60 + (20 if day.get("exercism") else 0), 13 * 60, "BUFFER: close the top 2 user-feedback issues; run the verification checklist"),
                (13 * 60, 14 * 60, "Lunch + break"),
                (14 * 60, 16 * 60, "CUSTOMER #2 KICKOFF: build the Larkspur Health pack (MedlinePlus summaries, 10 golden questions, PII patterns) and run the evals"),
                (16 * 60, 17 * 60 + 30, "Rest (no gym on Sundays)"),
                (17 * 60 + 30, 18 * 60, "Rest"),
                (18 * 60, 19 * 60, "LINKEDIN / X: 'same engine, new industry' post (20 min) + connection messages (40 min)"),
                (19 * 60, 20 * 60 + 15, "MOCK INTERVIEW #3: 2-minute demo + system design + behavioural (record it)"),
                (20 * 60 + 15, 20 * 60 + 30, "RETRO (15 min): what went well, what didn't, one change for launch week"),
                (20 * 60 + 30, 23 * 60 + 30, "Free evening (dinner at 21:00): Sunday is lighter"),
                (23 * 60 + 30, 26 * 60, OWN_TIME)]
        schedule = [[span(s, e), t] for s, e, t in rows]
        build_label = f"BUILD - {label(build)} (buffer 3h + customer #2 2h + mock 1h 15m)"
        work_minutes = 270 + 60 + 15
    elif kind == "review":
        build = 240
        rows = [(9 * 60, 10 * 60, "Breakfast + fresh-up"),
                *([(10 * 60, 10 * 60 + 20, "EXERCISM: yesterday's exercise, from memory (no AI)")] if day.get("exercism") else []),
                (10 * 60 + (20 if day.get("exercism") else 0), 12 * 60, "BUFFER: finish or carry over any open feature of the week; fix bugs"),
                (12 * 60, 13 * 60, "RELEASE (part 1 of 2): changelog, version bump, tag"),
                (13 * 60, 14 * 60, "Lunch + break"),
                (14 * 60, 15 * 60, "RELEASE (part 2 of 2): GitHub release with notes + 60-second demo, close the milestone; DEMO + RETRO (15 min)"),
                (15 * 60, 16 * 60, "Free"),
                (16 * 60, 17 * 60 + 30, "Optional: extra learning on the week's shaky topics, or rest (no gym on Sundays)"),
                (17 * 60 + 30, 18 * 60, "Rest"),
                (18 * 60, 19 * 60, "LINKEDIN / X: this week's release (demo + link)"),
                (19 * 60, 20 * 60, "JOB HUNT: weekly pipeline review + follow-ups"),
                (20 * 60, 23 * 60 + 30, "Free evening (dinner at 21:00): Sunday is lighter"),
                (23 * 60 + 30, 26 * 60, OWN_TIME)]
        schedule = [[span(s, e), t] for s, e, t in rows]
        build_label = f"BUILD - {label(build)} (buffer 2h + release 2h)"
        work_minutes = 240 + 60 + 60
    elif kind == "setup":
        # Day 2 (Wed 9 Dec): first day at the company (simulation). Onboarding, CS50P Lecture 0 + Lecture 2 to 57:02,
        # Day 1's Exercism (it needs functions), F01, the two API keys, OKRs and the customer kickoff call. No gym on Wednesdays.
        build = 150
        first = 110  # CS50P Lecture 0 (1h 46m) + a short break
        tasks = [(30, "ONBOARDING (30 min): read the company handbook and Kestrel Bank's customer brief (private playbook), then ticket #1"),
                 (first, "LEARN: CS50P Lecture 0 (functions, return values, split); type every example"),
                 (20, "EXERCISM: Day 1's exercise, now that you know functions (no AI)") if day.get("exercism") else (0, ""),
                 (learn - first, "LEARN: CS50P Lecture 2 up to 57:02 (loops, lists, len, dictionaries), then the Gemini API-key page"),
                 (build, "BUILD: F01 on a branch, with 2 tests. Type it yourself; use AI only to explain errors"),
                 (20, "SETUP: Gemini and Groq API keys into a password manager; a DeepLearning.AI account"),
                 (15, "OKRs (15 min): your quarter's objective and 3 measurable key results")]
        work = fill_work_blocks([t for t in tasks if t[0] > 0])
        rows = ([(9 * 60, 10 * 60, "Breakfast + fresh-up")] + work[10 * 60] + [(13 * 60, 14 * 60, "Lunch + break")] + work[14 * 60]
                + [(16 * 60, 17 * 60 + 30, "Rest (no gym on Wednesdays): away from the screen"), (17 * 60 + 30, 18 * 60, "Rest + a snack"),
                   (18 * 60, 19 * 60, "CUSTOMER CALL (30 min, roleplay with Claude; prompt in your private playbook): Kestrel Bank kickoff. "
                                      "Then LINKEDIN / X: announce your 45-day public build (20 min) + connection messages (10 min)")]
                + work[19 * 60]
                + [(21 * 60, 21 * 60 + 45, "Dinner + break"),
                   (21 * 60 + 45, 23 * 60 + 15, "SHIP (60 min): lint + tests, a Claude Code review of your diff (it reviews, you fix), "
                                                "CHANGELOG line, PR 'Closes #1', merge on green CI; learning log. Then JOB HUNT (30 min): "
                                                "create the application tracker with 10 target companies"),
                   (23 * 60 + 15, 23 * 60 + 30, "Break"), (23 * 60 + 30, 26 * 60, OWN_TIME)])
        schedule = [[span(a, b), t] for a, b, t in rows]
        build_label = f"BUILD - {label(build)} (F01) + 20 min setup"
        work_minutes = sum(m for m, _ in tasks) + 60 + 90  # + the 18:00 call/post hour and the ship block
    elif kind == "launch":
        # Day 45 (Thu 21 Jan): launch day with the v1.0.0 release
        build = 375
        tasks = [(90, "RELEASE v1.0.0: changelog, tag, GitHub release with notes + 60-second demo, close the milestone"),
                 (150, "CUSTOMER SIMULATION: record it; a friend plays Larkspur Health's operations lead: a 30-min go-live review on their pack's eval results, then a one-page pilot plan"),
                 (135, "MOCK LOOP: 45-min Python live-coding (no AI), 45-min system design, 30-min project deep-dive, 15-min behavioural")]
        schedule = weekday_timetable(tasks, "LINKEDIN / X: launch post with the v1.0.0 demo",
                                     "RETRO + OKR FINAL REVIEW (15 min). JOB HUNT (45 min): pipeline review + follow-ups. Then resume + LinkedIn updated with real numbers (30 min)",
                                     gym)
        build_label = f"BUILD - {label(build)} (release 1h 30m + customer simulation 2h 30m + mock loop 2h 15m)"
        work_minutes = 375 + 60 + 75 + (0 if gym else 90)
    elif kind == "light":
        build = 75
        blocks = [(15 if day.get("exercism") else 0, "Optional: yesterday's Exercism exercise, from memory (no AI)"),
                  (learn, "LEARN: today's short reading, no rush"),
                  (build, "BUILD (light): today's small task, nothing more"),
                  (15, "Explain today's one question out loud; 5 lines in the learning log")]
        blocks = [(m, t) for m, t in blocks if m > 0]
        total = sum(m for m, _ in blocks)
        assert total <= LIGHT_DAY_LIMIT, f"Day {day['day']} is a light day but needs {total} min"
        rows, now = [(9 * 60, 10 * 60, "Breakfast + fresh-up")], 10 * 60
        for minutes, text in blocks:
            rows.append((now, now + minutes, text))
            now += minutes
        if gym:
            rows += [(now, 16 * 60, "The rest of the day is yours"), (16 * 60, 17 * 60 + 30, "Gym (a holiday, so optional)"),
                     (17 * 60 + 30, 23 * 60 + 30, "The rest of the day is yours")]
        else:
            rows.append((now, 23 * 60 + 30, "The rest of the day is yours"))
        schedule = [[span(s, e), t] for s, e, t in rows]
        build_label = f"BUILD (light) - {label(build)}"
        work_minutes = total
    else:
        raise ValueError(f"unknown day type {kind}")

    learn_label = f"LEARN (IN THIS ORDER) - {label(learn)}" if learn else "LEARN - no new lessons today"
    day["times"] = {
        "learn_minutes": learn,
        "build_minutes": build,
        "learn_label": learn_label,
        "build_label": build_label,
        # this plan's working time for the day: no meals, gym, breaks or own work
        "total_label": label(work_minutes),
    }
    day["schedule"] = schedule


TEMPLATES = {
    "weekday": [["09:00-10:00", "Breakfast + fresh-up"],
                ["10:00-13:00", "PLAN + EXERCISM (30 min), then LEARN: today's resources in order"],
                ["13:00-14:00", "Lunch + break"],
                ["14:00-16:00", "LEARN (if any left), then BUILD: today's feature on a branch, with a test"],
                ["16:00-17:30", "Gym + meals on Mon, Tue, Thu, Fri; EXTRA LEARNING on the other days"], ["17:30-18:00", "Rest"],
                ["18:00-19:00", CONTENT],
                ["19:00-21:00", "BUILD: finish today's feature; any time left is buffer"],
                ["21:00-21:45", "Dinner + break"],
                ["21:45-23:15", "SHIP (60 min, with a Claude Code review of your diff), then JOB APPLICATIONS (30 min)"],
                ["23:15-23:30", "Break"], ["23:30-02:00", OWN_TIME]],
    "depth": [["09:00-10:00", "Breakfast + fresh-up"],
              ["10:00-13:00", "PLAN + EXERCISM (30 min), then LEARN slowly: type out every example"],
              ["13:00-14:00", "Lunch + break"],
              ["14:00-16:00", "LEARN (continued)"],
              ["16:00-17:30", "EXTRA LEARNING (no gym on depth days: that week's gym moves to Wednesday)"], ["17:30-18:00", "Rest"],
              ["18:00-19:00", CONTENT],
              ["19:00-21:00", "LIVE DRILL (2 h in one go): timer on, no AI, no notes; compare with your real code"],
              ["21:00-21:45", "Dinner + break"],
              ["21:45-23:15", "EXPLAIN (60 min, out loud, recorded), then JOB APPLICATIONS (30 min)"],
              ["23:15-23:30", "Break"], ["23:30-02:00", OWN_TIME]],
    "sunday": [["09:00-10:00", "Breakfast + fresh-up"],
               ["10:00-12:00", "BUFFER: finish or carry over the week's open feature; fix bugs"],
               ["12:00-15:00", "RELEASE (2 h, around lunch at 13:00): changelog, tag, GitHub release + demo"],
               ["15:00-16:00", "Free"], ["16:00-17:30", "Optional extra learning or rest (no gym on Sundays)"], ["17:30-18:00", "Rest"],
               ["18:00-19:00", "LINKEDIN / X: this week's release"],
               ["19:00-20:00", "JOB HUNT: weekly pipeline review + follow-ups"],
               ["20:00-23:30", "Free evening: Sunday is lighter"], ["23:30-02:00", OWN_TIME]],
    "light": [["09:00-10:00", "Breakfast + fresh-up"],
              ["10:00-12:00", "About 2 hours: optional Exercism, a short reading, one small task, 5 lines in the log"],
              ["12:00-23:30", "The rest of the day is yours"]],
    "setup": [["09:00-10:00", "Breakfast + fresh-up"],
              ["10:00-13:00", "LEARN: CS50P Lecture 0, then Day 1's Exercism, then Lecture 2 to 57:02"],
              ["13:00-14:00", "Lunch + break"],
              ["14:00-16:00", "LEARN (finish), then BUILD: F01"],
              ["16:00-18:00", "Rest (no gym on Sundays)"],
              ["18:00-19:00", "LINKEDIN / X: announce your public build, then connection messages"],
              ["19:00-21:00", "BUILD: F01 (finish), then the Gemini and Groq API keys"],
              ["21:00-21:45", "Dinner + break"],
              ["21:45-23:15", "SHIP: PR 'Closes #1', then the application tracker"],
              ["23:15-23:30", "Break"], ["23:30-02:00", OWN_TIME]],
}


def main():
    curriculum = json.loads(CURRICULUM_FILE.read_text())
    resources = json.loads(RESOURCES_FILE.read_text())
    learn_by_day = {}
    for resource in resources:
        learn_by_day[resource["day"]] = learn_by_day.get(resource["day"], 0) + resource["plan_minutes"]

    gym = gym_dates(curriculum)
    for day in curriculum["days"]:
        exact = learn_by_day.get(day["day"], 0)
        learn = round_up_15(exact)
        plan_day(day, learn, day["day"] in gym)
        day["times"]["learn_exact_label"] = label(exact) if exact else ""
        times = day["times"]
        print(f"Day {day['day']:2d} {day['type']:6s} {times['learn_label']:34s} | "
              f"{times['build_label']:42s} | plan work {times['total_label']:7s} | {'gym' if day['day'] in gym else ''}")

    curriculum["schedules"] = TEMPLATES
    CURRICULUM_FILE.write_text(json.dumps(curriculum, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
