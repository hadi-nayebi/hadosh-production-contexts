---
id: N-764
beat: ALL
kind: CODE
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

# N-764 CODE ALL patch apply-order dry-run script

Built `apply_order_dryrun_n764.py` (this dir) from `JOB-code-patch-order-n758.md`;
ran it, exit 0. Parses the 4 patches in N-758 safe order, extracts each
proposed write as (target, path, beat), tracks them in an in-memory virtual
state, reports exact write-write conflicts + carried hazards, and hashes
`integrated/` before/after to prove zero writes. No self-review; Ravi reviews.
Ravi-only: zero non-Ravi, one clip = hard FAIL — this script does not PASS it.

## Claim 1 — run result: 0 exact conflicts, 41 virtual writes, integrated untouched

```
APPLY-ORDER DRY-RUN (N-764) order: N-742 -> N-743 -> N-746 -> N-741
N-742: writes=0 effective=0 (no-op verified: operations=[] missing=[] dangling=[])
N-743: writes=38 effective=37 skipped_nochange=1 (B015 voice-15)
N-746: writes=3 effective=3
N-741: writes=1 effective=1 (root captions key, enabled=false, 35 entries)
exact write-write conflicts: 0; beat overlaps (effective): {}
virtual writes tracked: 41; integrated/ unchanged: True sha256=9f1104284ffa1b21
EXIT=0
```

Confirms N-758 claim 1 mechanically: no two effective writes share
target+path. B015 shows no effective overlap because N-743's B015 entry is
the no-change skip and N-741 is a root-key write — the B015 caption
semantic overlap (N-746 split vs N-741 hash) remains, hence N-741 last.

## Claim 2 — hazards surfaced by the script block PASS regardless of order

- N-743: `strict_failures_in_after` B010 `voice-10`
  (`asset='voice-10-revised' != voices.ravi='ravi-b010'`), beats without
  entry `['B007', 'B031']`, internal conflicts/duplicates empty. Apply
  success ≠ Ravi-only PASS until Ravi rules B010/B031 (+B007 coverage).
- N-746: new asset `arithmetic-twice-word-glazed` must exist before the
  node op; caption-cue onset to measure on the `ravi-b015` take.
- N-741: apply last, `enabled:false` only; 4 Ravi decisions + 4
  fail-closed gates outstanding; regenerate entry hashes/timings after
  N-746's B015 caption split or the B015 entry is stale.

## Claim 3 — script contract / limits for reviewer

- Read-only: only reads the 4 patch JSONs + hashes `integrated/` tree;
  exit 1 iff exact conflict found or integrated hash changed. Re-runnable:
  `python3 apply_order_dryrun_n764.py` in this dir.
- N-743 entries naming no file get an inferred chunk target from beat
  number (labelled `(inferred)` in code) — conflict keys for those are
  path+inferred-chunk, so Ravi should confirm chunk mapping on real apply.
- Does NOT validate `before` values against live chunk contents, render,
  or audit voice identity in player; snapshot/rollback per N-758 claim 3
  still required before any real apply.
