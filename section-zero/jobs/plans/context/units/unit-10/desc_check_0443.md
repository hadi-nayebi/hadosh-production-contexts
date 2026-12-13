# Unit 10 desc check — UPDF-CTX-U10U11-0443 (row 11889, 2026-12-13 04:49 EST)

Measured: desc_v1.json (landed 04:40 EST, 25 panels, total_est_s 103.3) vs TRANSCRIPT_LOCKED.md v12 locked 04:25 EST (25 beats, lines 9-33) — src: units/unit-10/TRANSCRIPT_LOCKED.md:9
Supersedes desc_check_0413.md (measured TRANSCRIPT_v9, now stale).

| panel | beat | t0-t1 | balloons | words | moves | keepout | src line ok | defects |
|---|---|---|---|---|---|---|---|---|
| 1 | B087 | 0.0-4.0 | 0 | 0 | yes | NO | yes (9) | no keepout field |
| 2 | B087.1 | 4.3-7.8 | 1 | 14 | yes | NO | yes (10) | no keepout field |
| 3 | B087.2 | 8.4-11.8 | 1 | 16 | yes | NO | yes (11) | no keepout field |
| 4 | B087.3 | 12.4-15.5 | 1 | 12 | yes | NO | yes (12) | no keepout field |
| 5 | B087.4 | 16.1-20.4 | 1 | 16 | yes | NO | yes (13) | no keepout field |
| 6 | B090 | 21.0-24.2 | 1 | 15 | yes | NO | yes (14) | no keepout field |
| 7 | B090.1 | 24.8-29.3 | 1 | 15 | yes | NO | yes (15) | no keepout field |
| 8 | B091 | 29.9-31.2 | 1 | 5 | yes | NO | yes (16) | no keepout field |
| 9 | B091.1 | 31.8-35.8 | 1 | 17 | yes | NO | yes (17) | no keepout field |
| 10 | B091.2 | 36.4-39.3 | 1 | 9 | yes | NO | yes (18) | no keepout field |
| 11 | B091.3 | 39.9-42.2 | 1 | 7 | yes | NO | yes (19) | no keepout field |
| 12 | B091.4 | 42.8-46.6 | 1 | 9 | yes | NO | yes (20) | no keepout field |
| 13 | B091.5 | 47.2-49.2 | 0 | 0 | yes | NO | yes (21) | no keepout field |
| 14 | B094 | 49.5-53.0 | 1 | 14 | yes | NO | yes (22) | no keepout field |
| 15 | B094.3 | 53.6-57.7 | 1 | 17 | yes | NO | yes (23) | no keepout field |
| 16 | B094.2 | 58.3-60.3 | 0 | 0 | yes | NO | yes (24) | no keepout field |
| 17 | B088 | 60.6-64.2 | 1 | 15 | yes | NO | yes (25) | no keepout field |
| 18 | B088.1 | 64.8-67.1 | 1 | 8 | yes | NO | yes (26) | no keepout field |
| 19 | B088.2 | 67.7-72.0 | 1 | 16 | yes | NO | yes (27) | no keepout field |
| 20 | B088.3 | 72.6-79.5 | 1 | 23 | yes | NO | yes (28) | no keepout field; 23 words in one balloon (>20/balloon, UNIT.md PANEL_SPEC) |
| 21 | B088.4 | 80.1-84.8 | 1 | 16 | yes | NO | yes (29) | no keepout field |
| 22 | B088.5 | 85.4-89.5 | 1 | 13 | yes | NO | yes (30) | no keepout field |
| 23 | B088.6 | 90.1-95.6 | 1 | 17 | yes | NO | yes (31) | no keepout field |
| 24 | B088.7 | 96.2-99.5 | 1 | 12 | yes | NO | yes (32) | no keepout field |
| 25 | B094.1 | 100.1-102.7 | 1 | 13 | yes | NO | yes (33) | no keepout field |

## Measured results
- Sentence coverage: transcript_check exit 0 — 31 sentences, 25 panels, 0 defects. Panel beats = locked beats in locked order (25/25, incl. B094.3 before B094.2 as locked); every balloon verbatim; 3 silent panels (P1 B087, P13 B091.5, P16 B094.2) carry 0 balloons; 22 spoken panels carry exactly 1 balloon each (≤2 rule met); max 23 words/panel (≤30 met).
- moves: present and non-empty 25/25, every one prefixed NEW VISUAL (not yet in film) — correct, nothing in Unit 10 is built.
- Pace implied by desc clock: 5.00-5.38 syllables/s per spoken panel (syl in desc beats field / t1-t0), inside the 4.8-5.4 band — estimate only, no audio yet.
- Timing monotonic, no overlaps; last panel ends 102.7 s vs total_est_s 103.3 (0.6 s trailing hold, unnamed in desc).
- Empty visual cells in locked transcript B087.2 (line 11) and B087.4 (line 13) are filled by desc moves P3/P5 — builder decisions, not transcript text; flagged here so they are not read as locked picture.

## Defects (named, builder owns desc)
1. **keepout missing 25/25 panels**: desc_v1 panel keys are panel/beat/balloons/balloon_text/t0/t1/frame_t/img/visual/moves/src/note — no keepout on any panel, where every earlier unit desc (unit-01..unit-07) carries keepout boxes so balloons never cover the picture. Balloon placement for v1 PDF has no measured keepout to place against.
2. **P20 B088.3 balloon 23 words** in a single balloon ("Besides the one origin every direction shares, we place phantom origins along the way, like the ones we used for boats and houses.") — over the ≤20 words/balloon PANEL_SPEC; split into 2 linked balloons at "along the way,". Only panel over the limit; next longest is 17 words (P9/P15/P23).
3. **No consolidation*.json** in unit-10 (consolidation_check exit 1, 1 defect: no score to quote) — v1 PDF score cannot be quoted until builder lands it.
4. total_est_s 103.3 vs last t1 102.7: 0.6 s unnamed trailing time.

## Checker runs (2026-12-13 ~04:46 EST)
- `python3 context/transcript_check.py context/units/unit-10` exit 0: `transcript_check unit-10: 31 sentences, 25 panels desc_v1.json, 0 defects (TRANSCRIPT_LOCKED.md)`
- `python3 context/consolidation_check.py context/units/unit-10` exit 1: `consolidation_check: 1 defect(s), no consolidation*.json in .../units/unit-10 (no score to quote)`

