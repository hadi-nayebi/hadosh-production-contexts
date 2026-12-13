# Unit 10 desc check — UPDF-CTX-U10-0343 (row 11461, 2026-12-13 03:46 EST)

Measured version: TRANSCRIPT_v6.md (candidate, NOT locked; re-checked at finish 03:47 EST — v6 still newest, no TRANSCRIPT_v7, no TRANSCRIPT_LOCKED.md). Read line by line: src: units/unit-10/TRANSCRIPT_v6.md:9 (table lines 9-28, 20 beats B087..B094.1, beat id confirmed in each cited line, L-449). Sentence count = terminal . sentences in the v6 narration cell; B087 is silent = 0. Total v6 sentences: 27 across 20 beats (19 spoken + 1 silent).
Anchoring done by this row: ## UNIT (anchor) added to all 20 beat files with verbatim v6 narration + visual and exact-line cite (verified programmatically 20/20 verbatim + cite). 15 beat files created minimal (plan_ready: no, gaps_open: 3 OPEN NEEDS-SOURCE gaps: voice take / staging window / picture); 5 existing beat files edited (anchor inserted, older contradictory narration marked superseded/history in the anchor section only, history kept).

| beat | v6 sentences | beat file anchored? | defects |
|---|---|---|---|
| B087 | 0 (silent ~5 s) | yes — edited, cite line 9 | older narration ("The word boat points us toward boatness…") superseded/history; front matter plan_ready: yes / gaps_open: 0 refers to the pre-v6 beat meaning, stale under v6 |
| B087.1 | 1 | yes — created, cite line 10 | none |
| B087.2 | 2 | yes — created, cite line 11 | none |
| B087.3 | 2 | yes — created, cite line 12 | none |
| B087.4 | 1 | yes — created, cite line 13 | none |
| B087.5 | 1 | yes — created, cite line 14 | v6 visual cell EMPTY — picture undecided in v6 |
| B088 | 2 | yes — edited, cite line 15 | older narration ("A vessel made to travel on water…") superseded/history (that sentence moves to Unit 11); front matter plan_ready: yes stale under v6 |
| B088.1 | 2 | yes — created, cite line 16 | none |
| B088.2 | 2 | yes — created, cite line 17 | none |
| B089 | 1 | yes — edited, cite line 18 | older narration ("Together, they point back toward the same idea.") superseded/history; front matter plan_ready: yes stale under v6 |
| B090 | 2 | yes — created, cite line 19 | none |
| B090.1 | 1 | yes — created, cite line 20 | none |
| B091 | 1 | yes — created, cite line 21 | none |
| B091.1 | 1 | yes — created, cite line 22 | none |
| B091.2 | 1 | yes — created, cite line 23 | none |
| B091.3 | 1 | yes — created, cite line 24 | family "ideas" is a Ravi pick (v6 line 5), not yet Hadi-confirmed |
| B091.4 | 2 | yes — created, cite line 25 | words new/useful/clever are a Ravi pick (v6 line 5), not yet Hadi-confirmed |
| B091.5 | 1 | yes — created, cite line 26 | none |
| B094 | 1 | yes — edited, cite line 27 | older narration ("That's the calculator again…") superseded/history; front matter plan_ready: yes stale under v6 |
| B094.1 | 2 | yes — edited, cite line 28 | older narration ("Back to our ball… give every arrow its length back, and it bursts open.") superseded/history — burst now at B088.1; front matter plan_ready: yes stale under v6 |

Result: 20/20 beats anchored verbatim to v6, 20/20 cites point at the correct v6 line. Defects: (1) retired-container defect below; (2) B087.5 empty visual cell; (3) 5 edited files carry plan_ready: yes / gaps_open: 0 earned under pre-v6 beat meanings — completeness will overcount these until re-measured under v6 (not flipped here; parent/main chat to re-score); (4) "ideas" family + new/useful/clever are Ravi picks awaiting Hadi (v6 line 5).

## Retired-container defect (recorded, not rewritten — parent/main chat owns the container)
units/unit-10/unit-10.json is a RETIRED tombstone (retired: true, beats: [], beat_count: 0, boundary B079a–B082c, title "The ball: every concept, islands and shared steps", maturity: absorbed into unit-08/unit-07) sitting beside the live v6 transcript (B087–B094.1). The container does not describe the current Unit 10 at all; it must be re-anchored before any desc/PDF work. This row did not rewrite it.

## Checker runs (unit-10 dir, 2026-12-13 03:47 EST)
- `python3 context/consolidation_check.py context/units/unit-10` exit 1: `STALE: unit-10: unit-10.json is retired (beats=[]) beside live TRANSCRIPT_v6.md rows ['B087', …, 'B094.1'] (re-anchor container before desc/PDF)` + `consolidation_check: 2 defect(s), no consolidation*.json in context/units/unit-10 (no score to quote)` — expected refusals: retired container + no consolidation/PDF yet; no score quoted.
- `python3 context/transcript_check.py context/units/unit-10` exit 1: `transcript_check: missing desc in context/units/unit-10` — expected refusal: no desc yet; not forced.

## Curiosity (PROPOSED, not a gap)
Weakest landing: B091.4 — three word lines + three ness forms in one breath. PROPOSED row appended to context/B091.4.md: stagger each line joining on its spoken word, ness arrow growing only on its spoken -ness word — src: units/unit-10/TRANSCRIPT_v6.md:25; src: HADI_ARC_20261211-1635.md:37 (ARC-14).
