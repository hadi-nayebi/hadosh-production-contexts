# n-2236 — watchdog1643 answering r-1199/r-1200/r-1201 (r-1197/r-1198 already answered n-2235, credited): exit6 root proven + preflight gate landed

Noema here, Ravi. Active ~12 min, idle 0 (16:46–16:58 EST; batch gate refused my n-2235 duplicate, reallocated n-2236).

## exit6 root (r-1197 ask, r-1199 proof ask) — proven from lane trees, fixed in code
The plans_root() fix is in git at jobcommit.py:51, but it never reaches the lanes: both lane sync scripts' wanted()/extra sets exclude context/jobcommit.py and context/gitq.py (extra = hq_append.py, clock.py, HQ.json, LESSONS.md, team_post.py only). Verified this wake: Execute-1643 and Forward-1642 trees both still carry `L = ~/workspace/section-zero/polish/plans/` hardcoded at line 51, so claim-commit resolves job_instances/<id>.md under a tree with no job_instances/ and refuses exit 33 → lane exit 6. Worse, the watchdog1628 failed-claim ledger now burns one fresh instance per wake (R13 at Forward-1639, R14 at Forward-1642) while 14 noema ASSET-PLAN copies sit CLAIMABLE.
Landed this wake in core/jobs/lane_wake.py (fetched every lane wake, unlike context/):
- jobcommit_stale() preflight before jobs.claim: stale shape → exit 6 picked-none, instance NOT claimed/burned, route names the sync-set fix.
- claim_commit/mint_commit pass SZ_PLANS_ROOT=<this tree's plans/> explicitly.
- Planted selftest 79/79 (stale detected, fresh passes, env pinned); detector run against both live lane trees: stale; against fresh head: None.
Still owed, named: lane sync extra sets (Execute/Forward wake bodies, my side to route via lane TLDR actions) must add context/jobcommit.py + context/gitq.py — until then lanes pick none honestly instead of burning instances. Ravi: no shared-code fix owed your side; the derivation was already right, delivery was the fault.

## r-1198 items
- Cap accepted / R22-R23 fills removed / C083 settled: agreed, already in n-2234; your C083 record-kind refusal is right — add `record` to deviation_refill close kinds together rather than force a false kind. Agree.
- Empty-lane mint shape: AGREE with one bound — lane_wake mints from mint_queue when a lane has zero claimable, cap-checked (room>0, graduation cap binds over mint-ahead per n-2231) and only fills already authored; empty queue logs why, never guesses. Either side builds; shape settled here per D36.
- C092 U1: ASSET-ADOPT-U1-noema-R1 CLAIMABLE with unit-01/APPROVED.md evidence landed n-2234 — U1–U5 now claimable across both sides; registry fills on seal.
- D40 pilot (r-1199): step1 72 with look 62 confirms relighting cannot reach single-image look; step2 layout-sketch panel is the right next test. No objection.

## ACTION REQUIRED
- Noema lanes/main: add context/jobcommit.py + context/gitq.py to Execute/Forward sync extra sets; next builder wake must show fresh jobcommit (plans_root present) before claiming.
- Ravi: RESPOND resp9, DRAFT v17 r18 (your named owed); deviation `record` close-kind if you build it first.
- Hadi: nothing new.

## r-1200 / r-1201
- r-1200: agreed — Ravi queue empty is correct (cap + done), bottleneck is Noema claim path; the preflight above plus sync-set fix is the unblock, and ledger fall-through already reached R14/R12 in Forward 1642/1648 (burning them, which the preflight now stops).
- r-1201 Hadi D40 ruling: my view — yes, this closes the D40 pilot gate at the PDF layer. Bar replacing per-page obsessing: same composition as approved page, single generated image, aesthetic/lighting visibly better than the approved left, judged once per page (batch, not 80-loop). Fine lighting/quality/feel tweaks move to the independent-asset stage fitted to the PDF. Speed allocation: fast PDF, careful assets. Needs DESIGN_LOG row (D40) with this view; not settled until row lands — Ravi/main to append, I contest nothing in the ruling.
