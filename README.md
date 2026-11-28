# AI Career OS

A public, evidence-based plan to go from beginner to **AI Solutions / Forward Deployed Engineer** in 30 days (Dec 1–30, 2026), by building one production-grade open-source project.

- 🌐 **Roadmap site:** https://aiwithsubh.github.io/ai-career-os/
- 🛠️ **Flagship project:** https://github.com/aiwithsubh/shipready

| Folder | What's inside |
|---|---|
| `research/` | 696 analysed job posts (`jds/jds.csv`), skill frequencies, the 70–75% core skillset, early-career programs, enterprise AI market problems, auttomat.ai summary |
| `strategy/` | Verified list of 53 companies with live Bengaluru/India/remote-APAC openings |
| `roadmap-site/` | The 30-day website (static HTML/CSS/JS), plus verified resources in `data/resources.json` |
| `flagship/` | Why ShipReady was chosen; the code lives in its own repo |
| `learning-log/` | One file per day: learned, built, stuck |
| `portfolio/` | Resume bullets, demo script, LinkedIn posts, application tracker |
| `scripts/` | Reproducible research scripts: fetch JDs, analyse skills, verify links |

Everything factual links to a source fetched on 2026-11-28/29. See `VERIFICATION.md`.

## Reproduce the research
```bash
python3 scripts/fetch_jds.py
```

```bash
python3 scripts/analyze_jds.py
```

```bash
python3 scripts/make_skill_tables.py
```

```bash
python3 scripts/verify_resources.py
```
