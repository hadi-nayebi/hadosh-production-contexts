# REVIEW-N-N-152 — N-152 (CODE, B067)

Reviewer REVIEW-N-N-152, 2026-12-11 19:35 EST. Noema row N-152: CODE B067, 15:28–15:29, new 6 / sourced 6 / gaps_closed 2 / playbook_defects 2, effective pending-review.

## Verdicts (5 claims checked against primary sources)

1. B067 narration exact — OK. final_script.json:665: id B067, "Speed helped us tell boats apart. What third property would help us tell homes apart?", start 467.09, dur 6.07.
2. B066 two known properties are floor area + age — OK. final_script.json:655: B066 "At the tip of the house arrow, we have a local map again. We can compare homes by floor area and age."
3. 12 homes in the code — OK. home_space.py:7-12: HOMES = 12 entries (4 wood, 4 brick, 4 stone); comment "Illustrative locations of these twelve particular examples."
4. 14 purpose targets vs 13-arrow rule — OK. purpose_return.py:17 (13 targets) + :22 vstack adds a 14th [143,-129]. The 13-arrow conflict is real and stays OPEN in B067.md GAPS.
5. N-152's 6 new items present as CODE rows in B067.md — WRONG. B067.md has zero CODE-pass rows and no N-152 citation anywhere in the file; the only NOEMA bullets touching B067 are n-049/n-060 (HQ messages, not N-152). Her per-claim job doc is not available locally ("on her machine, not here" per B067.md; N-SHARE branch muse/sz-noema-ctx not checked — no direct GitHub calls in this lane), so her 6 claims could not be individually re-checked; only the beat-file + primary-source claims above were verifiable.

## Counts

STATS new_items=6 sourced_items=6 verified_ok=4 verified_wrong=1 duplicates=0 playbook_defects=2 effective=no json_writes=0 events_added=0 gaps_closed=0 plan_ready=no authority_read=y

- verified_ok 4 / verified_wrong 1; effective no — CODE rule needs PICTURE rows in the file, and none landed; claimed gaps_closed=2 is unevidenced in the file (the 13-arrow gap remains OPEN, credited to CTX-ARC-TAG-1716, not N-152).
- STATS-NOEMA.csv row N-152 updated: verified_ok 4, verified_wrong 1, effective no, reviewer REVIEW-N-N-152. gaps_closed left as filed (2) — flagged here, not silently rewritten.
- playbook fix: REVIEW-N sampling needs the worker's per-claim job doc reachable before review starts — a row whose job doc lives only on Noema's machine cannot be claim-verified, only file-verified; HQ should require the doc on the shared branch (or a pasted CLAIMS list) before a REVIEW-N job is dispatched.
