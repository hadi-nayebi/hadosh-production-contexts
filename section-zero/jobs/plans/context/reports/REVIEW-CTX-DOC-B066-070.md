# REVIEW-CTX-DOC-B066-070 (REVIEW-0745, row 2052)
1. WRONG cite B066 no-further src B066.md:70 (arc line); search row is B066.md:72, doc_comments.json=33 comments — fixed cite.
2. WRONG cites existing quotes B066.md:67/68; actual B066.md:69/70 — fixed.
3. WRONG invented src/ prefix (src/B066.md, src/B068.md:98-99); quote at context/B068.md:99 — fixed to context/ paths (L-199 class; context/*.style.md src: src/ count = 0).
4. WRONG cite B067 no-further B067.md:109 (header); actual B067.md:110 — fixed. B067 hadi cites :75/:76 OK.
5. OK B068 Doc quote 2026-12-07 05:14 at B068.md:99 verbatim.
6. WRONG B069/B070 '0-byte files src/' — absent on disk, not 0-byte — fixed wording/cite B068.md:119. All 8 rows sit in B066.md only; B067/B068 got 0 rows, no new dated quote, so per-file done condition unmet.
playbook fix: worker report context/reports/CTX-DOC-B066-070.md missing (all 5 this batch) — reviewed from beat-file pass lines/diff per brief; producer must write report + STATS/CLAIMS or row stays defect-counted.
STATS new_items=8 sourced_items=7 verified_ok=1 verified_wrong=5 duplicates=0 playbook_defects=1 effective=no events_added=0 gaps_closed=0 plan_ready=no json_writes=0
