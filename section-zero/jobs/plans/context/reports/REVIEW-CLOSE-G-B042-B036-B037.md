# REVIEW-CLOSE-G-B042-B036-B037 — review batch (row 2073)

Reviewer: REVIEW-CLOSE-G-B042-B036-B037. Start 14:26:25 EST, report written 14:27 EST. HARD 3-MIN CAP.
Reviewed worker reports plans/context/reports/CLOSE-CODE-B042.md, CTX-G-B036-VIS.md, CTX-G-B037-VIS.md. All 5 claims per job re-checked against the beat files and the cited sources (wc -l + grep -n on assets-intake files; EVENTS tables in the beat files). CLAIMS counted in the report files and bullets in the beat files myself — worker new_items lines not trusted (they match here: 12/6/5).

## Verdicts — CLOSE-CODE-B042 (row 2069)
Sourced items counted in B042.md: 12 PICTURE bullets carry `pass: CTX-CODE-B042` (grep 15 occurrences total = 12 bullets + open_questions[0]/[1] + PASSES entry). `## PICTURE (from code)` section present (B042.md L7).
1. OK — 12 PICTURE bullets in B042.md, all with pass tag; section header present.
2. OK — cites verified to exist: pair.py 16 lines (L2 focus/blend L5/L7, rings L8-15, export L16), flower.py 65 lines, scene.py 189 lines (L14-19 camera), vessels.json 92 lines (L72-92 pins).
3. OK — open_questions[1] closed (tip rings exist per code, 4–11 px, staggered), open_questions[0] narrowed, gaps[3] stays open.
4. OK — row 2069 done 14:19, row 2017 done; STATS row for CTX-CODE-B042 already exists from REVIEW-CODE-B041-B042.
5. OK — no STATS row added by the closer; none owed by it.
EFFECTIVE=yes (sourced 12>=3, gaps_closed 1>=1, wrong 0, json_writes 0, authority_read=y — flower/ authority package opened and cited).

## Verdicts — CTX-G-B036-VIS (row 2070)
Sourced items counted in B036.md: 6 bullets carry `pass: CTX-G-B036-VIS` (grep 6, all under ## VISUAL, none repeating the 2 S bullets).
1. OK — map fade-out cut 238.1→239.1; live prim27 251.033–252.783, +1.05 late; EVENTS map row present (10 prim65/prim27 hits in B036.md).
2. OK — grid + axes appear cut 239.1; live prims28–48 full +2.05; History/Size labels missing live — matches EVENTS grid/axes/label rows.
3. OK — boats appear cut 239.1; live prims63/64 250.933–251.233, delta ~0; tags + origin arrows missing live.
4. OK — chip [6,2] 239.6, [6,2,…] 240.1–240.6, [6,2,0] 244.1; live early −0.6/−0.5/−0.3 — matches EVENTS chip rows.
5. OK — fade=ease(t,.4,2.1) at glaze/scene/scene.py:115 (verified in file); lines (38,95,82) L139-141, axes (37,87,69) L144-147 (verified); file 188 lines.
6. OK — window blurs cut 241.1, fills top 242.1; live not rendered — open gap, matches EVENTS window row.
EFFECTIVE=yes (sourced 6>=3, gaps_closed 1>=1, wrong 0, json_writes 0, authority_read=y — B036.md EVENTS + glaze package cited).

## Verdicts — CTX-G-B037-VIS (row 2071)
Sourced items counted in B037.md: 5 bullets carry `pass: CTX-G-B037-VIS` (grep 5, all under ## VISUAL after the 1 S summary bullet).
1. OK — camera fixed whole beat, cut 244.04–249.82, live fixed; scene.py:81 is the camera line (verified in file).
2. OK — grid lift + light wave 245.04–246.04, live missing; scene.py:113,119-138 verified in file (188 lines); EVENTS rows 245.04–246.04 present (15 hits for 245.04/248.04 in B037.md).
3. OK — Speed axis + label, live in parity (prim 61 +0.13, prim 62 −0.23); scene.py:148-153 verified; plaque-vs-handwritten conflict correctly left open.
4. OK — brown arrow + chip 0→2→3 + speedboat rise 245.04–248.04, live missing; scene.py:154-162 verified.
5. OK — teal arrow + houseboat drop 248.04–249.54, live missing; spatial.py:16,20-21 verified (26-line file; alpha fades out as lift grows — contradiction correctly left OPEN).
EFFECTIVE=yes (sourced 5>=3, gaps_closed 1>=1, wrong 0, json_writes 0, authority_read=y — B037.md EVENTS + glaze package cited).

## STATS rows appended (quoted CSV, reviewer REVIEW-CLOSE-G-B042-B036-B037)
- CLOSE-CODE-B042,B042,REVIEW,14:18:00,14:19:00,1.0,12,12,5,0,0,0,yes,REVIEW-CLOSE-G-B042-B036-B037,0,0,1,no,y
- CTX-G-B036-VIS,B036,G,14:19:04,14:20:00,0.9,6,6,5,0,0,0,yes,REVIEW-CLOSE-G-B042-B036-B037,0,0,1,no,y
- CTX-G-B037-VIS,B037,G,14:19:04,14:20:27,1.4,5,5,5,0,0,0,yes,REVIEW-CLOSE-G-B042-B036-B037,0,0,1,no,y

## CLAIMS
1. CLOSE-CODE-B042 effective yes — 12/12 PICTURE bullets in B042.md, all cites exist — src: B042.md ## PICTURE (from code) — pass: REVIEW-CLOSE-G-B042-B036-B037 — maturity: checked
2. CTX-G-B036-VIS effective yes — 6/6 VISUAL bullets in B036.md, scene.py cites verified — src: B036.md ## VISUAL — pass: REVIEW-CLOSE-G-B042-B036-B037 — maturity: checked
3. CTX-G-B037-VIS effective yes — 5/5 VISUAL bullets in B037.md, scene.py/spatial.py cites verified — src: B037.md ## VISUAL — pass: REVIEW-CLOSE-G-B042-B036-B037 — maturity: checked
4. Row 2073 flipped done 14:27 REVIEW-CLOSE-G-B042-B036-B037 — src: plans/CTX_JOBLIST.md row 2073 — pass: REVIEW-CLOSE-G-B042-B036-B037 — maturity: checked
5. No duplicate STATS rows — each of the 3 jobs had no prior STATS row; exactly 3 rows appended — src: plans/context/STATS.csv — pass: REVIEW-CLOSE-G-B042-B036-B037 — maturity: checked
