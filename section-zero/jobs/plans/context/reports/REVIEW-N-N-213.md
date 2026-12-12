# REVIEW-N-N-213 — review of Noema row N-213 (DOC, ALL)

Reviewer REVIEW-N-N-213, 2026-12-11 19:56 EST. Noema's job doc for N-213 is not on
muse/sz-jobs and no beat file carries bullets citing N-213, so there are no claims
to check against a primary source. Nothing was invented.

## What was checked

1. Beat files B066.md, B067.md, B068.md `## NOEMA` sections (full read): the only
   N-213 mention is the shared n-048 line — "Missing N-209..N-215 below exact from
   job docs (clone sz-jobs, W B066-B068 primary computer/, story-map ARC
   N-213/214/215), json_writes=0, plan_ready=no all, pending-review reviewer=ravi
   never self-review." No per-claim N-213 bullets exist in any of the three files.
   The three files' "Jobs she reported" lists contain N-210/N-211/N-212 (same
   n-048 batch) but not N-213 — the "missing" part of the n-048 line is confirmed.
2. Full `grep -rn "N-213"` across plans/ (job files, reports, context, HQ): only
   hits are this review job (2483.md) and CTX_JOBLIST.md's row for it. No N-213
   report file, no job doc, no story-map file.
3. `HQ-noema.json`: zero hits for "N-213" and zero for "n-048" — Noema's HQ
   messages do not carry the claim detail either.
4. STATS-NOEMA.csv row 85 (as filed): `N-213,ALL,DOC,16:55,16:56,1,3,3,0,0,0,1,
   pending-review,ravi,0,0,0,no,y` — 3 new / 3 sourced items claimed, 1 playbook
   defect, authority_read=y, gaps_closed=0.
5. DOC primary source (`context/doc_comments.py` + body) exists, but with no claim
   text from N-213 there is nothing to check against it — so no DOC quote of
   N-213's exists in any beat file.

## Verdicts

- Claim 1–3 (the 3 claimed new/sourced items): UNVERIFIABLE — no claim text in any
  beat file and no job doc on sz-jobs. Counted as neither ok nor wrong.
- The n-048 line's "Missing N-209..N-215" statement: CONFIRMED as a description of
  the beat files (N-213 has no entry), but it is Noema's own meta-note (src n-048),
  not an N-213 claim, so it is not counted in verified_ok.
- verified_ok: 0, verified_wrong: 0, effective: no (DOC rule: no quotes/rows from
  N-213 in any beat file, so nothing landed; gaps_closed 0).
- playbook_defects: 1 kept as filed — unverifiable without the job doc; the defect
  itself is not described anywhere local.
- STATS-NOEMA.csv row N-213 updated: verified_ok 0, verified_wrong 0,
  effective pending-review → no, reviewer ravi → REVIEW-N-N-213. All other
  fields kept as filed.

## Follow-up (for HQ, not this job)

- N-213/N-214/N-215 are "story-map ARC" DOC jobs whose content lives only in
  Noema's job docs (740 files on muse/sz-noema-ctx, unintegrated). Until those
  docs land on sz-jobs, sampled reviews of these rows can only return 0/0.
- Sibling rows N-209..N-215 share the same shape; N-215 claims 17 new items with
  the same zero beat-file presence — same treatment applies if sampled.

STATS new_items=3 sourced_items=3 verified_ok=0 verified_wrong=0 duplicates=0
playbook_defects=1 effective=no json_writes=0 events_added=0 gaps_closed=0
plan_ready=no authority_read=y
