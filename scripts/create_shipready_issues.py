"""One-time setup: turn roadmap-site/data/features.json into GitHub labels, milestones and issues
on aiwithsubh/shipready, then write each issue number back into features.json.

Safe to re-run, and also the way to push edits: labels and milestones are reused, issues that already
have a number in features.json get their title, body and milestone updated, and new items are created.
Needs the GitHub CLI (`gh`) logged in.
"""

import json
import subprocess
from datetime import date, timedelta
from pathlib import Path

FEATURES_FILE = Path(__file__).resolve().parent.parent / "roadmap-site" / "data" / "features.json"
SITE = "https://aiwithsubh.github.io/ai-career-os/"
START = date(2026, 12, 1)  # Day 1

LABELS = {
    "feature": ("0b6e4f", "One shippable feature (about a day of work)"),
    "later": ("c5a3ff", "Idea for after v1.0.0, not scheduled yet"),
    "user-feedback": ("f2a33a", "Reported by someone who tried ShipReady"),
}


def gh(*args, input_json=None):
    """Run a gh command and return its parsed JSON output (or None)."""
    if input_json:
        args = (*args, "--input", "-")  # send the JSON body on stdin
    result = subprocess.run(
        ["gh", *args], input=json.dumps(input_json) if input_json else None,
        capture_output=True, text=True, check=True,
    )
    return json.loads(result.stdout) if result.stdout.strip() else None


def main():
    plan = json.loads(FEATURES_FILE.read_text())
    repo = plan["repo"]

    # 1. Labels
    existing_labels = {label["name"] for label in gh("label", "list", "--repo", repo, "--json", "name", "--limit", "200")}
    for name, (color, description) in LABELS.items():
        if name not in existing_labels:
            gh("label", "create", name, "--repo", repo, "--color", color, "--description", description)
    print("labels ok")

    # 2. Milestones, one per release
    milestones = {m["title"]: m for m in gh("api", f"repos/{repo}/milestones?state=all&per_page=100")}
    for release in plan["releases"]:
        description = f"{release['title']}. {release['summary']}"
        if release["version"] in milestones and milestones[release["version"]]["description"] != description:
            number = milestones[release["version"]]["number"]
            gh("api", f"repos/{repo}/milestones/{number}", "--method", "PATCH", input_json={"description": description})
        if release["version"] not in milestones:
            milestones[release["version"]] = gh("api", f"repos/{repo}/milestones", "--method", "POST", input_json={
                "title": release["version"],
                "description": f"{release['title']}. {release['summary']}",
                "due_on": f"{release['due']}T18:00:00Z",
            })
    print("milestones ok")

    # 3. Issues (matched by title so a re-run doesn't duplicate)
    all_issues = gh("api", f"repos/{repo}/issues?state=all&per_page=100")
    issues = {i["title"]: i for i in all_issues}
    by_number = {i["number"]: i for i in all_issues}

    def create_issue(title, body, labels, milestone=None, number=None):
        payload = {"title": title, "body": body, "labels": labels,
                   "milestone": milestones[milestone]["number"] if milestone else None}
        if number:  # already on GitHub: keep it in sync with features.json
            current = by_number[number]
            same_milestone = (current["milestone"] or {}).get("number") == payload["milestone"]
            if current["title"] == title and current["body"] == body and same_milestone:
                return current  # nothing changed, so don't touch it
            issue = gh("api", f"repos/{repo}/issues/{number}", "--method", "PATCH", input_json=payload)
            print("synced", number, title)
            return issue
        if title in issues:
            return issues[title]
        issue = gh("api", f"repos/{repo}/issues", "--method", "POST", input_json=payload)
        issues[title] = issue
        print("created", issue["number"], title)
        return issue

    # The scaffold already shipped: record it as a closed issue in v0.0.1, then close that milestone.
    scaffold = create_issue(
        "F00 Scaffold: API skeleton, config, tests, CI, Docker",
        "FastAPI with /health and /ask (fake provider), settings from env vars, LLM client interface, "
        "6 tests, CI (lint + tests + Docker build), Dockerfile, deploy guide.\n\nShipped in v0.0.1.",
        ["feature"], "v0.0.1",
    )
    if scaffold["state"] == "open":
        gh("api", f"repos/{repo}/issues/{scaffold['number']}", "--method", "PATCH",
           input_json={"state": "closed", "state_reason": "completed"})
    gh("api", f"repos/{repo}/milestones/{milestones['v0.0.1']['number']}", "--method", "PATCH",
       input_json={"state": "closed"})

    for feature in plan["features"]:
        day = feature["day"]
        when = (START + timedelta(days=day - 1)).strftime("%a %d %b %Y")
        checklist = "\n".join(f"- [ ] {item}" for item in feature["done_when"])
        body = (
            f"## What and why\n{feature['what']}\n\n"
            f"## Done when\n{checklist}\n"
            "- [ ] One line in `CHANGELOG.md` under `[Unreleased]`\n\n"
            f"**Planned for:** Day {day} ({when}) · **Release:** {feature['release']}\n\n"
            f"What to learn first: [Day {day} on the roadmap site]({SITE}#day-{day}). "
            f"How to ship it: [docs/RELEASING.md](https://github.com/{repo}/blob/main/docs/RELEASING.md)."
        )
        issue = create_issue(f"{feature['id']} {feature['title']}", body, ["feature"], feature["release"],
                             feature.get("issue"))
        feature["issue"] = issue["number"]

    for idea in plan["later"]:
        body = f"{idea['why']}\n\nNot scheduled. Moves into a milestone if users ask for it."
        idea["issue"] = create_issue(idea["title"], body, ["later"], number=idea.get("issue"))["number"]

    FEATURES_FILE.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n")
    print("issue numbers written to", FEATURES_FILE)


if __name__ == "__main__":
    main()
