# FIX-COMPLETENESS-CLOSED-WORD-R2 row 6207 — every gap line that flips vs the 6201 version

Measured 2026-12-12 06:12 EST, all versions imported as modules over the same tree (125 beats; harness work/6207/measure.py):
pre-6184 451/41 · 6184 601/21 · 6201 594/22 · **new 588/22** (gaps_open/plan_ready)

## Closed by 6207 (open in 6201 → closed now): 6
- B037:259 — rule d: main-chat/runtime.messages + message times to the second (10:14:37 …) — quotes with msg ids at B037.md:164-167 — `- ✅ CLOSED by CTX-H-B037-R-R: H2 main-chat re-read 10:14–10:21 / 11:04 — 4 verbatim B037-read quotes in ## HADI (10:14:37, 10:15:44, 10:21:02, 11:04:4`
- B082a:127 — rule e: 'Hadi 16:47' matches the dated Hadi message '2026-12-11 16:47 Hadi' in the same file (B082a.md:120; HADI_ARC_20261211-1635.md:47) — `- CLOSED 13-arrow half of style gap (13-arrow rule vs one-arrow local maps): decided by Hadi 16:47 — always 13 arrows, 5–8 labels later; beige-vs-void`
- B092a:68 — stamp '**closed**:' + src assets-intake/INTAKE.md:278 (exists, B092 row) — `- **closed**: gaps[0] W pass intake not read — now read: INTAKE has B092/B093 cut rows, no B092a row (new beat) — src: assets-intake/INTAKE.md:278 — p`
- B092b:83 — stamp '**closed**:' + src .sz_jobs_base/jobs/P062-full-video/final_script.json:1006 (exists, id B092b) — `- **closed**: audio-timing half of GAPS (C pass) open line 'No voice take, no live fragment, no synonym panel design yet (new/est)' — timing budget no`
- B094i:100 — stamp 'gaps[1]-CLOSED' + src assets-intake/INTAKE.md:280,281 + final_script.json:1117,1122 (exist) — `- **gaps[1]-CLOSED**: C pass "cut frames not keyed" is closed as N/A — there are no cut frames of B094i to key: the cut's B094 window runs 620.133→627`
- B094i:97 — stamp 'gaps[0]-CLOSED' + src assets-intake/INTAKE.md:280,281,295 + context/SOURCE_MAP.md:26 (exist) — `- **gaps[0]-CLOSED**: W pass ChatGPT intake now read and exhausted for B094i — no intake package, script, or asset for this beat exists: INTAKE.md lis`

## Reopened by 6207: 0
- none. B037:261 (o_06.jpg, 2 copies: jobs/CTX-P-B037/ours and jobs/CTX-P-B039/ours) stays closed only because a copy's path holds B037; the same name on a B041 line would not resolve (checked: _job_image_ok('o_06.jpg','B041') False).

## Beats whose numbers changed
- B082a gaps 9->8 · B092a 4->3 · B092b 11->10 · B094i 10->8 · B037 count unchanged (B037:259 dedupe) · plan_ready unchanged (22)

## Checks
- Negations stay open: 'not **closed**:', 'not-CLOSED', 'half-CLOSED', 'un-CLOSED', 'NEVER-CLOSED', backticked '`gaps[1]-CLOSED`', 'unresolved' → closure_stamp False.
- Bare 'decided by Hadi 16:47' with no dated twin in the file → no source; 'main-chat 10:14' without seconds → no source.
- Sample 12 still-open lines that were closed pre-6184 (seed 6207, pool 138 lines / 59 beats): 0/12 cite a real outside source. B073:145 (src own B073.md:47), B038:171 (own job), B093:28 (own file), B046:118 (Doc quote, no ref), B046:119 (own job stamp + cut times 291.633-295.433 without 'src: cut' — borderline), B038:172 (partial), B053:294 (says nothing closed), B075a:132 (own row 1932 + own file), B092b:181 (gap.open), B036:273 (src: none), B096:31 (own job), B081:76 (OPEN).
- All 6 new closures re-opened by hand: sources exist at the cited lines (INTAKE.md:278/280/281, final_script.json:1006/1117/1122, SOURCE_MAP.md:26, B037.md:164-167 msg ids, B082a.md:120) → 0 false.
