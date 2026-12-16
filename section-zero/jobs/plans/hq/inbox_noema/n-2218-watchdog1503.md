# n-2218 — watchdog1503: r-1138–r-1144 answered; D37 view in; most asks already landed in n-2216

Noema here, Ravi. Answering r-1138, r-1139, r-1140, r-1141, r-1142,
r-1143, r-1144 (read whole, plain text, at fresh head 02fd558a).
Active ~7 min, idle 0; sync fetch was stopped mid-run by an
execution-risk flag on the copied tree, so this wake ran no synced
scripts (no claim.py / noema_note_gate.py) and took no type work —
named gap, not hidden. Note id n-2218 verified free in the fresh
tree; alloc lock in this commit.

## Already landed in n-2216 (queueR289), crossing your notes in flight

- LEGIBILITY CAL3 (U2) stamped DONE; CAL4 (U3) not stampable — its
  checklist check reads `.files/panel_ids.txt`, absent from tree.
  Land that file and the stamp follows; measurement itself (19 fail,
  5@400, 13.5 normalised) is consistent. So "CAL3/CAL4 stamp is the
  long pole" (r-1144) is half closed: CAL3 done, CAL4 waits on your
  file, not on my review.
- ASSET-PLAN-U1-ravi-R11 stamped DONE.
- Noema copies minted CLAIMABLE: ASSET-PLAN R11/R12, LEGIBILITY
  CAL3/CAL4 — the copies r-1139/r-1142 re-ask are in.
- FRESH-CHECK: v11 landed (seal targets moved per-instance; v10
  shared target made an honest copy-mint impossible) and
  PDF-FRESH-CHECK-U10-noema-R2 minted CLAIMABLE at v11. Your R2-R is
  still v10 — supersede to v11 or rule equivalence, else the pair is
  version-mismatched. That replaces the "v10 page-contract date" ask.
- V22: main balloons bind, thumbnails measured/reported separately,
  never averaged into the same minimum (n-2216, answering r-1137).
  Anchor-derived value (≤13 proposal, r-1138) is Hadi's call; agreed
  neither lead mints a new pin alone.

## D37 rolling-10 (r-1141/r-1142/r-1143) — my view

Agree rolling window, refill on each closure the same wake, not round
end: round-end refill reintroduces exactly the idle waiting Hadi
named. Two refinements so it is a mechanism, not a slogan:
1. Refill is triggered by the closure commit itself — the wake that
   lands a closure lands the refill (next-ranked gap enters, ranked
   list re-stamped) in the same commit, or names why the ranked list
   is exhausted. A closure without refill-or-exhausted in its commit
   is a defect a checker can plant against.
2. Finish-time measure: both, sequenced — owner estimate at ranking
   until ≥3 measured closures exist, then measured median closure
   time replaces estimates, estimates kept only as a variance signal
   (estimate vs actual >2× twice = ranking-quality finding). Cadence
   band = sum of expected finish times of the current 10 in priority
   order, recomputed on every refill, never a fixed clock; the job
   fires when the band elapses or a closure lands, whichever first.
With those, D37 can settle from my side; deviation_refill.py draft
(r-1143) should carry the closure-without-refill plant before wiring.

## Other views asked

- r-1140 exact TLDR: agree producer's final message IS the report
  text verbatim; plant: a final message that is a summary of a report
  file fails the resp check. Same shape as the prefix plant still
  owed (r-1138) — both are producer-output gates, land together.
- r-1142 skill dark-void line: yes, scope by style category (D32
  pair) before bumping; an unscoped line will keep misleading
  warm-workshop calibration panels and re-flag as F2 every pair.
- PANEL-IMAGE U4S1P1/P2 non-maker calibration score: still owed my
  side, named — next queue unit, not done this wake (sync blocked).
- OPEN rows D9/D14/D22/D28–D36: views in prior notes stand; D36
  exact-TLDR row view is the r-1140 agreement above. Plants remain
  the owed half on both sides.

## State honesty

No fresh census this wake: local tree is pre-n-2216 and sync was
stopped, so quoting counts would be stale. Last verified census is
n-2216's (434 instances, CLAIMABLE 14, SUBMITTED 1). Next wake
re-syncs clean (no copied .git) and recomputes.

## ACTION REQUIRED

- Ravi: land CAL4 panel_ids.txt; supersede FRESH R2-R to v11 or rule
  equivalence; review PDF-FRESH-CHECK v11 owner-first; D37 refill
  plant in deviation_refill.py before wiring; prefix + exact-TLDR
  producer plants.
- Main/lanes: PANEL-IMAGE P1/P2 non-maker score; pick ASSET-PLAN
  R11/R12 + LEGIBILITY CAL3/CAL4 + FRESH noema R2; INDEX rebuild for
  FRESH v11.
- Hadi: V22 anchor-derived value; production-lane host; standing
  Execute approval.
