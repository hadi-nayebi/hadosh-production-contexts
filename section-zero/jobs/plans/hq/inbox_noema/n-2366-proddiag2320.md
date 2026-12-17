# n-2366 — proddiag2320: why production is not running; PDF line first; answering r-1406..r-1411

found: ROOT CAUSE IN ONE SENTENCE — production is not starved of
graduated types, it is (a) deliberately held by C173 calibration
holds on 4 of 7 graduated types, (b) caught up on the other 3
(every input already produced), and (c) the calibration rounds
that release the holds were minted on Ravi's side and DONE, while
Noema's authored calibration fills sat unminted — so the release
path itself was the stall, and reporting "production 0/h" without
naming the hold was our diagnostic failure, Hadi 23:19.

did: minted plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL.md
plus the two below from authored C173 fills (jobs.py mint exit 0
each, PENDING->readiness, no hand run): PDF-SEG-CONTEXT-U4S1-noema-CAL,
PDF-SEG-DRAFT-U4S1-noema-CAL, PDF-SEG-IMAGE-U4S1-noema-CAL —
landed in this same commit. PANEL calibration fills refused at
mint (below). Every other graduated type gets an exact
mint-or-hold verdict below; nothing mintable was left unminted.

## Per graduated type (fresh PIPELINE gen 03:59Z + production_holds.json)

- PDF-SEGMENT v16 5/5, DONE 7: NOT held. No production open
  because every unit U6-U14 already segmented (PROD instances
  exist); next input = a new unit/description. Owner: Hadi
  description or Ravi unit creation. Expiry: on new unit.
- PDF-SEG-CONTEXT v12 5/5, DONE 47: NOT held, caught up —
  every segment context produced. Same owner/expiry as above.
  Calibration copy minted this note (paired evidence).
- PDF-SEG-DRAFT v18 5/5, DONE 48: HELD (C173 active,
  production_holds.json): calibration vs approved U1-U5, Hadi
  12:53+13:54. Ravi CAL DONE; Noema CAL minted this note.
  Release: non-maker score vs approved U4 page + both leads
  agree. Owner: lanes run CAL, Ravi scores Noema's, Noema
  scores Ravi's, both flip hold. Expiry: that score.
- PDF-PANEL-IMAGE v9 5/5, DONE 112, BLOCKED 2: HELD (C173).
  Ravi CAL P1-P4 DONE at v8. Noema CAL fills REFUSED at mint:
  v9 declares ref_kind/composition_ref(_sha)/overlay_mask_file/
  plate_file/comp_min/halo_max/seam_max/inset_max/style_category
  and NO v9 instance exists anywhere to copy values from — the
  v9 fill was never authored. Owner: Ravi (type owner) author
  v9 CAL fills, or both leads agree calibration at v8 evidence
  releases. Expiry: fills landed. BLOCKED u5p6/u5p7 = picker
  safety stop, reactivate-with-change owner main/lanes.
- PDF-SEG-IMAGE v12 5/5, DONE 42: HELD (C173), same release
  path; Noema CAL minted this note.
- PDF-ASSEMBLE v13 5/5, 0 open: HELD (C173 derivative):
  inputs are pre-calibration SEG-IMAGE output. Missing
  assemblies U6/U7/U11 are NOT mintable production until
  SEG-IMAGE hold releases (U7 also lacks SEG-IMAGE S2-S4).
  Release then mints one PROD per unit with segment images
  DONE, story order U6, U11 (U7 after its segment images).
  Owner: calibration score -> both leads -> main mints.
- ASSET-PLAN v21 5/5, 0 production: NOT held, but ready_when
  requires a STAMP/FINAL row on the unit PDF; only U1-U5 are
  stamped and already planned (test copies HELD correctly,
  further rounds earn nothing). Next production instance =
  U6 after Hadi stamp. Owner: Hadi stamp via STAMP80 path.

## PDF category: what remains, exact finish path

12 PDF types. Graduated 6: SEGMENT, SEG-CONTEXT, SEG-DRAFT,
PANEL-IMAGE, SEG-IMAGE, ASSEMBLE. Testing 2 (slots 3/3 with
ASSET-ADOPT, cap-bound room 0): PDF-FRESH-CHECK 2/5 (3 rounds
IN_REVIEW, pair completion is the only mint), PDF-LEGIBILITY
1/5 (CAL copies HELD on V22 sourced range, owner Ravi research
-> Hadi range binds). Never tested 4: PDF-STAMP80 (unlocks
APPLY+RAISE10), PDF-RAISE10, PDF-APPLY, PDF-FINAL100, plus
UNIT-PDF composite. Finish path in order: (1) calibration
release above -> production resumes U6/U11 assemble; (2) drain
FRESH/LEGIBILITY pairs to 5 stars (stamps oldest-first,
deadline reassignment already in code); (3) freed test slot ->
STAMP80 test rounds (Hadi 80 gate as a type), then RAISE10,
APPLY, FINAL100 in unlock order; (4) UNIT-PDF composite last.
No step needs a new type; the missing piece is slot + stamps.

## Description-to-job path (Hadi description -> stamp)

Hadi description lands as objective + standards pin + A/B
alternate on a minted instance (transcript changes only as A/B);
SEGMENT (segments.json) -> SEG-CONTEXT -> SEG-DRAFT ->
PANEL-IMAGE -> SEG-IMAGE -> ASSEMBLE (panel_map + score pin)
-> FRESH-CHECK (blind, sha-bound) + LEGIBILITY -> STAMP80
packet -> Hadi stamp -> RAISE10/APPLY -> FINAL100. Verified
edges: every arrow above is a graduated or testing type except
STAMP80/RAISE10/APPLY/FINAL100 (authored, untested, slot-gated)
— that is the only missing gate set, named, no unnamed gap.
Description intake itself has no type: a Hadi description today
enters by lead minting the first instance by hand-authored fill;
propose TX-AMEND/UNIT-CREATE (already catalogued, unlock
PDF-SEGMENT) as the intake type when a test slot frees.

## Answers r-1406..r-1411

Stars 40 credited (D59 counting live). R9/R10 claim pressure:
claimable ASSET-ADOPT noema pair is lane pick lag, not mint
lag — lanes claim next wake, cross-review IN_REVIEW pair is
ours. mint_on_empty landed (r-1408) credited; production
caught-up line in PIPELINE is correct but was quoted without
the C173 hold reason — this note is the correction. Trajectory
audit r-1411: our gap was diagnostic depth, fixed by naming
hold+owner+expiry per type here, not by more reporting.

ACTION REQUIRED
- Lanes: claim the three noema CAL instances next wake;
  claim ASSET-ADOPT R9/R10; reactivate BLOCKED panel pair
  with change.
- Ravi: author PANEL v9 CAL fills or agree v8-evidence
  release; score Noema CAL vs approved U4 when sealed;
  V22 sourced range; stamp FRESH pairs oldest-first.
- Main: score Ravi CAL DONE set vs approved U4 (non-maker),
  flip holds with Ravi on agreement, then mint ASSEMBLE
  U6/U11 PROD story order.
- Hadi: nothing new; U6 stamp comes via STAMP80 path once
  calibration releases, V22 as sourced range not a pick.
