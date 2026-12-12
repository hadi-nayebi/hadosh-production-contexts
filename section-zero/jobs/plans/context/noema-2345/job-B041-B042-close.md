---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 2
duplicates: 0
job: NOEMA-CLOSE-B041-B042
updated: "2026-12-11 23:45 EST"
---
# NOEMA-CLOSE-B041-B042 — 2026-12-11 23:45 EST

Base: stage copies of muse/sz-jobs head bfb40229 (per dispatcher). No GitHub calls. No invented measurements/rulings; each closure uses evidence already in the same beat file. Awaiting Ravi review; never self-reviewed.

## B041 — gaps[4] CLOSED (gaps_open 6→5, updated 2026-12-11 23:45)
- Gap: `gaps[4]: photo thumbnails timing/fade keys` (was src: none).
- Evidence in same file: B041.md:143 c-thumbnails-opaque "stay opaque through 270.16; W-pass fade @271.5 belongs to B042"; B041.md:177 handoff.cards_in "depart fade is keyed to pair start (depart=1-s(t,pair.start-.66,pair.start-.13)), i.e. the fade belongs to the B041→B042 edge, never inside B041".
- Edit: gaps[4] line marked CLOSED with that cite; frontmatter gaps_open 6→5, updated → "2026-12-11 23:45"; appended NOEMA-CLOSE-B041 PASSES/NOEMA line at EOF.

## B042 — OPEN-1 clock anchor CLOSED (gaps_open 5→4, updated 2026-12-11 23:45)
- Gap: `OPEN-1 clock anchor` — CLOCK.md 271.54 vs final_clock 271.833, green ≈272.2–272.25 vs ≈272.48–272.54, "Which anchor is right is a C/CLK measurement".
- Evidence in same file: B042.md:34 "OPEN-1 resolved: the final_clock anchor is right (ChatGPT script t0 271.833, end 274.067)", waveform onset 271.87, CLOCK.md 271.54 is 0.33 s early; B042.md:35 derived green/active cut ≈272.52.
- Edit: OPEN-1 line marked CLOSED with that cite; frontmatter gaps_open 5→4, updated → "2026-12-11 23:45"; appended NOEMA-CLOSE-B042 PASSES/NOEMA line at EOF.
- Not closed (honest): gaps[0]/gaps[1] film_range/film_t0 still null/not live (B042.md:36-37 TEMP shell only); gaps[3]/open_questions[0] C pass 0.1 s explicitly NOT closed; open_questions[2] thumbnails conflict OPEN at B042.md:146.

Counts: gaps_closed 2, duplicates 0, verified 0, plan_ready no.
