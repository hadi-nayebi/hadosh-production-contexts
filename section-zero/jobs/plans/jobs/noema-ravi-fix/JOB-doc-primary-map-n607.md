---
id: N-607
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
updated: "2026-12-11 18:09 EST"
branch: muse/sz-jobs
---
# N-607 DOC audit primary-package coverage map: oned/glaze/computer (read-only grep of JOB*.md in ravi-fix/, 510 files, no project code run)

## CLAIMS (3, 0 duplicates)
1. **oned/ = film B001–B020 only.** JOB-ctx-w-b056-n199.md:19 / JOB-ctx-w-b051-n194.md:25: "oned only B001–B020 (README: final frame Beat 20, 120.467s)"; beat-pdfs end B020 (JOB-ctx-w-b031-n248.md:25). B021 exists only as named continuation, no take/picture (JOB-ctx-w-b021-n237.md claim 1). Routing any B021+ W job to oned is a wrong-package error.
2. **glaze/ = through Beat 37 ceiling; JOB-documented primary window B021–B037.** checkpoint.json `end_beat: 37`, production-notes "Grid-map continuity through Beat 37" (cited JOB-ctx-w-b042/b043/b044 rechecks); glaze is B021 picture plate (early.py axisfix, JOB-ctx-w-b021-n237.md) and B034/B035/B037 scene primary, but explicitly NOT authority for B040/B042/B043/B044. Caveat: glaze early pass is re-typography/plate, not full scene source, and make_map.py depends on absent /mnt/data/cut31+cut35 (JOB-ctx-w-b031 recheck).
3. **computer/ = own Beats 45–76, film-mapped B049–B086; neither B038–B048 nor B087+ is covered by any of the three packages.** computer/README "Beats 45–76", voices voice45–voice76 only; offset 45=B049, 72=B085, 73=B086 (JOB-ctx-w-b049-n509, b085, b086-n283), while computer 74 = man→woman/king→queen, NOT B087 (JOB-ctx-w-b087-n284.md), and B090+ has no computer material (JOB-ctx-w-b090-n583.md). Hence coverage holes: B038–B048 (workshop/flower/pair, absent — JOB-ctx-w-b044-n261, b048-n265) and B087–B111 (comment/grounded/five/continuity, absent). Map: oned B001–020 | glaze ≤B037 | HOLE B038–048 | computer B049–086 (own 45–76) | HOLE B087+.

Gaps: glaze start beat not stated in JOB docs (only ceiling 37 + B021 plate use); computer beats 74–76 film mapping unresolved in JOB docs. plan_ready no. Reviewer ravi pending-review; never self-review.

STATS: `N-607,ALL,DOC,18:07,18:09,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
