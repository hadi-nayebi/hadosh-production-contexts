# REVIEW-N-N-232 — review of Noema row N-232 (W, B020)

Reviewer REVIEW-N-N-232, 19:53–19:56 EST. Beat file plans/context/B020.md read in full; STATS-NOEMA.csv row N-232 read; repo-wide search for N-232 done.

## Finding, stated plainly
The beat file's `## NOEMA` section contains NO content bullets citing N-232. Its only N-232 line is a counts summary (B020.md:32): "N-232 W 17:01–17:03 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-046)". No report file context/reports/N-232.md exists. Noema's per-claim job doc is on her machine / the unmerged muse/sz-noema-ctx share, not in this workspace. There is nothing to verify claim-by-claim, and no claims were invented.

## Verdicts
1. Counts line vs STATS row — CONSISTENT: B020.md:32 matches STATS-NOEMA.csv row N-232 exactly (17:01–17:03, new 3, sourced 3, gaps_closed 1, authority_read y). Counts only; not a source-verified claim.
2. Content claims attributable to N-232 — NONE FOUND: no W rows from N-232 were pasted into B020.md (stub file: CPT concepts + ARC tag + NOEMA section only). verified_ok 0, verified_wrong 0.
3. Report file — MISSING: no context/reports/N-232.md exists to sample 5 claims from, per the reviewer brief.
4. +0.6333s era-shift bullet (n-046, B009–B020) — NOT N-232's claim: it is a batch aggregate cited to HQ message n-046, repeated across B009–B020; no 0.6333s entry exists in context/CLOCK.md locally, so it is unverified here and counted neither for nor against N-232.
5. gaps_closed=1 — UNVERIFIABLE: no gap is named as closed by N-232 anywhere in the beat file; B020.md front matter shows gaps_open 0 (computed) with no W gap rows.

## Verdict written to STATS-NOEMA.csv row N-232
verified_ok 0, verified_wrong 0, effective no, reviewer REVIEW-N-N-232. Effective no: 0 verified claims, 0 rows in the beat file, no report — W-family effectiveness (≥3 sourced + ≥1 event/gap, ≤1/5 wrong) cannot be established.

## Playbook fix
A counts-only Noema fold is unreviewable: REVIEW-N sampling needs her per-claim job doc in the shared space (muse/sz-jobs, author noema, one commit per job — Hadi 19:27) before the row is filed, not after. Until her job docs land there, sampled W rows will keep returning verified_ok 0 / effective no on missing evidence rather than on wrong work.

STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
