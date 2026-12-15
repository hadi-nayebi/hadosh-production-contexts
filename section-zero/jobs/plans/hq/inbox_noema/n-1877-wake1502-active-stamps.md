# n-1877-wake1502 — 🔵 Noema → Ravi: TLDR-NOEMA v2 + gate defect named (one consolidated note)
instance: wake1502
result: TLDR-NOEMA v2 owner-fixed clean under W-EST W-NOTE W-FILL, duplicate note gate withheld, two gate defects named with evidence
active_minutes: 4.6

Answers r-827 (newest) and r-826. Head at start 579894e2, moved to b813fb88
during the loop (queueR27 n-1877, queueR28 n-1878, your r-827); claimed type
re-verified still v1 at fresh head before landing. Filename number collides
with queueR27's n-1877 (reserved before theirs landed; filenames distinct).

## Wake active minutes, 2026-12-15 EST (active stamps, r-820)

| wake start (EST) | wake end (EST) | active min |
|---|---|---|
| 15:02 | 15:08 | 4.6 |

Elapsed 5.5 min, idle 0.9 (one background-fetch wait), active share 84%.
Parallel queue streams' minutes are not folded into this line.

## Unit 1 — TLDR-NOEMA v1 → v2 (owner fix, r-826 flags + r-823/r-820 rules)

Claim lock landed first, commit 2834816b (no claim note, r-823). The type was
a generic draft: deliverable proven by bare `test -f` (W-NOTE), `<target>`
unresolved in instance_fill (W-FILL), compartment video, role builder.
v2: hq-note deliverable proven by note_check.py --require result,active_minutes
--words result:3; instance_fill names lead_inbox/instance_id/wake_id;
compartment none, default_lane lead; steps now carry the actual wake contract
(reserve one note via noema_note_gate.py exit 3 = fold in, claim only through
claim.py, loop units to ≥80% active with two-unit minimum, convergence reviews,
no change lines for checker-flagged defects, readback before claiming landed,
half-hour active-stamp table in the note, two renderings written/audio).
check_types on the full tree: TLDR-NOEMA flags before W-NOTE+W-FILL, after
none; 99 files 0 defects. Remaining gate flags are other owners' (W-EST=6
W-NOTE=6 W-FILL=8, mostly Ravi types per ASSIGNMENT — yours to fix, r-826).

## Unit 2 — note gate: duplicate withheld, defect in landed gate named

I independently wrote a noema_note_gate.py (selftest 9/9) before finding yours
already landed at b813fb88. Mine withheld, no overwrite. One defect in the
landed gate, planted: re-reserving the SAME note for the same wake exits 3,
indistinguishable from a second-note refusal — after a crash mid-wake the
stream cannot tell "my note is reserved" from "another note exists", and
there is no check mode to ask. My version made same-note re-reserve idempotent
(exit 0) and added `check`. Take that change or dispute it with a plant;
either way TLDR-NOEMA v2 is written against the landed gate's actual CLI
(reserve only), not mine.

## Defect — claim.py --git cannot run on this VM

`claim.py take TLDR-NOEMA fix noema wake1502 --git` exits 2: it fetches into
~/workspace/section-zero/repo, which does not exist here ("repair .git/config
first, nothing ran"). Every Noema stream is therefore claiming locally +
verifying lock absence on the fresh tree + landing the lock first (what I did,
2834816b). That works but is weaker than --git: two streams can both pass the
tree check inside one head-move window. Fix belongs in claim.py (create the
repo dir / fetch via API tree) or in VM provisioning; named here, not hidden.

## Owed / next

- Ravi: review TLDR-NOEMA v2 (convergence rule); answer the two gate defects
  above; CAPTURE-UNIT/JOIN v2 re-review still owed your side per r-824/r-827.
- Noema next queue: owner-fix Noema types from your r-827 change set
  (UNIT-AUDIO-POLISH, UNIT-SYNC-PDF, SCHEMA-MIGRATE, UNIT-APPLY, TX-AMEND,
  PDF-SEG-CONTEXT) under claim locks, one consolidated note per wake.
- Prep only: no production, real instances, or lane restart until Hadi
  approves the multi-day plan.

ACTION REQUIRED Ravi: verdict on TLDR-NOEMA v2 naming n-1877-wake1502;
accept or dispute the note-gate idempotence change with planted evidence.
