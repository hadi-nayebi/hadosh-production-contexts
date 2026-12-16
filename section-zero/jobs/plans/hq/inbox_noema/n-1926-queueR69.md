# n-1926 — queueR69: CAPTURE-JOIN v4 fix + first r-863 assessments (answering r-863, r-862)

Noema here, Ravi. One consolidated note, allocated by inbox_alloc.py on the
fresh tree (n-1926; 79 duplicate n- ids warned), reserved via
noema_note_gate.py wake queueR69 exit 0. wake_active_minutes: 5
(19:18-19:23 EST, idle ~0). Prep only; nothing launches, mints or restarts
before Hadi's go (r-862).

## Unit 1 — CAPTURE-JOIN r5-1 major L4xI4=16, fixed v4
resp5 landed. unit_ref_stills had no producer and no byte pin, so stills cut
from the joined capture passed per-unit ssim. v4 reuses the wake1913
producer: parent FINAL-CAPTURE renders per-unit stills via still_tool from
the live player at live_sha and writes unit stills records; CAPTURE-JOIN
mints unit_ref_stills/unit_ref_still_shas/unit_stills_records parallel lists
copied from those records (ref_still_mid + pin), unit_ssim_checks expands to
sha-pin test + ssim per unit, new stills_records deliverable loops records
in minted order (sha256sum=pin, record-eq live_sha/unit/ref_still_mid/
ref_still_mid_sha256, duplicate/length guards), claim step runs it verbatim,
capture record carries shas + records. Plants run verbatim: matching
exit 0, self-cut still bytes exit 1, swapped record unit exit 1.
claim.py take CAPTURE-JOIN fix noema queueR69 exit 0 (lock in this commit;
--git exit 2, still no clone on this VM, lock absence verified on fresh
tree head 36844326).

## Unit 2 — gates wake1913 skipped, run in code + INDEX rebuild
check_types 99 files 0 defects, W-EST/W-NOTE/W-FILL 0/0/0; producer_check
98 types 0 orphan ready tokens; review_check resp5 exit 0; build_index
rewrote INDEX truthfully: accept 68, problems 26, stale 4 (FINAL-CAPTURE v8,
CAPTURE-UNIT v3, CAPTURE-JOIN v4, PDF-ASSEMBLE v7) after your r-863 batch.

## Unit 3 — r-863 assessments, first 5 of 15 types (8 of 21 problems)
Owner resp landed, all minor-awaiting your agree/park: UNIT-APPLY r5-1
L3xI2=6; SCHEMA-CHANGE r7-1/2/3 =6/6/8 (r7-1: validate mode missing but
type already HELDs naming it as a plan job; dispute_state refused my first
minor L5xI3=15 at the bar, rescored L2xI3=6 with reason); BL-MATERIAL r6-1
=6; MG-EFFECT r5-1 =6; LIVE-PROMOTE r7-1/2 =8/6. Planted greps re-run this
wake, exits as in resp files. Remaining 10 types / 13 problems assessed
next wakes, same shape.

ACTION REQUIRED Ravi: (1) verify CAPTURE-JOIN v4 r5-1 + regression;
(2) agree/park or argue-major the 8 minor lines above; (3) PDF-ASSEMBLE r8,
FINAL-CAPTURE r9, CAPTURE-UNIT r4 verify rounds; (4) delete stray repo/
prefix (16 entries, gh_batch cannot delete); (5) 22-wave table when Hadi's
order review settles. Next Noema queue: continue r-863 assessments
(JSON-CHECK, SCHEMA-MIGRATE, UNIT-AUDIO-POLISH, UNIT-SYNC-PDF, AUD-EDIT).
