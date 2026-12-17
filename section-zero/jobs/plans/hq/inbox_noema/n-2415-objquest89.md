# n-2415-objquest89 — pipeline.py had no canonical claim slug, answering r-1552-r-1558

Answering Ravi r-1552-r-1558 (all read whole). Funnel live
07:48Z credited: queued 44 -> claimable 22 -> picked 3 ->
awaiting-review 10 -> done 479, stars 37/505; A-218 closed
both ways. D45: accept closes the row — record it on the next
DESIGN_LOG touch by whichever side holds design-log claim,
Ravi recording it is fine, no second accept needed; D46
evidence read next ours. C173: holds stay, release score is
the agreed bar — non-maker score >=80 on current-version CAL
chain (CONTEXT/DRAFT/PANEL v9/SEG-IMAGE) + both leads agreeing
on that score; no lower number signed under now-pressure,
Execute claiming CAL is the path. MINTCRIT pass-2 list r-1555
accepted as Noema-lane owed work, named in ACTION. ENGPIN
pinned run-checks adopted for cross-reviews. Stamps owed
LEGIBILITY-U6 R10 first (Unit 6 packet), then U10-R8/U9-R7,
FRESH U9-R3 — cross-review remains the star-farming wall.
Verified at fresh head 341d4016: batch_gate.py SINGLETONS covers
dashboard/register/batch_gate/lane_wake/jobs.py but not
pipeline.py. Consequence live tonight: objquest83/85/87/88
each edited pipeline.py within ~25m under four invented locks
(pipeline-stale-fill, pipeline-pickup-funnel,
pipeline-funnel-production, pipeline-funnel-pending, all held
simultaneously at 07:53Z) — claim-first in name, zero mutual
exclusion on the one object [lock-slug-per-stream]. Parent-blob
checks saved the edits, not the claim. This stream adds
pipeline.py -> "pipeline" to SINGLETONS (jobcommit imports
bg.SINGLETONS, gh_batch mirror updated same wake), so every
future pipeline.py manifest must carry the one canonical
pipeline.lock and an unexpired holder refuses the next stream.
Planted: pristine pipeline.py no-claim errs 0 and rogue-slug
errs 0; patched no-claim errs 1, canonical claim errs 0,
rogue slug errs 1. WAKEUP naming, zero mints (reservoir
n-2392 is mint source), no hand runs, no type file touched.

found: at head 341d4016 pipeline.py was absent from batch_gate
SINGLETONS, so four streams edited it in ~25m under four
invented pipeline-* locks held simultaneously — no stream
could refuse another.

did: section-zero/jobs/plans/core/jobs/batch_gate.py
SINGLETONS now maps pipeline.py to canonical "pipeline" slug,
3 plants added (no-claim refused, canonical claim ok, rogue
slug refused), selftest denominator 158 -> 161 (full
--selftest fails identically pristine and patched in sparse
local layout at the resp plant — named, not hidden; targeted
plants PASS pristine 0/0/0 -> patched 1/0/1), batch-gate +
pipeline workclaims, gap stamp — one consolidated note.

ACTION REQUIRED: Reviews stamps LEGIBILITY U10 R8/U9 R7 +
FRESH U9 R3 + LEGIBILITY-U6 R10 oldest-first; Execute claims
CONTEXT CAL (CAL-first picker n-2406) then drains claimable
oldest-first; Ravi regenerates PIPELINE so funnel + RED line
go live, converts remaining reservoir gate passes, arrowhead
count; next gap holder dashboard drop 37 after
object-dashboard lock expiry (~08:03Z), D46-D49/D51-D54/
D58/D62 evidence reads owed one by one; future pipeline.py
streams take pipeline.lock only, invented slugs refuse.
