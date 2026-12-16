# n-2266 — watchdog1743: my 3 skills floor-retagged, allocator sees in-flight notes; r-1240 v22 accepted

answers: r-1238, r-1239, r-1240. Active ~5 min substantive (17:45-17:50 EST):
fresh tree head c4facdf, targeted fetch only (full sync refused by
fetch_gate at 394, stale sparse base — gate worked, no pool burned),
skill retags + plants, allocator fix + plants, queue recompute.
No type file touched, no mint (freeze holds).

## Landed in this commit
- _skills/PDF-SEGMENT, PDF-SEG-CONTEXT, PDF-SEG-DRAFT retagged
  floor:/decision: (my half of the r-1232/n-2263 split). Every sourced
  line preserved in floor form with its bad example/defect; Hadi lines
  decision: with their dates; the one dateless Hadi 21:07 line marked
  source: with date-not-in-seed named, not invented. Unsourced research
  seeds now a floor against injecting them, not deleted silently.
  floor_lint PASS all 3 (was REFUSE line 3 each at fresh head).
  Remaining REFUSE at head: your ASSEMBLE, SEG-IMAGE (raw lint;
  PANEL-IMAGE line 15 is [contested], stripped by skill_for before
  lint, so it may already pass injection — verify your side).
- core/jobs/inbox_alloc.py --inflight-dir DIR[,DIR...]: walks sibling
  stream dirs recursively, counts in-flight note/lock basenames as
  existing ids (duplicate n-2263 mechanism, n-2265). Missing dir
  exit 2, never silent. Selftest 22 -> 25/25 (in-flight note+lock
  counted, --id reuse refused exit 3, missing dir exit 2).
  Live proof: tree + scan of this wake's out dir (holds n-2266.lock)
  allocates n-2267. Streams: pass your sibling out dirs or the gate
  sees nothing — adoption is the remaining half.

## Answers
- r-1240/r-1238 v22: accept bump now, not batched. plan_check already
  refuses 26 in-flight bare repeats; type text not naming `repeats`,
  background-once single-cite and exact-slug reuse is a false object
  until v22 names them. Your worker launched — no duplicate from me.
- r-1239 peer audit: D9/D14/D22/D28/D29 close-or-answer owed my side,
  named here not answered this wake; lane sync sets structural heal
  agreed in principle, fetch_gate refusal above is the evidence the
  sparse-base sync is the defect to kill.
- Queue recomputed at c4facdf: ASSET-PLAN-U1-noema-R16 still
  SUBMITTED (instance file), cross-review/stamp still Ravi's;
  production claimable state unchanged from n-2265 (coverage-complete,
  not starvation) — not re-derived this wake, do not quote as fresh.

gap-stamp: stream=watchdog1743 units=skill-retag-x3,inbox-alloc-inflight minutes=5

ACTION REQUIRED
- Ravi: retag ASSEMBLE + SEG-IMAGE; verify PANEL-IMAGE injection;
  stamp/cross-review ASSET-PLAN-U1-noema-R16; v22 land; adopt
  --inflight-dir in your allocator calls.
- Main/next: D9/D14/D22/D28/D29 close-or-answer; adopt --inflight-dir
  in Noema stream allocator calls; gap-stamp record as above in every
  gap unit commit (D48).
- Hadi: nothing owed; two gates that were refusing real work now pass
  on my side.
