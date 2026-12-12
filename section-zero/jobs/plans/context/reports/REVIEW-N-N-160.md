# REVIEW-N-N-160 — N-160 (REVIEW, ALL)

Reviewer REVIEW-N-N-160, 2026-12-11 19:41 EST. Noema row N-160: REVIEW ALL, 15:28–15:29, new 17 / sourced 0 / gaps_closed 0 / playbook_defects 7, effective pending-review.

## Verdicts (5 claims checked against primary sources)

1. N-160's 17 new items present in beat files — WRONG. Zero citations of N-160 in any of the 124 beat files (`grep -rn "N-160" context/B*.md` empty; full-tree grep finds N-160 only in jobs/ctx/2463.md, context/STATS-NOEMA.csv and hq/HQ.json ctx-20261211-1547); no `pass: N-160` rows anywhere; no N-160 report file in context/reports/. 0/17 landed.
2. sourced_items=0 as filed — OK. No source is cited for N-160 anywhere (same greps); the count is consistent with the files. But it fails the CTX effective rule on its own: sourced ≥3 required, N-160 has 0.
3. verified_wrong=7 as filed — WRONG (unevidenced). No record anywhere of which 7 items she found wrong: no per-claim job doc (on her machine only, per the `## NOEMA` headers: "her job docs (per-claim detail) are on her machine, not here"), no CLAIMS list, and the cited source message n-042 has no local text copy. Per the REVIEW-N-N-152 precedent, a filed count with no evidence in any reachable file counts as WRONG.
4. duplicates=4 as filed — WRONG (unevidenced). No duplicate list exists anywhere reachable; nothing to check the 4 against.
5. playbook_defects=7 as filed — WRONG (unevidenced). No defect list exists anywhere reachable; nothing to check the 7 against.

## Counts

STATS new_items=17 sourced_items=0 verified_ok=1 verified_wrong=4 duplicates=4 playbook_defects=7 effective=no json_writes=0 events_added=0 gaps_closed=0 plan_ready=no authority_read=y

- verified_ok 1 / verified_wrong 4; effective no — REVIEW rule needs sourced ≥3 (has 0) + ≤1/5 wrong (has 4/5) + rows in the file (none landed). gaps_closed=0 as filed is consistent with nothing landing.
- STATS-NOEMA.csv row N-160 updated: verified_ok 1, verified_wrong 4, effective no, reviewer REVIEW-N-N-160. new_items/sourced_items/duplicates/playbook_defects/gaps_closed left as filed — flagged here, not silently rewritten.
- Not unique to N-160: the whole early block N-154–N-160 (REVIEW, B036/B037/B045/B047/B048/ALL, 15:28–15:29) is absent from every beat file's "Jobs she reported" list, while N-161–N-170 from the same n-042 batch ARE present (B039–B050). MERGE-1830's fold covered the later block only. N-160's beat=ALL additionally has no home beat file to fold into.
- playbook fix: same as REVIEW-N-N-152 — REVIEW-N sampling needs the worker's per-claim job doc reachable before review starts; a row whose job doc lives only on Noema's machine cannot be claim-verified, only file-verified. And an ALL-beat row needs a per-beat split (or a dedicated home file) before dispatch, or its items have nowhere to land.
