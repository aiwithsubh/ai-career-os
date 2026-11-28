# Design notes: layout study of https://fde.academy/curriculum (observed 2026-11-29)

These are observations of **layout and information architecture only**. The new site uses its own name, wording, colours, fonts and no images or logos from that site.

## What I observed
| Aspect | Observation |
|---|---|
| Section order | Top nav bar (logo, phone CTA, menu) → page H1 + one-line summary → **sticky phase tabs** (Phase 1–4) → one large **phase card** per phase → admissions CTA band → minimal footer |
| Hero | Left-aligned H1 (~42px, bold geometric sans) with a short bold subhead below. No hero image. |
| Phase card | White card, ~20px radius, soft large shadow (`0 6px 30px rgba(20,19,18,.07)`), thin coloured accent strip at the top. Two-column grid: a **left rail** with an eyebrow label ("PHASE"), a **huge number** ("01") and a week range; and a **right content column**. |
| Card content order | Phase heading (~25px) → "Goal:" line → outcome line ("By week N you can…") → two meta columns of **pills** (tools, sessions) → a table-like header (Week / track names) → **week rows** |
| Week rows | Left meta (week number "W1" + short focus phrase), then one card per track, each with a coloured left bar and body text. Content is long; rows stack on mobile. |
| Interaction | Tabs jump between phases; one `<details>`-style disclosure. Mostly a long scroll. |
| Typography scale | Body 16px/500 (Inter-like); H1 42px/700; H2 22–25px/700; small uppercase eyebrows/labels. Two families: geometric display + neutral sans. |
| Spacing | Generous section padding; content max-width ~1280px with inner ~768–1024px text measures. |
| Radii | Pills fully rounded; cards 16–20px; small chips 4–8px. |
| Colour approach | Near-white background, near-black text, **one saturated brand accent** for H1 and active tab, green/red for good/bad callouts. |
| Responsiveness | Tabs collapse to a horizontal pill bar; grid becomes one column; the left rail moves above the content. |

## How my site maps that pattern (own content)
| FDE layout element | My site |
|---|---|
| H1 + summary | Hero: "30 days to an AI Solutions / FDE role", with goal, target roles and the honest verdict |
| Sticky phase tabs | Sticky **Week 1–5** tabs |
| Phase card + left rail number | **Week card**: rail shows "WEEK" / "01" / "Days 1–7"; content shows week title, milestone, outcome |
| Pills | Skills practised + tools used that week |
| Week rows with track cards | **Day rows** (expandable `<details>`): day number + goal, then "Learn" (ordered R-numbered resources, open in a new tab) and "Build" (task + deliverable) side by side, plus a time-blocked schedule |
| CTA band | "Proof of work" band: live demo, GitHub, dashboard links |
| Extra sections (required by brief) | Target roles + evidence numbers; core skillset + stack with free-tier notes; projects + market-gap table; progress tracker (localStorage) |

Visual identity (mine): warm off-white paper background, ink text, a **deep green accent** (`#0b6e4f`) with amber highlights, "Sora" for display and "Inter" for body, from Google Fonts. Dark mode included.
