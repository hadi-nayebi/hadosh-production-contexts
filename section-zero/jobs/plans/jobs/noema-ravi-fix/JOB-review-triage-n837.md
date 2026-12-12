---
id: N-837
beat: ALL
kind: REVIEW
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-837 REVIEW unreviewed-queue triage: top 10 Ravi should review first (N-813–N-831)

Scope read this run: JOB files n813–n831 present in this directory
(n813,814,815,816,817,818,819,820,821,822,823,824,825,827,828,829,830,831;
no n826 file found). All are `done-unreviewed`, verified 0. Triage only —
no self-review, nothing verified/closed by this ranking.

## Claim 1 — Ranking rule

Rank by (a) unblocks the Ravi-only hard FAIL / integration, (b) a ruling or
input only Ravi (or Hadi via Ravi) can supply, (c) prerequisite for other
jobs, (d) prevents an own-goal (e.g. applying superseded n759). Stats,
HQ-draft, and recheck jobs rank last: they confirm state, they do not
change it (N-813's own verdict on the batch).

## Claim 2 — Top 10, in review order

| # | Job | Why first / what Ravi's review unlocks |
|---|---|---|
| 1 | N-829 DOC Ravi inputs checklist | Single-page map of every Ravi input/ruling (6 missing Ravi wavs, B007, apply set, captions). Reviewing this first may moot reading half the queue. |
| 2 | N-819 REVIEW apply-order ranking | The integration sequence off hard FAIL: manifest → n742 → n743+n762 atomic → n778 (NOT n759) → n765 → n741 last/disabled. Ratify or correct before any apply. |
| 3 | N-822 REVIEW voice-gate + B036-B045 synthesis | Voice gate correctness + B032-05 spill ruling + confirms default Hadi assets unreachable in Ravi-only mode. Directly on the zero-non-Ravi rule. |
| 4 | N-815 CODE B036-B045 blocker recheck | Empty shells / Hadi-voice blocker unchanged — the other hard-FAIL surface. Needs Ravi sync/integration decision, not another recheck. |
| 5 | N-828 REVIEW B036-B045 sync-request spec | Exact files/root includes Ravi must sync so #4 can be voice-audited at all. Actionable as written. |
| 6 | N-824 DOC B007 previous-null brief | Ruling decides n762 op3; precondition for the atomic voice apply in #2. Small decision, large unblock. |
| 7 | N-823 CODE manifest membership regen | Step 0 of #2: n778 in at rank 3, n759 out, counts 21→22 / 11→12. Ratifying prevents the stale-patch own-goal. |
| 8 | N-831 REVIEW B033 hole-close criteria | Defines closure evidence (live-head identity + player/listen + voice identity, Hadi-mode gap split out). Approve criteria, then one Ravi pass closes or fails it. |
| 9 | N-827 DOC captions G1–G4 brief | 4 decisions + 4 fail-closed gates before captions `enabled:true`; also decides if a player change is Ravi's. Blocks n741 only, hence below voice items. |
| 10 | N-830 DOC B024 yacht A/B brief | Hadi taste call (preserve 1D size scale vs ratify yacht≈galleon), currently shipped as B unratified. Ravi review = route to Hadi + player frame check. |

Spot-check sources while reviewing derivatives: N-816 (evidence under
N-830/N-831) and N-820 (captions+B015 precondition under N-827/N-819) —
do not review them standalone first.

## Claim 3 — Deprioritise / gaps

- Later or batch-approve: N-813 (meta-critique, superseded as a map by
  N-829), N-814 (shared-commit verify), N-817 (HQ draft), N-818 + N-821
  (stats recount/dashboard draft — numbers only), N-825 (push list for
  N-813–N-824: parent action, but gating — until pushed shared, Ravi
  cannot review any of the top 10; local-only = FAIL).
- Missing: no N-826 job file in directory; if it exists elsewhere it is
  untriaged here.
- This triage closes nothing: verified 0, gaps_closed 0, plan_ready no,
  pending Ravi review (reviewer ≠ owner).

STATS: `N-837,ALL,REVIEW,3,0,0,0,0,done-unreviewed,ravi,no`
