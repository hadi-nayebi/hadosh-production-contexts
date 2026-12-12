# REVIEW-N-N-298 — review of Noema row N-298 (W, B101)

Reviewer: REVIEW-N-N-298 · 2026-12-11 20:11–20:15 EST · 4 min · json_writes 0

## Verdict: 0 ok / 0 wrong, effective NO — the beat does not exist

Beat B101 was cut from the arc by Hadi's lock (2026-12-11 00:33: "cut
B100/B101/B103/B104, keep B102" — MEMORY.md#L26; B102.md hadi_direction[0]).
Verified three ways:

- No beat file: `plans/context/B100.md`, `B101.md`, `B103.md`, `B104.md`
  all absent (`ls` — no such file); the context listing jumps B099 → B102 → B105.
- No final_script id: `.sz_jobs_base/jobs/P062-full-video/final_script.json`
  (124 entries) has ids B099, B102, B105… — `B101` (and B100/B103/B104)
  are not in the id list; `final_script.md` has no B101 hit either.
- No filed claims: `grep -rn "N-298" plans/context/*.md` returns nothing —
  no `## NOEMA` bullet anywhere cites N-298, because there is no B101.md
  to hold one. (The STATS-NOEMA row itself is the only N-298 record.)

There is therefore nothing to verify against any primary source: 0 claims
checked, 0 ok, 0 wrong. The filed row claims new_items 2, sourced_items 0,
gaps_closed 1, authority_read n — none of it is verifiable, and the
gaps_closed 1 in particular has no filed gap-closing row to check. The
counts are left as filed; only the verdict changes.

## The 5 verdicts (no claims to sample)

1. (no claim 1 — absent) — beat cut, nothing filed, nothing to check.
2. (no claim 2 — absent) — beat cut, nothing filed, nothing to check.
3. (no claim 3 — absent) — beat cut, nothing filed, nothing to check.
4. (no claim 4 — absent) — beat cut, nothing filed, nothing to check.
5. (no claim 5 — absent) — beat cut, nothing filed, nothing to check.

## STATS-NOEMA.csv row N-298, written back

`N-298,B101,W,17:14,17:16,2,0,0,0,0,0,0,no,ravi,0,0,1,no,n`
— verified_ok 0, verified_wrong 0 (unchanged), effective pending-review → no.
Claimed counts (new 2 / sourced 0, gaps_closed 1, authority_read n) left as
filed; they are not verified.

## playbook fix

REVIEW-N sampling assumes the filed row's beat exists; N-298 was filed
against a beat Hadi cut at 00:33, hours before the W pass ran at 17:14.
Fix: the dispatcher must skip REVIEW-N creation for any N-row whose beat
has no beat file and no final_script id (auto effective no, 0/0) — a
REVIEW-N job should never be created for a cut beat.

STATS new_items=2 sourced_items=0 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
