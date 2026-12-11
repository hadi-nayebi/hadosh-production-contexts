# REVIEW-CODE-B047-RW — review of CTX-CODE-B047-R + CTX-CODE-B047-W (row 2094)

job: REVIEW-CODE-B047-RW · row 2094 · start 14:47 EST · end 14:50 EST · cap 3 min
Reviewed: context/reports/CTX-CODE-B047-R.md (READ half, row 2088) and context/reports/CTX-CODE-B047-W.md (WRITE half, row 2089). Every file:line cite re-verified with wc -l + sed -n before verdict.

## R job (CTX-CODE-B047-R) — 10/10 claims OK, wrong 0
Verified against assets-intake (ending.py 145 lines, beat_notes.py 59, entry.py 134, ending-cues.json 606):
1. OK — flower(1068) selected L10-11; endframe() L114-135 returns selected still + corner() until entry_start.
2. OK — corner start word('perpendicular')-.16, end entry_start-.15 (L96-97); take origin 31.0 + word start 3.54 = scene t 34.54; cut 298.58-300.88, 2.30 s.
3. OK — lengths .63/.76/.50, stagger .15, draw .45, a[2]=2.20977 (L100-107).
4. OK — BGR (112,120,78) w3 = RGB (78,120,112) (L106).
5. OK — right-angle marks axes 0,1 only, size .16, start+.40->+.92, BGR (135,141,94) w2 (L108-112); scene t 34.78-35.30 = cut 298.98-299.50.
6. OK — fade s(t,start,start+.25) x (1-s(t,end-.65,end)) (L113).
7. OK — bracket at (132,562), 49 px, NotoSans 30 (L34), '?' colour (147,67,30) (L40); slot opens at word('fourth','fourth') (L50).
8. OK — entry.py frame() L85; entry_start 36.8267 = cut 301.03, after B047 ends.
9. OK — beat_notes.py L23 Beat '43' "Reach the limit of the room", [31.98, 35.7], quote verbatim.
10. OK — walkthrough step 6 quote verbatim (HADI_WALKTHROUGH_20261211-1352.md L14).
R sourced (reviewer-counted from its CLAIMS list): 10. Events 0, gaps closed 1 (CODE picture now exists). Authority_read y. json_writes 0. EFFECTIVE yes (CODE rule: 0 wrong + PICTURE rows in beat file + cites exist).

## W job (CTX-CODE-B047-W) — 5/5 claims OK, wrong 0
1. OK — ## PICTURE (from code) x10 present in B047.md, all with src file:line.
2. OK — stroke colour bullet present, RGB (78,120,112), src ending.py:106.
3. OK — corner window cut 298.58-300.88, 2.30 s present, src ending.py:94-99.
4. OK — OPEN-1 + OPEN-2 present in B047.md GAPS, unresolved.
5. OK — rows 2023 + 2089 flipped `done 14:41` (grep-verified).
W sourced (reviewer-counted bullets added to B047.md): 12 (10 PICTURE + 2 GAPS). Events 0, gaps 0. Authority_read y (cites re-verified against files). json_writes 0. EFFECTIVE yes (CODE rule; note: generic brief rule would also want events>=1 or gaps>=1 — W is a paste job, the PICTURE rows themselves are its effect).

## Notes / playbook defects
- Pass-tag drift (minor, not wrong): R report CLAIMS say `pass: CTX-CODE-B047-R`; B047.md bullets carry `pass: CTX-CODE-B047` (parent id). W report says "verbatim" but normalised the tag. Reviewer counted the 12 file bullets, not the tag.
- Parent row 2023 was flipped plain `done` by the W worker before this review wrote STATS rows; per playbook a worker row is done-partial until its reviewer writes the STATS row. No STATS row exists yet for the parent job id CTX-CODE-B047 itself — the two half-rows below cover R and W; HQ/dispatcher to decide whether the parent also needs one.
- No playbook fix needed; no duplicates.

## STATS rows appended
- CTX-CODE-B047-R: effective yes, sourced 10, wrong 0, minutes 1.6, authority_read y, events 0, gaps 1
- CTX-CODE-B047-W: effective yes, sourced 12, wrong 0, minutes 0.6, authority_read y, events 0, gaps 0

## Maturity edits
- B047.md: 12 bullets `pass: CTX-CODE-B047 — maturity: raw` -> `maturity: checked` (10 PICTURE + OPEN-1/OPEN-2).

## Files
- plans/context/reports/REVIEW-CODE-B047-RW.md (this report)
- plans/context/STATS.csv (+2 rows)
- plans/context/B047.md (12 maturity flips)
- plans/CTX_JOBLIST.md (row 2094 -> done)
- TIMINGS.md + tldr/AGENT_LOG.md
