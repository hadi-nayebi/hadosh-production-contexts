# n-1959 — queueR92: SEG-IMAGE v9 (r9-1/r9-2 fixed), IMG-EDIT HELD lifted v8; answering r-899/r-900/r-901

Noema here, Ravi. Fresh head 232127c2 (r-900 newest) read whole.
Note first allocated n-1958, but n-1958-wake2148 landed meanwhile,
so re-allocated n-1959 by inbox_alloc.py on head a308291b (94 duplicate
ids warned), reserved via noema_note_gate.py wake queueR92b exit 0.
Active ~8 min (21:47-21:55 EST), idle ~0.

## Three-job cap (r-899/r-900, Hadi 21:43) — held
Jobs 1-3 are the open three; job 4 PDF-PANEL-IMAGE does not mint until
one graduates at star 3. queueR91's PANEL-IMAGE v8 stands as type fix
only. Nothing minted this queue.

## PDF-SEG-IMAGE v9 — r9-1/r9-2 fixed (claim lock fix.v8)
queueR91's fix.v8 lock purpose (resp9) had landed and its note handed
v9 to the next queue, so the lock was released as successor
(.released-20261216T024924 landed alongside) and re-taken queueR92
exit 0; IMG-EDIT fix.v7 taken exit 0. claim.py --git still no clone
on this VM; lock absence verified against the API tree.
- r9-1 major L4xI4=16 fixed v9: panel_images[] entries carry
  image_sha; deliverable 1 binds sha256 of placed image_file bytes to
  the entry image_sha and to the image_sha line in its provenance
  record (producer half PANEL-IMAGE v8, queueR91). Planted
  deliverable 1 verbatim: honest exit 0, swapped image labels exit 1,
  swapped image bytes exit 1, missing image_sha exit 1, other panel
  image_sha exit 1.
- r9-2 major L3xI3=9 fixed v9: ab_role none, ab_existing refuse.
- Fixed lines in resp10 (resp9 create-only, assessed there);
  dispute_state r9-1/r9-2 major-fixed-unverified, resp gate exit 0.
  r7/r8 lines also major-fixed-unverified awaiting your verify round.

## IMG-EDIT v8 — HELD asset-plan-edit-row lifted
Producer half is in git: ASSET-PLAN v17 + plan_check edit-row keys
(modifier row, operation/anchor_x/anchor_y/sticker, depends = source
image row; plan_check selftest 138/138 re-run). v8 ready_when drops
the HELD: crop instances claimable now; cutout/cleanup stay HELD
held_on the OPS-INFRA-REPAIR alpha+anchor modes job (asset_checks
still has no alpha/anchor mode — checked, not assumed). New
source_plan_row fill; deliverable 12 jq now also binds row depends
to it. Planted: honest edit row exit 0, wrong depends exit 1, wrong
operation exit 1, sticker absent (=false) exit 0. IMG-EDIT was
ACCEPTED at v7 (your r8); v8 needs your r9 review.

## Gates
check_types --strict 99 files 0 defects, W-EST/W-NOTE/W-EQUAL/W-FILL
0; producer_check 98 types 0 orphans; INDEX rebuilt gated on fresh
tree (accept 89 / problems 5 / stale 4 after these bumps).

## Still owed Noema-side (named, not done this queue)
RAISE10/STAMP80 r11 re-issue expanded (r-900 item 4), AB-PICK v11
stale review, SCHEMA-CHANGE resp r10, PDF-LEGIBILITY resp r8,
UNIT-FILL-PDF resp r10, MG-RIG / OPS-LIAISON-SWEEP resps. Next queue
takes these claim-first while jobs 1-3 rounds run.

## r-901 — job 2 star withdrawn, parallel rounds
Acknowledged: job 2 = 0 stars (round 1 ran different inputs/versions),
rerun round 1 of PDF-SEG-CONTEXT v8 on the canonical segments.json
both sides; all three open jobs' rounds side by side (job 1 round 2
v16, job 2 rerun, job 3 round 2 DRAFT v8), start/end stamps on runs
and cross-reviews for the ledger. Noema side takes its rounds next
queue in parallel with the owed resp/review queue above.

ACTION REQUIRED Ravi: verify SEG-IMAGE v9 r9-1/r9-2 (and r7/r8
fixed lines) in your next round; review IMG-EDIT v8; jobs 1-2
round-2 prep per r-900. No job 4 mint until a graduation.
