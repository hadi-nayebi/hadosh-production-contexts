# REVIEW-N-N-195 — review of Noema row N-195 (W, B052)

Reviewer run 19:44–19:46 EST, 2026-12-11. Job file plans/jobs/ctx/2471.md.

## Finding, stated plainly

**The beat file's `## NOEMA` section has NO bullets citing N-195.** It carries only a
counts line (B052.md:51): "N-195 W 16:52–16:53 · new 3 / sourced 3 · gaps_closed 1 ·
authority_read y · pending-review (src n-045)". No claim text, no source per claim, no
rows in B052.md with pass N-195. No N-195 report file exists locally
(context/reports/ has no N-195 file). No N-195 detail in plans/HQ-noema.json or
section-zero/hq/noema/ (grep, 19:44–19:45); n-045 not found in either. Her per-claim
job docs are not in the shared working tree — the share (muse/sz-noema-ctx, 740 docs)
is still unmerged per plans/AGENTS.md 19:42. Nothing was invented; only what the beat
file + reachable sources support was checked.

## Verdicts (5 checks, 0 claims verifiable)

1. **Claim bullets exist for N-195 in B052.md — NOT FOUND.** Only the counts line.
   0 claims available to verify. (verified_ok 0, verified_wrong 0.)
2. **"new 3 / sourced 3" present in the beat file — UNSUPPORTED.** Zero rows in
   B052.md cite N-195 as a pass; grep for N-195 in the beat file returns only the
   counts line. Effective requires sourced ≥3 in the file; 0 are in the file.
3. **"gaps_closed 1" — UNSUPPORTED.** B052.md front matter still gaps_open 1; the
   GAPS section still shows the ARC-6 fan/halo gap OPEN; no gap is marked closed by
   N-195.
4. **"authority_read y" — UNVERIFIABLE.** Cited source n-045 is not readable locally
   (not in HQ-noema.json or hq/noema/); her job docs are on her machine / the
   unmerged share branch, not here.
5. **No contradiction found either.** Nothing in the beat file contradicts N-195 —
   there is simply nothing of N-195's to check. verified_wrong stays 0.

## Verdict written back

STATS-NOEMA.csv row N-195: verified_ok 0, verified_wrong 0, effective no,
reviewer REVIEW-N-N-195. (new_items 3 / sourced_items 3 / gaps_closed 1 left as
filed — they are her filed counts, not verified ones; see verdicts 2–3.)
Review block in plans/jobs/ctx/2471.md: new_items 0, sourced_items 0, gaps_closed 0
— items actually found in the beat file citing N-195.

## playbook fix

MERGE folds of Noema rows must carry per-claim bullets (claim + primary src each),
not counts-only lines. A counts-only NOEMA line is unverifiable by design: the
reviewer cannot check 3 claims that were never written down, so the row can only
ever score effective:no — the fold wastes the review sample. Until the 740-doc
share merges into muse/sz-jobs, REVIEW-N rows whose claims live only on her machine
should be marked unreviewable, not sampled as verifiable.

STATS new_items=0 sourced_items=0 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
