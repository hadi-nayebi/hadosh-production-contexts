# CONTEXT SPACE — what we know, what we know we lack, what we may not see yet

Generated 2026-12-11 16:14 EST from `context/ctxgraph.py` (graph) + `context/completeness.py` (11 rows). Numbers: `context/CTXGRAPH.json`, `context/COMPLETENESS.json`. Re-run the scripts. Don't hand-edit numbers.
Pictures: `your_files/section-zero/context-network-1610.png`, `context-importance-1610.png`.

## Graph in one breath
205 nodes (124 beats, 43 concepts, 21 source kinds, 6 groups, 11 requirement rows) · 1,689 edges · one connected component.
- **The B051–B109 half is held together by one weak link.** 74 beats cite nothing but memory notes. In the graph, that memory-pointer node is a *bridge*: take it away and those beats float free.
- **Concepts live only in B001–B039.** 84 beats have no concept ID.
- **B036–B038 and B044 are the hubs** (highest betweenness). They are also the most complete beats, 8 of them at ≥50%.

## KNOWN (dense, evidence-backed)
- B036–B048: cut events, ChatGPT code (glaze/flower/workshop), Hadi walkthrough + Doc, style sheets b036-040/b041-045/b046-050, live sync B036–B039.
- B001–B035: concept IDs + TEACHES/RELIES ON/SETS UP for every beat; ChatGPT code partly.
- Clock: measured voice times for B036–B051 (CLOCK.md).

## KNOWN UNKNOWNS (nodes exist, evidence missing)
- **1,062 missing row-pieces** across 124 beats, plus 230 open GAPS lines.
- By row (beats missing it): audio 124 · assets 122 · hand-offs 122 · clock 115 · cut 110 · style 110 · ChatGPT 102 · Hadi 98 · concepts 84 · our frames 40 (of 40 built) · live 35 (of 39 live).
- Open conflicts kept open: galleon (8, −5) sign vs "above = old" (C021-025-3); "13 new arrows" vs code 11+2 (B039); B040/B048 flash anchor vs CLOCK.md (~0.4 s); teal alpha code vs cut (B037).
- Six reviewed reports were never pasted into their beat files: CTX-AUD-B036-ONS, CTX-AUD-B037, CTX-C-B039, CTX-CODE-B049-R, CTX-P-B036-R3, plus the B048 cite fix (done in place).

## UNKNOWN-UNKNOWN CANDIDATES (where the graph is empty or broken)
- **Authority packages with 0 cites:** twodrev (authority for B021–B029!), grounded (B064–B082), overlay (text calculator B083–B091), continuity + five (ending B092–B107), entry + voidblend (CRT entry), comment, house_copy, approved_workshop, atlas_visual_reference, master, mix, selected_dry_079, five_revisions. Whatever ChatGPT decided there, we haven't seen yet.
- **11 concepts taught but never relied on later** (setups with no payoff on record): C001-005-1/-4/-6, C006-010-1/-7, C016-020-4, C021-025-5, C026-031-5/-6, C032-035-2/-4.
- **B108–B109 have no source package at all.**
- **Categories nobody collects yet** (see below). A plan will need them, and no row asks for them.

## TOP 10 LEVERAGE POINTS (one job type → most beats unlocked)
Weight = beats missing it × how much a plan leans on it × closeness to the build front.
1. **Clock** (510): one batch whisper pass per 15 beats beats 115 single-beat CLK rows. Every timed row hangs on it.
2. **Cut events, code-guided** (465): code says what and when, the cut frame confirms it. That is half the cost of blind frame reading.
3. **Hand-offs** (378): cheap once C exists on both sides. Runs in pairs across the build front first.
4. **Audio** (195): AUD reports exist, but tables were never pasted. Paste-only first, then new AUD.
5. **Assets** (189): inventory per collection, not per beat (same props repeat).
6. **Style** (155): one sheet per collection unlocks 5 beats at once. Only 3 of 24 exist.
7. **ChatGPT code / authority sources** (141): read the 0-cite packages above (twodrev, grounded, overlay, continuity).
8. **Our frames** (134): P sheets for B021–B040 (built beats only).
9. **Hadi's words** (130): DOC + chat quotes per collection; the walkthrough already covers B036–B070.
10. **Concepts** (128): CPT parts for B040+ (none exist yet) + PAYOFFS check.

## HOW TO DEFINE JOBS BETTER (concrete)
1. **Paste-only jobs** whenever a reviewed report exists but its pass id is missing from the beat file. That is fastest growth, with no new reading.
2. **Batch by collection, not by beat**, for clock, style, assets and audio (same source, same props). This cuts job count about 5× for the same coverage.
3. **Source-specific W jobs** named after the 0-cite package (W-TWODREV, W-GROUNDED…), so the graph bridge gets replaced with real cites.
4. **Code-guided C**: CODE first writes PICTURE (predicted events with times), then C checks exactly those cut frames ±0.1 s.
5. **Graph-gap jobs from ctxgraph.py every hour**: each orphan, 0-cite source or unpaid concept becomes one job file. The completeness and network PNGs show whether the graph fills.

## NEW CATEGORIES (not collected yet) — piloted on B036–B040
- **TEXT** (on-screen text inventory): JSON text layers + legibility rules need every word/number on screen with in/out times.
- **CAMERA** (pose keys per beat): the cut is the floor for camera, and no row records the pose path.
- **MATERIAL** (material stage + colour per object): asset creation needs it, and the material progression must be visible per beat.
- **TRANSITION** (what carries across an edge, type of transition): HAND covers props only, not picture or sound continuity.
- **AUDIENCE** (the question the viewer holds, the feeling): pacing and pauses depend on it, and the concept graph shows setups without payoffs.

## FORKS (alternate beats, newer parts)
- **FORK-1 B060 "choose a different view":** a = purpose view (script → house), b = motion view (sail/oar/motor · size · era), a road that doesn't separate home from patrol, then the reels spin on to purpose. Files: B060-ALT-a.md / -b.md.
- **FORK-2 B087 "Can a phrase take us there too?":** a = phrase walk ("a vessel made to travel on water"), b = ness highway ride (boat + ness, wagon on the road). Both reach boatness; the video jumps back to the question and rides the other. Files: B087-ALT-a/-b.
- **FORK-3 B107 "Meet me at the bank… by the river":** a = river bank (context wins → attention), b = money bank (no context), then jump back to the river. Files: B107-ALT-a/-b.
- Alternates are scored separately. completeness.py and beat_fm.py skip `-ALT-` files.
