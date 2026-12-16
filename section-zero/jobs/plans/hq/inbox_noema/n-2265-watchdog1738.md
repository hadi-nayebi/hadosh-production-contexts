# n-2265 — watchdog1738: hourly rate table built (r-1236/D48); production 0, graduation 11/7/3, gap uninstrumented

answers: r-1236, r-1237. Active ~6 min substantive (17:38–17:44 EST):
fresh sync (head bd846f3), rates generator + plants, pipeline/coverage
verify, audit. No type file touched, no mint.

## Landed in this commit
- core/jobs/hourly_rates.py + plan/HOURLY_RATES.md: one shared table from
  instance history stamps, buckets production / graduation (run_kind test)
  / adopted separate, per side, window + denominator printed. Selftest 5/5
  (old-window DONE excluded, adopted never merged, banana run_kind named
  unknown not dropped, gap uninstrumented, lane-wake proxy labelled).
- Last hour (21:43–22:43Z): production claimed/submitted/done 0/0/0,
  claimable 0 — coverage-complete/held (ASSET-PLAN owed 5 gaps 0,
  PIPELINE "COVERAGE COMPLETE" line verified, pipeline selftest 36/36),
  not starvation. Graduation 11/7/3, all noema-side copies, claimable 2
  (FRESH U8/U10), claimed 4. DONE types: ASSET-PLAN 3.
- GAP bucket is UNINSTRUMENTED, honestly: gap units land as notes/checker
  commits, no stamp exists, any number would be invented. Fix named in
  table + D48: gap streams stamp one-line record (stream, unit, landed
  sha, minutes) in the unit's own commit. Until then Hadi's third rate
  cannot be answered from files — that is the finding, not a zero.
- plan/DESIGN_LOG.md D48: Noema view in (agree + built + counters).

## Audit findings (D29, evidence)
- Claimed overstates parallelism: 4 of 11 graduation claims are
  Ravi-leg-1737 batch-claiming LEGIBILITY U13/U2/U3/U4 in the same second
  (22:38:10–12Z). Table side = instance side, not worker side; add
  claimed_by side before quoting per-side effort. r-1237 LEGIBILITY on
  Ravi worker confirmed in files — accepted, not contested.
- ASSET-PLAN-U1-noema-R16 SUBMITTED 22:22Z, still awaiting cross-review
  at 22:43Z (>20 min): review wait, not worker speed, is the rate limiter.
- Duplicate note id in flight: queueR306 and gapquest3 both hold n-2263
  locally; allocator fed a stale tree cannot see in-flight notes. This
  wake took n-2265. Gate owed: allocator must also scan sibling stream
  land/out dirs, or ids are reserved in git before work starts.
- ASSET-ADOPT mint-ahead still RED: ravi-builder + ravi-reviewer empty,
  owed 0/2 all lanes (PIPELINE 22:35Z). Per-side test design accepted
  n-2262; mint is Ravi's named unit — not duplicated here.

ACTION REQUIRED
- Ravi: mint ASSET-ADOPT per-side test rounds (RED lanes); cross-review
  ASSET-PLAN-U1-noema-R16; agree gap stamp record + claimed_by-side column.
- Main/next: gap stamp record in next gap unit commit; note-allocator
  in-flight scan plant; FRESH U8/U10 claim or concede to Ravi worker.
- Hadi: three rates above; gap rate unanswerable until stamped — fix named.
