"""
plan_day_times_45.py — (45-day roadmap) work out how long each day's LEARN and BUILD parts take, and write a timetable for every day.

LEARN time = the full length of every resource that day (resources.json, field plan_minutes, which always
matches the length shown next to the resource), rounded up to 15 min.
BUILD time depends on the kind of day:
  build  (feature day): LEARN + BUILD = 6 hours, but BUILD never gets less than 2.5 hours
  depth  (depth day):   BUILD = a live drill with no AI: 2 hours, or 1 hour when the lessons run past 4.5 hours
  review (Sunday):      no new lessons; BUILD = 2 h buffer + 2 h release
  setup  (Day 0):       BUILD = 4 hours of installs, accounts and checks
  light  (holiday):     a short reading + a 1h 15m small task; at most 3 hours for the whole day

Writes "times" and "schedule" into roadmap-site/data/curriculum.json.
Run after verify_resources.py:  python3 scripts/r45/plan_day_times_45.py
"""
import json
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent.parent / "roadmap-site" / "45" / "data"
CURRICULUM_FILE = DATA / "curriculum.json"
RESOURCES_FILE = DATA / "resources.json"

LIGHT_DAY_LIMIT = 180  # minutes: holidays stay at 2-3 hours


def round_up_15(minutes):
    return math.ceil(minutes / 15) * 15


def label(minutes):
    """90 -> '1h 30m', 45 -> '45 min', 120 -> '2h'."""
    if minutes < 60:
        return f"{minutes} min"
    hours, rest = divmod(minutes, 60)
    return f"{hours}h {rest}m" if rest else f"{hours}h"


def clock(minutes_after_midnight):
    hours, minutes = divmod(minutes_after_midnight, 60)
    return f"{hours:02d}:{minutes:02d}"


def build_timetable(start, blocks):
    """blocks = [(minutes, text), ...] -> [["07:00-07:30", text], ...]"""
    rows, now = [], start
    for minutes, text in blocks:
        rows.append([f"{clock(now)}-{clock(now + minutes)}", text])
        now += minutes
    return rows


def plan_day(day, learn):
    kind = day["type"]
    if kind == "build":
        build = max(150, 360 - learn)
        blocks = [
            (30, "Plan: open today's issue, re-read yesterday's learning log, today's Exercism exercise (15–20 min, no AI)"),
            (learn, "LEARN: today's resources, in order; notes in your own words"),
            (build, "BUILD: today's feature on a branch, with a test. Type it yourself; use AI only to explain errors"),
            (60, "Lunch / walk"),
            (75, "JOB HUNT: applications + referral outreach"),
            (60, "SHIP: lint + tests, then an AI review: ask Claude Code to review your diff (it reviews, you fix); CHANGELOG line, PR 'Closes #N', merge on green CI; 'Explain it' out loud; learning log"),
        ]
        build_label = f"BUILD - {label(build)}"
        start = 7 * 60
    elif kind == "depth":
        build = min(120, max(60, 390 - learn))  # long-lesson depth days get a shorter (1 h) drill
        blocks = [
            (30, "Plan + today's Exercism exercise (15–20 min, no AI)"),
            (learn, "LEARN: today's resources, slowly; pause and type out every example"),
            (build, "LIVE DRILL: timer on, no AI, no notes; then compare with your real code and list the gaps"),
            (60, "Lunch / walk"),
            (75, "JOB HUNT: applications + referral outreach"),
            (60, "EXPLAIN: answer today's questions out loud (record yourself), write the learning log"),
        ]
        build_label = f"BUILD (live drill, no AI) - {label(build)}"
        start = 7 * 60
    elif kind == "review" and day["day"] == 45:
        build = 345  # release + FDE simulation + mock loop
        blocks = [
            (90, "RELEASE v1.1.0: changelog, tag, GitHub release with notes + 60-second demo of the UI, close the milestone"),
            (120, "FDE SIMULATION (record it): 30-min discovery call with a friend as the customer, then adapt ShipReady to their 10 docs and write a one-page pilot plan"),
            (60, "Lunch / walk"),
            (135, "MOCK LOOP: 45-min Python live-coding (no AI), 45-min system design, 30-min project deep-dive, 15-min behavioural"),
            (45, "JOB HUNT: weekly pipeline review + follow-ups"),
            (30, "Resume + LinkedIn updated with v1.1.0 numbers; learning log"),
        ]
        build_label = f"BUILD - {label(build)} (release 1h 30m + FDE simulation 2h + mock loop 2h 15m)"
        start = 9 * 60
    elif kind == "review":
        build = 240
        blocks = [
            (120, "BUFFER: finish or carry over any open feature of the week; fix bugs"),
            (120, "RELEASE: changelog, version bump, tag, GitHub release with notes + 60-second demo, close the milestone"),
            (60, "Lunch / walk"),
            (60, "JOB HUNT: weekly pipeline review + follow-ups"),
            (60, "LinkedIn post: this week's release (demo + link)"),
        ]
        build_label = f"BUILD - {label(build)} (buffer 2h + release 2h)"
        start = 9 * 60
    elif kind == "setup":
        build = 240
        blocks = [
            (learn, "LEARN: the setup guides for today, in order"),
            (build, "SETUP: tools, Exercism (hello-world), free accounts and keys, Docker, Claude Code, workspace"),
            (60, "Lunch / walk"),
            (45, "JOB HUNT: create the application tracker and add 10 target companies"),
            (30, "Write learning-log/day-00.md; answer the 'Explain it' questions"),
        ]
        build_label = f"BUILD (setup) - {label(build)}"
        start = 9 * 60
    elif kind == "light":
        build = 75
        blocks = [
            (15, "Optional: today's tiny Exercism exercise, no AI"),
            (learn, "LEARN: today's short reading, no rush"),
            (build, "BUILD (light): today's small task, nothing more"),
            (15, "Explain today's one question out loud; 5 lines in the learning log. Then the day is yours."),
        ]
        build_label = f"BUILD (light) - {label(build)}"
        start = 10 * 60
        total = sum(minutes for minutes, _ in blocks)
        assert total <= LIGHT_DAY_LIMIT, f"Day {day['day']} is a light day but needs {total} min"
    else:
        raise ValueError(f"unknown day type {kind}")

    blocks = [(minutes, text) for minutes, text in blocks if minutes > 0]
    learn_label = f"LEARN (IN THIS ORDER) - {label(learn)}" if learn else "LEARN - no new lessons today"
    day["times"] = {
        "learn_minutes": learn,
        "build_minutes": build,
        "learn_label": learn_label,
        "build_label": build_label,
        # working time for the whole day, not counting lunch
        "total_label": label(sum(minutes for minutes, text in blocks if not text.startswith("Lunch"))),
    }
    day["schedule"] = build_timetable(start, blocks)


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
              f"{times['build_label']:42s} | whole day {times['total_label']}")

    CURRICULUM_FILE.write_text(json.dumps(curriculum, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
