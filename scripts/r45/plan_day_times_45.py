"""
plan_day_times_45.py — (45-day roadmap) LEARN and BUILD times per day, and a timetable that follows the
user's own daily schedule (from 4 Dec 2026):

  02:00-09:00 sleep · 09:00-10:00 breakfast · 10:00-13:00 learn + build · 13:00-14:00 lunch
  14:00-16:00 learn + build · 16:00-17:30 gym + meals · 17:30-18:00 rest · 18:00-19:00 LinkedIn/X + job connects
  19:00-21:00 learn + build · 21:00-21:45 dinner · 21:45-23:15 ship + job applications · 23:15-23:30 break
  23:30-02:00 own work (outside this plan)

LEARN time = the full length of every resource that day (resources.json plan_minutes), rounded up to 15 min.
The three learn + build blocks give 7 hours a day:
  build  (feature day): 30 min plan + Exercism, then LEARN, then BUILD = the rest of the 7 hours (at least 2 h)
  depth  (depth day):   30 min plan + Exercism, LEARN, then a live drill with no AI (up to 2 h)
  review (Sunday):      buffer 2 h + release 2 h, then the afternoon and evening are lighter
  setup  (Day 0):       LEARN + 4 h of setup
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


def fill_work_blocks(tasks):
    """Lay tasks [(minutes, text)] into the three learn + build blocks, splitting a task across blocks if needed.
    Returns {block_start: [(start, end, text), ...]}."""
    assert sum(m for m, _ in tasks) <= WORK_MINUTES, f"{sum(m for m, _ in tasks)} min do not fit in {WORK_MINUTES}"
    placed = {start: [] for start, _ in WORK_BLOCKS}
    pieces = []  # (task index, start, end, block)
    block, now = 0, WORK_BLOCKS[0][0]
    for index, (minutes, text) in enumerate(tasks):
        left = minutes
        while left > 0:
            start, end = WORK_BLOCKS[block]
            if now >= end:
                block += 1
                now = WORK_BLOCKS[block][0]
                continue
            take = min(left, end - now)
            pieces.append((index, now, now + take, WORK_BLOCKS[block][0]))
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
    last_block_start, last_block_end = WORK_BLOCKS[block]
    if now < last_block_end:
        placed[last_block_start].append((now, last_block_end, "BUFFER: catch up on anything unfinished, or stop early"))
    return placed


def weekday_timetable(tasks, content_text, evening_text):
    work = fill_work_blocks(tasks)
    rows = [(9 * 60, 10 * 60, "Breakfast + fresh-up")]
    rows += work[10 * 60]
    rows.append((13 * 60, 14 * 60, "Lunch + break"))
    rows += work[14 * 60]
    rows += [(16 * 60, 17 * 60 + 30, "Gym + meals"), (17 * 60 + 30, 18 * 60, "Rest"),
             (18 * 60, 19 * 60, content_text)]
    rows += work[19 * 60]
    rows += [(21 * 60, 21 * 60 + 45, "Dinner + break"), (21 * 60 + 45, 23 * 60 + 15, evening_text),
             (23 * 60 + 15, 23 * 60 + 30, "Break"), (23 * 60 + 30, 26 * 60, OWN_TIME)]
    return [[span(s, e), t] for s, e, t in rows]


CONTENT = "LINKEDIN / X + JOB CONNECTS: post about today's work (20 min), then connection and referral messages (40 min)"


def plan_day(day, learn):
    kind = day["type"]
    work_minutes = 0
    if kind == "build":
        build = WORK_MINUTES - 30 - learn
        assert build >= 120, f"Day {day['day']}: only {build} min left to build"
        tasks = [(30, "PLAN + EXERCISM: open today's issue, re-read yesterday's learning log, today's Exercism exercise (15–20 min, no AI)"),
                 (learn, "LEARN: today's resources, in order; notes in your own words"),
                 (build, "BUILD: today's feature on a branch, with a test. Type it yourself; use AI only to explain errors")]
        evening = ("SHIP (60 min): lint + tests, then an AI review: ask Claude Code to review your diff (it reviews, you fix); "
                   "CHANGELOG line, PR 'Closes #N', merge on green CI; 'Explain it' out loud; learning log. "
                   "Then JOB APPLICATIONS (30 min)")
        schedule = weekday_timetable([t for t in tasks if t[0] > 0], CONTENT, evening)
        build_label = f"BUILD - {label(build)}"
        work_minutes = WORK_MINUTES + 60 + 90
    elif kind == "depth":
        build = min(120, WORK_MINUTES - 30 - learn)  # long-lesson depth days get a shorter drill
        assert build >= 45, f"Day {day['day']}: drill would be {build} min"
        tasks = [(30, "PLAN + EXERCISM: today's Exercism exercise (15–20 min, no AI)"),
                 (learn, "LEARN: today's resources, slowly; pause and type out every example"),
                 (build, "LIVE DRILL: timer on, no AI, no notes; then compare with your real code and list the gaps")]
        evening = ("EXPLAIN (60 min): answer today's questions out loud (record yourself), write the learning log, "
                   "mark shaky answers. Then JOB APPLICATIONS (30 min)")
        schedule = weekday_timetable([t for t in tasks if t[0] > 0], CONTENT, evening)
        build_label = f"BUILD (live drill, no AI) - {label(build)}"
        work_minutes = 30 + learn + build + 60 + 90
    elif kind == "review" and day["day"] == 45:
        build = 345  # release + FDE simulation + mock loop
        tasks = [(90, "RELEASE v1.1.0: changelog, tag, GitHub release with notes + 60-second demo, close the milestone"),
                 (120, "FDE SIMULATION: record it; a 30-min discovery call with a friend as the customer, then adapt ShipReady to their 10 docs and write a one-page pilot plan"),
                 (135, "MOCK LOOP: 45-min Python live-coding (no AI), 45-min system design, 30-min project deep-dive, 15-min behavioural")]
        schedule = weekday_timetable(tasks, "LINKEDIN / X: post the v1.1.0 release (demo + link)",
                                     "JOB HUNT (45 min): weekly pipeline review + follow-ups. Then resume + LinkedIn updated with v1.1.0 numbers (30 min); learning log")
        build_label = f"BUILD - {label(build)} (release 1h 30m + FDE simulation 2h + mock loop 2h 15m)"
        work_minutes = 345 + 60 + 75
    elif kind == "review":
        build = 240
        rows = [(9 * 60, 10 * 60, "Breakfast + fresh-up"),
                (10 * 60, 12 * 60, "BUFFER: finish or carry over any open feature of the week; fix bugs"),
                (12 * 60, 13 * 60, "RELEASE (part 1 of 2): changelog, version bump, tag"),
                (13 * 60, 14 * 60, "Lunch + break"),
                (14 * 60, 15 * 60, "RELEASE (part 2 of 2): GitHub release with notes + 60-second demo, close the milestone"),
                (15 * 60, 16 * 60, "Free"),
                (16 * 60, 17 * 60 + 30, "Gym + meals"), (17 * 60 + 30, 18 * 60, "Rest"),
                (18 * 60, 19 * 60, "LINKEDIN / X: this week's release (demo + link)"),
                (19 * 60, 20 * 60, "JOB HUNT: weekly pipeline review + follow-ups"),
                (20 * 60, 23 * 60 + 30, "Free evening (dinner at 21:00): Sunday is lighter"),
                (23 * 60 + 30, 26 * 60, OWN_TIME)]
        schedule = [[span(s, e), t] for s, e, t in rows]
        build_label = f"BUILD - {label(build)} (buffer 2h + release 2h)"
        work_minutes = 240 + 60 + 60
    elif kind == "setup":
        build = 240
        tasks = [(learn, "LEARN: the setup guides for today, in order"),
                 (build, "SETUP: tools, Exercism (hello-world), free accounts and keys, Docker, Claude Code, workspace"),
                 (45, "JOB HUNT: create the application tracker and add 10 target companies"),
                 (30, "Write learning-log/day-00.md; answer the 'Explain it' questions")]
        schedule = weekday_timetable(tasks, "LINKEDIN / X: announce your 45-day public build (20 min), then connection messages (40 min)",
                                     "Check every tool runs (uv, git, gh, docker, exercism, claude); finish anything left from setup")
        build_label = f"BUILD (setup) - {label(build)}"
        work_minutes = learn + build + 75 + 60
    elif kind == "light":
        build = 75
        blocks = [(15, "Optional: today's tiny Exercism exercise, no AI"),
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
                ["16:00-17:30", "Gym + meals"], ["17:30-18:00", "Rest"],
                ["18:00-19:00", CONTENT],
                ["19:00-21:00", "BUILD: finish today's feature; any time left is buffer"],
                ["21:00-21:45", "Dinner + break"],
                ["21:45-23:15", "SHIP (60 min, with a Claude Code review of your diff), then JOB APPLICATIONS (30 min)"],
                ["23:15-23:30", "Break"], ["23:30-02:00", OWN_TIME]],
    "depth": [["09:00-10:00", "Breakfast + fresh-up"],
              ["10:00-13:00", "PLAN + EXERCISM (30 min), then LEARN slowly: type out every example"],
              ["13:00-14:00", "Lunch + break"],
              ["14:00-16:00", "LEARN (continued)"],
              ["16:00-17:30", "Gym + meals"], ["17:30-18:00", "Rest"],
              ["18:00-19:00", CONTENT],
              ["19:00-21:00", "LIVE DRILL: timer on, no AI, no notes (1-2 h); compare with your real code"],
              ["21:00-21:45", "Dinner + break"],
              ["21:45-23:15", "EXPLAIN (60 min, out loud, recorded), then JOB APPLICATIONS (30 min)"],
              ["23:15-23:30", "Break"], ["23:30-02:00", OWN_TIME]],
    "sunday": [["09:00-10:00", "Breakfast + fresh-up"],
               ["10:00-12:00", "BUFFER: finish or carry over the week's open feature; fix bugs"],
               ["12:00-15:00", "RELEASE (2 h, around lunch at 13:00): changelog, tag, GitHub release + demo"],
               ["15:00-16:00", "Free"], ["16:00-17:30", "Gym + meals"], ["17:30-18:00", "Rest"],
               ["18:00-19:00", "LINKEDIN / X: this week's release"],
               ["19:00-20:00", "JOB HUNT: weekly pipeline review + follow-ups"],
               ["20:00-23:30", "Free evening: Sunday is lighter"], ["23:30-02:00", OWN_TIME]],
    "light": [["09:00-10:00", "Breakfast + fresh-up"],
              ["10:00-12:00", "About 2 hours: optional Exercism, a short reading, one small task, 5 lines in the log"],
              ["12:00-23:30", "The rest of the day is yours"]],
    "setup": [["09:00-10:00", "Breakfast + fresh-up"],
              ["10:00-13:00", "LEARN: the setup guides, then SETUP: tools, accounts, keys"],
              ["13:00-14:00", "Lunch + break"],
              ["14:00-16:00", "SETUP (continued): Docker, Exercism, Claude Code, workspace"],
              ["16:00-17:30", "Gym + meals"], ["17:30-18:00", "Rest"],
              ["18:00-19:00", "LINKEDIN / X: announce your public build, then connection messages"],
              ["19:00-21:00", "SETUP (finish), JOB HUNT: application tracker, learning log"],
              ["21:00-21:45", "Dinner + break"],
              ["21:45-23:15", "Check every tool runs; finish anything left"],
              ["23:15-23:30", "Break"], ["23:30-02:00", OWN_TIME]],
}


def main():
    curriculum = json.loads(CURRICULUM_FILE.read_text())
    resources = json.loads(RESOURCES_FILE.read_text())
    learn_by_day = {}
    for resource in resources:
        learn_by_day[resource["day"]] = learn_by_day.get(resource["day"], 0) + resource["plan_minutes"]

    for day in curriculum["days"]:
        exact = learn_by_day.get(day["day"], 0)
        learn = round_up_15(exact)
        plan_day(day, learn)
        day["times"]["learn_exact_label"] = label(exact) if exact else ""
        times = day["times"]
        print(f"Day {day['day']:2d} {day['type']:6s} {times['learn_label']:34s} | "
              f"{times['build_label']:42s} | plan work {times['total_label']}")

    curriculum["schedules"] = TEMPLATES
    CURRICULUM_FILE.write_text(json.dumps(curriculum, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
