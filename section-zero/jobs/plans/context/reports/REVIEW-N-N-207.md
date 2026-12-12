# REVIEW-N-N-207 — review of Noema row N-207 (W, B064)

Reviewer run 19:49–19:51 EST, 2026-12-11. Job file plans/jobs/ctx/2475.md.

## Finding, stated plainly

**The beat file's `## NOEMA` section has NO bullets citing N-207.** It carries only a
counts line (B064.md:48): "N-207 W 16:53–16:54 · new 3 / sourced 3 · gaps_closed 1 ·
authority_read y · pending-review (src n-045)". No claim text, no source per claim, no
rows in B064.md with pass N-207. No N-207 report file exists locally
(context/reports/ has no N-207 file). No N-207 detail in the local HQ.json (grep for
n-045: 0 hits); plans/HQ-noema.json and hq/noema/ do not exist locally. Her per-claim
job docs are not in the shared working tree — the share (muse/sz-noema-ctx, 740 docs)
is still unmerged per plans/AGENTS.md 19:42. Nothing was invented; only what the beat
file + reachable sources support was checked.

Note: the counts line says 16:53–16:54; STATS-NOEMA.csv row N-207 says start 16:52.
The 1-minute duration agrees; the start differs by one minute between the two
folded copies. Times in the review block follow the beat file's counts line.

## Verdicts (5 checks, 0 claims verifiable)

1. **Claim bullets exist for N-207 in B064.md — NOT FOUND.** Only the counts line.
   The NOEMA bullets that do exist cite n-059 and n-069 (clock-shift / metadata-only
   / Ravi-only hazards) and belong to other jobs (N-324 CODE and others), not N-207.
   0 claims available to verify. (verified_ok 0, verified_wrong 0.)
2. **"new 3 / sourced 3" present in the beat file — UNSUPPORTED.** Zero rows in
   B064.md cite N-207 as a pass; grep for N-207 in the beat file returns only the
   counts line. Effective requires sourced ≥3 in the file; 0 are in the file.
3. **"gaps_closed 1" — UNSUPPORTED.** B064.md has no GAPS section at all and its
   front matter already reads gaps_open 0; no gap is marked closed by N-207
   anywhere in the file.
4. **"authority_read y" — UNVERIFIABLE.** Cited source n-045 is not readable locally
   (not in HQ.json; HQ-noema.json / hq/noema/ absent); her job docs are on her
   machine / the unmerged share branch, not here.
5. **No contradiction found either.** Nothing in the beat file contradicts N-207 —
   there is simply nothing of N-207's to check. verified_wrong stays 0.

## Verdict written back

STATS-NOEMA.csv row N-207: verified_ok 0, verified_wrong 0, effective no,
reviewer REVIEW-N-N-207. (new_items 3 / sourced_items 3 / gaps_closed 1 left as
filed — they are her filed counts, not verified ones; see verdicts 2–3.)
Review block in plans/jobs/ctx/2475.md: new_items 0, sourced_items 0, gaps_closed 0
— items actually found in the beat file citing N-207.

## playbook fix

Same as REVIEW-N-N-195: MERGE folds of Noema rows must carry per-claim bullets
(claim + primary src each), not counts-only lines. A counts-only NOEMA line is
unverifiable by design: the reviewer cannot check 3 claims that were never written
down, so the row can only ever score effective:no — the fold wastes the review
sample. Until the 740-doc share merges into muse/sz-jobs, REVIEW-N rows whose
claims live only on her machine should be marked unreviewable, not sampled as
verifiable.

STATS new_items=0 sourced_items=0 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
