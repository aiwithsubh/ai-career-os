"""remap3.py — (45-day roadmap) restart on Tue 8 Dec 2026 with Day 2 on Wed 9 Dec (user's request, 2026-12-08).

Day 1 was done on Sat 5 Dec and keeps its content. The new Day 1 date is 8 Dec only so that every later day number
matches its date (Day N = 8 Dec + N - 1). Sundays and the four holidays keep their dates; every other day slides
into the free slots in the same order. Three features now fall after Sunday 17 Jan, so v1.0.0 ships on launch day
(Day 45, Thu 21 Jan) and Sunday 17 Jan becomes a buffer + second-customer day.
"""
import re
from datetime import date, timedelta

START3 = date(2026, 12, 8)
DAY1_DONE_ON = "Sat 5 Dec"

OLD_SUNDAYS = [9, 16, 23, 30, 37, 44]          # old release Sundays (old Day 2 was a Sunday but held F01)
OLD_HOLIDAYS = [21, 27, 28, 32]                 # 25 Dec, 31 Dec, 1 Jan, 5 Jan
NEW_SUNDAYS = [n for n in range(1, 46) if (START3 + timedelta(days=n - 1)).weekday() == 6]
HOLIDAY_DATES = [date(2026, 12, 25), date(2026, 12, 31), date(2027, 1, 1), date(2027, 1, 5)]
NEW_HOLIDAYS = [(d - START3).days + 1 for d in HOLIDAY_DATES]
assert NEW_SUNDAYS == [6, 13, 20, 27, 34, 41], NEW_SUNDAYS
assert NEW_HOLIDAYS == [18, 24, 25, 29], NEW_HOLIDAYS

REMAP3 = {1: 1}
REMAP3.update(dict(zip(OLD_SUNDAYS, NEW_SUNDAYS)))
REMAP3.update(dict(zip(OLD_HOLIDAYS, NEW_HOLIDAYS)))
_old_free = [n for n in range(1, 46) if n not in REMAP3]
_new_free = [n for n in range(1, 46) if n not in REMAP3.values()]
assert len(_old_free) == len(_new_free) == 34
REMAP3.update(dict(zip(_old_free, _new_free)))
assert sorted(REMAP3.values()) == list(range(1, 46))

RELEASE_SUNDAYS3 = NEW_SUNDAYS[:5]   # v0.1.0 .. v0.5.0; v1.0.0 ships on Day 45
LAUNCH_DAY = 45


def date_of(n):
    return START3 + timedelta(days=n - 1)


def renumber3(text):
    text = re.sub(r"\bDays (\d+)–(\d+)\b", lambda m: f"Days {REMAP3[int(m.group(1))]}–{REMAP3[int(m.group(2))]}", text)
    text = re.sub(r"\bDay (\d+)\b", lambda m: f"Day {REMAP3[int(m.group(1))]}" if int(m.group(1)) in REMAP3 else m.group(0), text)
    return re.sub(r"learning-log/day-(\d\d)\.md", lambda m: f"learning-log/day-{REMAP3[int(m.group(1))]:02d}.md", text)


def renumber3_all(value):
    if isinstance(value, str):
        return renumber3(value)
    if isinstance(value, list):
        return [renumber3_all(v) for v in value]
    if isinstance(value, dict):
        return {k: (renumber3_all(v) if k not in ("url", "slug") else v) for k, v in value.items()}
    return value


if __name__ == "__main__":
    for old in range(1, 46):
        print(old, "->", REMAP3[old], date_of(REMAP3[old]).strftime("%a %d %b"))
