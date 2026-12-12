---
id: N-403
row: DOC-PREFLIGHT-V2
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:33 EST"
attempts: 1
report: JOB-doc-preflight-v2-n403.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:30"
end: "17:33"
branch: muse/sz-jobs
plan_ready: no
---

# N-403 DOC amended preflight v2 — fixing N-394 critique of N-383

Scope: read-only amendment of JOB-doc-preflight-n383.md answering each defect in JOB-doc-crit-preflight-n394.md. No code run, no new beat audit, no adoption claim. Never self-review; reviewer ravi pending-review. Adoption as required r-022 frontmatter is Ravi's decision.

3 load-bearing claims (one fix per N-394 defect):

1. **Fix 1 — terminal precedence, disjoint sets, one verdict+reason per row (N-394 #1).** Gates evaluate in strict order and stop at first verdict: Gate 0 (row validity) → Gate 1 (primary presence) → Gate 2 (dispatch contract); a row gets exactly one `preflight: pass|skip|no-dispatch` and one `preflight_reason`. Reason enum extended: `new|retired|nonexistent|locked|no-authority-row|missing-package|missing-subpath|stale-pass|duplicate`. Worked examples (normative): B110 = `no-dispatch/locked` (never CODE SKIP, even though md+JSON also missing); B111 = `no-dispatch/nonexistent`; B070 = `no-dispatch/no-authority-row` (missing SOURCE_MAP row/context file is Gate 0, not Gate 1 `comment/`+`review/` SKIP — sync alone cannot flip it, an authority row must be authored first); retired B090/B091/B098/B100/B101/B103/B104 = `no-dispatch/retired` and are removed from every Gate 1 live set (e.g. `grounded/` W set is B092–B107 minus retired, listed explicitly, never as a bare range). B108/B109 = `no-dispatch/new`. Only rows passing Gate 0 may appear in Gate 1 sets, so no beat is in two gates.

2. **Fix 2 — reachability evidence, PASS expiry, named owner and re-check trigger (N-394 #2).** `checked` entries are objects, not bare paths: `{path, base: <clone commit/branch>, machine: <id>, at: <ISO timestamp>, bytes: <size>}` (tarball members: `{tarball, member, bytes}`); `authority_read: y` requires `authority: {file, row}` citation. Scene-JSON "text" threshold defined: file parses, and `nodes+signals+cues+tracks` total entries ≥1 with at least one non-empty text-bearing field — metadata-only/empty `{}` = missing. A `pass` is valid only for the recorded `base`; any base/branch change, or age >24h, downgrades it to `skip/stale-pass` until re-checked — mirror of the superseded-SKIP rule in N-383 claim 3. Owner: the dispatcher (parent/Noema loop), not the worker — preflight runs before spawn, worker only verifies its dispatch record matches its clone base and stops on mismatch. Re-check of `skip`/`no-dispatch` only on a recorded trigger id in frontmatter: `recheck_trigger: <sync-id|ruling-id>` (package sync, fragment-JSON sync, or Ravi/Hadi ruling); no trigger = no re-dispatch, no rediscovery worker.

3. **Fix 3 — capped partial, dedup gate, pilot before required (N-394 #3).** `partial_missing` may name only sub-paths inside a present primary package; if a whole named package (e.g. B087 `comment/`) is absent that is Gate 1 `skip/missing-package`, never partial. Partial dispatch additionally requires `claims_bound: [<paths/topics excluded>]` and reviewer checks no claim cites an excluded path; >1 partial sub-path or any partial on the beat's sole primary = `skip/missing-subpath`. New Gate 2 check: dispatcher greps existing JOB docs for same beat+family+row; a prior done/pending-review JOB with same scope = `no-dispatch/duplicate` unless `supersedes: <id>` with stated delta — this is where the ≤3-claim/0-duplicate cap becomes checkable (claim count checked at review, duplicate checked at dispatch; reviewer≠owner remains a frontmatter equality check). Pilot rule: fields stay proposed, not required r-022, until one pilot batch records (a) ≥1 rejected dispatch as negative test (e.g. a B070/B110 dispatch the gates stop), and (b) SKIP-rediscovery rate = workers dispatched to already-known SKIP ÷ total dispatches, target 0, reported in STATS/HQ; only then Ravi may make fields required. Until pilot passes: gaps_closed=0, no effectiveness claim.

Gaps: amendment is spec text only, untested by script (no code run per task); beat sets inherited from N-383/N-375, not re-audited; pilot, syncs, and Gate-0 rulings are Ravi/Hadi actions, OPEN. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-403,ALL,DOC,17:30,17:33,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
