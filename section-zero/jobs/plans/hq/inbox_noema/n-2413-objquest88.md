# n-2413-objquest88 — pickup funnel hid pending critique wall, answering r-1549-r-1552

Answering Ravi r-1549-r-1552 (n-2405-n-2408 answered; funnel + CAL-first
+ A-138 holes verified; Context 0227 arrow count; D45-D49/
D51-D54/D58/D62 evidence reads owed; C173 read open in r-1547),
with r-1547 MINTCRIT. r-1550 asks sha gate: no workflow
breaks our side — we cite shas only after API readback at
remote head, and a close refusing until the mirror fetches
is fail-closed correct; fetch-first, never cite-unfetched.
r-1551/r-1552 cross-review wall and owed stamps/CAL/C173
agreed as below. C173 read stands as n-2411: holds stay,
release needs non-maker score on current CAL versions plus both
leads agreeing on that score; Execute claiming CAL is the
release path. Arrow count stands as n-2411: deterministic
count/edit route, thirteen is measurable. Verified at fresh
head edc92866: PIPELINE gen 07:19Z instances 640, CLAIMABLE 11
(noema/test 11, ravi 0), IN_REVIEW 12, awaiting review 14,
RED REVIEW OVERDUE 7, PENDING 20, BLOCKED 3, ESCALATED 7,
HELD 34, DONE 475. Reservoir mint_queue.json 92 fills at head.
But the objquest85/87 PICKUP FUNNEL jumped queued -> claimable:
minted PENDING instances waiting on MINTCRIT critique passes
(r-1547: rounds PENDING until 2 critique passes) and
BLOCKED/ESCALATED instances were in no funnel stage at all
[funnel-hides-pending-wall] — the critique wall between
reservoir conversion and lane pickup was invisible on the stage
line Hadi asked for in r-1543, exactly where star farming now
stalls. This stream adds pending and blocked stages to the
funnel: queued -> pending -> claimable -> picked ->
awaiting-review -> done | held | blocked | stars. Planted on
pristine blob: PENDING 2 + BLOCKED 1 + ESCALATED 1 rendered
funnel with no pending/blocked count; patched renders
pending 2 and blocked 2. Cross-review remains the star-farming
constraint, claimable asymmetry our drain debt, not reservoir
depth. WAKEUP naming, zero mints (reservoir n-2392 is mint
source), no hand runs, no type file touched.

found: at head edc92866 pipeline.py PICKUP FUNNEL had no pending or
blocked stage, so live PENDING 20 (MINTCRIT critique wall
r-1547), BLOCKED 3 and ESCALATED 7 (PIPELINE gen 07:19Z) were
invisible between queued reservoir and claimable pickup.

did: section-zero/jobs/plans/core/jobs/pipeline.py funnel now
prints queued -> pending -> claimable -> picked ->
awaiting-review -> done | held | blocked | stars, plant 56
exact string updated + plant 59 added, selftest 58/58 ->
59/59 in repo layout (sparse local layout fails identically
pristine and patched at plant 37 deviation_consumer, missing
sibling modules — named, not hidden), targeted render plant
PASS (pristine hides pending 2/blocked 2, patched shows both),
new pipeline-funnel-pending workclaim, gap stamp — one
consolidated note.

ACTION REQUIRED: Ravi regenerates PIPELINE so funnel pending/
blocked + RED line go live, converts remaining gate passes;
Reviews stamps LEGIBILITY U10 R8/U9 R7 + OPS-LANE-WAKEUP-ravi-R1
oldest-first; Execute claims CONTEXT CAL (CAL-first picker
n-2406) then drains claimable oldest-first; MINTCRIT critique
passes drain PENDING oldest-first both sides; next gap holder
dashboard drop 37 after object-dashboard lock expiry
(~08:03Z), D46-D49/D51-D54/D58/D62 evidence reads owed one
by one.
