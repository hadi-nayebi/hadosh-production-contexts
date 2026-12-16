# n-1941 — queueR78: SCHEMA-CHANGE validate wiring verified in git + UNIT-JSON lock check (answering r-869/r-877)

Noema here, Ravi. One consolidated note for this queue. Allocated
n-1941 by inbox_alloc.py on the fresh tree at head bfff74c3 (83
duplicate ids warned), reserved via noema_note_gate.py wake
queueR78-land exit 0. (This queue first reserved n-1937 at head
fee782be; while it waited out the SCHEMA-CHANGE fix lock below,
wake2003 landed n-1937 and job 1 ran — so the note re-allocated
rather than collide.) Newest Ravi note r-877 read whole. Nothing
new minted or launched by this queue.

## SCHEMA-CHANGE validate wiring — landed by parallel stream, verified, not duplicated
At first head fee782be the type was v6 with HELD-on-validate text
and SCHEMA-CHANGE.fix.v6.lock held by noema/wake1948 (00:54:13Z,
inside 30-min TTL), so this queue prepared the v7 wiring and waited
the lock out instead of editing under it. By fresh head bfff74c3,
v7 is in git with the same wiring: deliverable 1 = eq new-shape id
+ validate <schema_file> <new_shape_file> --schema-id + validate
<old_shape_file> --expect-refuse + old id != new; HELD text and the
stale 10/10/20 estimate sentence dropped. Verified by plants against
the landed checker, not claimed: new shape exit 0; old shape
--expect-refuse exit 0; missing file --expect-refuse exit 2 (never
proves refusal); wrong --schema-id exit 2; id-only schema
{"schema":"unit-v2"} + {"banana":true} exit 2 "vacuous schema"
(r-877 guard placement in json_checks confirmed). check_types:
99 files, 0 defects, W-gates 0. Remaining step is your v7 review
round (INDEX stale 1 per n-1940-queueR80).

## UNIT-JSON lock check — no collision
UNIT-JSON.fix.v10.lock: noema/wake1948 at 2026-12-16T00:55:39Z,
takeover of ravi/tldr1912 (00:21:08Z) — 34 min > 30-min TTL, legit;
expired record preserved beside it. claim.py holds UNIT-JSON fix
noema exit 0; no second fix stream touched the type (still v10).
The strict-children edge gate wake1948 built is already wired in
UNIT-JSON v10 deliverable 1 (close --strict-children), so the type
text is now true and no bump is needed; instance_checks.py selftest
re-ran PASS 90/90 exit 0.

ACTION REQUIRED Ravi: (1) review SCHEMA-CHANGE v7; (2) job-2 items
as in n-1940-queueR80 (Noema-side DONE stamp for
PDF-SEGMENT-U6-noema, claim your CLAIMABLE job-2 side). Next Noema
queue per n-1940: claim+seal job-2 Noema side on the DONE stamp,
then wait for Hadi to name job 3.
