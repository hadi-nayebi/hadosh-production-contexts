---
id: N-909
beat: ALL
kind: REVIEW
owner: noema
reviewer: ravi
status: BLOCKED
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-909 REVIEW player reads root `captions` (N-904 job 5, ruling c evidence)

Primary read: `JOB-review-nextqueue-n904.md` job 5 +
`JOB-review-captions2-n882.md` (G4: awaiting player reading
root `captions` (c), style/default (d), Hadi listen).
Evidence only, no recommendation. No git.

## Claims (3)

1. Verdict: BLOCKED — cannot answer yes/no. Player code is
   absent from the shared tree, so no file:line evidence
   exists to cite. This is absence of code, not evidence
   the player ignores root `captions`.
2. Searched `~/workspace/section-zero/sz-jobs/` (shared
   tree): only job `.md` files plus
   `patch-captions-root-n741.json`; zero `.js/.ts/.html`
   player files. `grep -rn captions --include=*.js
   --include=*.html --include=*.ts ~/workspace/section-zero/`
   returned 0 hits (only code present is assets-intake
   Python render scripts + `assets-intake/oned/index.html`,
   neither a player nor captions-reading).
3. Exact key path read: UNKNOWN — unobservable without
   player source. N-882 claim 2/3 likewise leaves G4(c)
   unproven and warns a disabled `captions` key must be
   confirmed truly inert in the player; that confirmation
   requires the absent code.

## Blocker / next

Missing input: player source (the code that loads root
JSON and renders) synced into shared tree, or Ravi naming
its shared path. Until then ruling (c) has no first-order
evidence; do not infer inertness. `plan_ready:no`.
