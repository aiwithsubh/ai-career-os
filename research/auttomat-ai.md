# auttomat.ai: what the site actually says

Source: https://run.auttomatai.com (fetched 2026-11-28, HTTP 200) and https://run.auttomatai.com/sample-brief (fetched 2026-11-28).
Only what the pages state. My comments are in the **Observations** section and marked as such.

## What it is
- Page title: "auttomat | AI employees for recruitment firms".
- Self-description: "an AI-native operations studio that builds AI employees for recruitment and staffing firms."
- First product: **the Pipeline Desk**. It finds companies about to hire, names the decision-maker and drafts the outreach. Recruiters then approve and send it in "about 20 minutes a week".

## Who it serves
- Recruitment and staffing agency owners in the **US and UK** (niches shown: Engineering, Tech, Healthcare, Finance).
- The problem it pitches: business development stops when recruiters are busy filling roles ("feast or famine").

## What it offers: six "AI employees"
1. **Signal Scout**: watches for hiring signals. These are roles open 30+ days or reposted, funding rounds, hiring surges, new offices, new talent/engineering leaders, and past clients hiring again.
2. **Contact Researcher**: finds and verifies the decision-maker.
3. **Outreach Writer**: drafts the first message plus 2 follow-ups. A human approves before anything is sent.
4. **Follow-up Manager**: tracks threads and reminds the recruiter when the next touch is due.
5. **CRM Keeper**: logs signals, contacts and replies into a CRM (HubSpot shown) or a sheet.
6. **Reporting Analyst**: sends a Friday scorecard (signals, sent, replies, meetings).

The six run on documented SOPs that the client keeps. Messages are sent from the recruiter's own inbox, and nothing goes out without human approval.

## Funnel and pricing (as stated)
- A free "Hiring Signals Report": 5 companies hiring in your niche, each with a decision-maker, delivered within 2 working days.
- "Live in 7 days" setup.
- Founding seat: $2,999 per 90 days (£2,300), 2 of 2 open. Early partner: $6,999 per 90 days. Standard: $2,999/month.
- Guarantee: 25 verified signals with decision-makers and drafts in the first 7 days, or the deposit is refunded.
- The FAQ says openly: "You have no case studies". The page states all companies and people in the demos are fictional ("Sample data").
- Market stats on the page cite KPMG/REC, ASA, Firefish, BLS JOLTS, StaffingHub/Avionté and noon.ai.

## Founder section
- "Subhadeep Bhattacharjee, Founder, auttomat · Bengaluru, India. Sold for three employers: Great Learning, Suraasa and FDE Academy."

## Status (from the user, 2026-11-28, not from the site)
- 0 revenue, 0 clients. Built with Claude Code.

## Observations (my analysis, not site claims)
- At heart the product is an **agentic pipeline**: scrape or watch public data, then enrich, then generate with an LLM, then a human approves, then it syncs to the CRM and reports. That is exactly the shape of an FDE/Applied-AI deployment.
- **Risk if it's on your resume as is:** with no customers and all-fictional demo data, an interviewer will treat it as a landing page, not a shipped system. It only becomes a strong signal if you can show working code, real runs (even on public data) and metrics.
- **Combine-or-separate decision:** see `strategy/role-strategy.md` (Phase 2) and the flagship selection (Phase 3). The default rule is to keep them separate.
