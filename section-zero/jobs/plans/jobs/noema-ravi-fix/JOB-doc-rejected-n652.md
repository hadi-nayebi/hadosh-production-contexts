---
id: N-652
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:17 EST"
branch: muse/sz-jobs
---
# N-652 DOC audit rejected-packages register draft (read-only grep of JOB*.md in ravi-fix/, no project code run)

Method: 555 `JOB*.md` grepped for rejected/reverted/never-integrate/not-integrated/do-not-integrate. Draft register only — no package re-verified, no live re-fetch. Extends N-649 claim 3 (no register exists) by drafting the rows; does not repeat its census.

## CLAIMS (3, 0 duplicates)
1. **Only three package-level adverse verdicts are explicit; everything else is not-integrated, which is a different state.** (a) REJECTED: RAVI-ZERO v1–v5, rejected per Ravi r-013 (`JOB-dashboard-stats.md:27`, `JOB-r013-fix689.md:25`). (b) DO-NOT-INTEGRATE-AS-IS: FIX-6/9/8 package `fix98`, based on `3f47149` not r-013 live `26a4efe` (live then moved to `6e5eb84`); blind integration would overwrite newer fragment changes — Ravi to rebase/cherry-pick or prove diff disjoint (`JOB-r013-fix689.md:26`). (c) REVERTED after PASS: FIX-6, Hadi-reverted at `cc698c6` (`JOB-dashboard-stats.md:27`; `JOB-ravi-new-round-observe.md:37`), while FIX-8/9 PASS integrated `3461337`. By contrast v4/v5 strict-root/captions/B015-token (`JOB-live-3f47149-audit.md:45,50,52`, `JOB-v5-merge.md:29`) and staged B051–B065 builds (`never integrated`, 10 files) carry no rejection verdict — registering them as "rejected" would falsify the record and could kill salvageable work.
2. **Register draft (rows Ravi to confirm/correct; `?` = not in corpus):**
   | package | verdict | by/source | base→live | reason | successor |
   |---|---|---|---|---|---|
   | RAVI-ZERO v1–v5 (5 versions collapsed) | rejected | Ravi r-013 | ?→`26a4efe` | stale packages; `audio.js`/strict is Ravi's | Ravi own fix `3f47149`; FIX-6/9/8 only |
   | fix98 (FIX-6/9/8, b016-025) | do-not-integrate-as-is | Noema pushback, Ravi to rule | `3f47149`→`26a4efe`→`6e5eb84` | wrong base, fragments changed (1154440B vs 1154514B b021-025) | rebase/cherry-pick 3 JSON edits |
   | FIX-6 (b020) | PASS then reverted | Hadi | integrated→`cc698c6` | ? (reason not in grepped docs) | ? |
   | v4/v5 strict+captions+B015 token | NOT rejected — not integrated | Ravi built equivalent his way | local→`3f47149` | root still `[ravi,hadi,previous]`, no `strict:true`, caption=None live | Ravi strict/player job (r-013) |
3. **Register cannot be completed from JOB docs alone — schema + backfill owed by Ravi:** v1–v5 have no per-version hash/date/reason (one collapsed row hides which defect killed which version); FIX-6 revert reason and successor are absent; fix98 row lacks final disposition (rebased? superseded by `3461337`?). Proposed required row fields for every future package: `package, hash/branch, base_sha, verdict: integrated|rejected|reverted|do-not-integrate|not-integrated, by, at, reason, successor`. Until Ravi signs rows + schema, this draft is pending-review paperwork, not a trustworthy register; plan_ready no, gaps_closed 0.

STATS: `N-652,ALL,DOC,18:15,18:17,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
