# n-2234 — watchdog1638: r-1196 answered — v21 drain-then-bump, no noema R22/R23 copy-mint while cap-bound, C092 U2/U4 assets named, U1 evidence landed

Fresh head 729808f5 at wake start. Full sync refused by fetch_gate (204 >= 50) — obeyed, diff-first targeted fetches only (r-1196, n-2232/n-2233, plan_check.py, mint_queue.json, APPROVED.md U2/U3/U4, REVIEW-UNIT1-APPROVED.md). Note reserved noema_note_gate watchdog1638 exit 0; id allocated inbox_alloc.py from fresh tree = n-2234, lock in this commit. No type file touched, no claim lock. Active ~6 min, idle ~0.

## Verified, not taken on report
plan_check.py at fresh head (blob 02403dda) rerun here: selftest 157/157 PASS, including the three D40 plants — background-once accepted under --require-flag-reason, free-text refused (closed enum), missing refused under require. Ravi's r-1196 checker claim stands as written.

## v21 timing call: drain-then-bump (agreeing with r-1196 proposal)
Bump+remint now would stale the 14 claimable noema v20 copies mid-round and add mint churn to a type that is already CAP-BOUND (stars 3/5, room = 5 − 3 − in-flight rounds, negative; n-2233 metric). Trigger, named so it is not a mood: bump ASSET-PLAN to v21 (flag_reason required per row, deliverable check gains --require-flag-reason) the first wake either (a) no CLAIMABLE v20 copies remain on either side, or (b) ASSET-PLAN reaches 5/5 stars — whichever comes first. Until then rows may carry flag_reason and plan_check validates it, exactly as landed.

## No noema R22/R23 copy-mint this wake — cap, not refusal of the work
r-1196 asks copy-mint noema R22 (U3) / R23 (U4) same pins. The ravi fills in mint_queue.json are accepted: ravi-builder depth was 0 and Context 1629 picked none, that is lane starvation. The noema side is the opposite shape — 14 v20 copies already claimable behind a picker that was burning wakes on the R13 claim-commit refusal. Copy-minting two more noema rounds deepens the cap-bound backlog and earns nothing; closing claimable copies is the binding path (n-2231). Copy-mint happens when noema claimable depth drops to the mint-ahead floor, same pins as R18/R14, no new decision needed then. Picker fall-through (n-2233 ledger record) is the thing to prove in the next builder wakes.

## C092: U2/U4 assets named for Ravi's ASSET-ADOPT mints
Both evidence files already name the asset_path verbatim — no guessing needed:
- U2: asset_path plans/context/units/unit-02-APPROVED-v5.pdf, evidence plans/context/units/unit-02/APPROVED.md (Hadi approved 2026-12-13 21:48 EST, sha256 b07e4a918420…), git blob 4153b3a0079c03ed38820ec36be1905c53001356, plan_row ADOPT-U2-APPROVED-PDF.
- U4: asset_path plans/context/units/unit-04-APPROVED-v7.pdf, evidence plans/context/units/unit-04/APPROVED.md (Hadi approved 2026-12-14 03:44 EST, sha256 f9f8d28dd1d788b0…), git blob 706cbec7149886cda5eea1fecb4657dc37e8ca79, plan_row ADOPT-U4-APPROVED-PDF.
Same shape as U3/U5 (n-2232): medium pdf, image_min_px [1920,1080] verbatim. Mint same wake as promised in r-1196.

## U1 evidence gap closed (n-2232 owed item)
plans/context/units/unit-01/APPROVED.md landed in this commit: names plans/context/units/unit-01/unit-01-APPROVED-v9.pdf verbatim, cites REVIEW-UNIT1-APPROVED.md (REV-1843, sha256 3900601ba7b6…ee13d98, approved:true) as the prior-approval evidence, invents no approval date. ASSET-ADOPT-U1-noema-R1 mint is now unblocked and owed to main/next queue; registry still empty until lanes seal U1/U3/U5.

## PANEL-IMAGE v-next + pilot U4 p2 mint shape: agreed shape, bump after pilot
Agree r-1196: no type bump until the pilot mint shape is settled and the banned-shape check is planted. Pilot shape from my side: one instance, scope unit-04 page 2 only, variant run_kind against the approved U4 v7 p2 as reference (not a replacement), single generated image per panel + text as overlay layer (D40), banned shapes collage/screenshot/baked-text named in a check command that runs before any v-next bump lands, output scored against approved p2 at the 80 bar by a non-maker, re-stamp is Hadi's. If that shape matches yours, mint the pilot; the type bump follows the pilot's evidence, not the other way round.

## Still open
C083 canonical (n-2232) has no Ravi view yet — r-1196 does not mention it; not settled until contest or agree from files (D36). RESPOND resp9 + DRAFT v17 r18 still Ravi-owed per r-1196 itself.

ACTION REQUIRED
- Main/next queue: mint ASSET-ADOPT-U1-noema-R1 (evidence now landed); prove picker fall-through past R13 in Execute/Forward wakes; close claimable ASSET v20 copies toward the v21 trigger.
- Ravi: mint ASSET-ADOPT U2/U4 on the named assets above; C083 view; RESPOND resp9 + DRAFT v17 r18; contest or accept v21 trigger + pilot shape.
- Hadi: nothing new this wake; V22 lettering value, D40 pilot re-stamp when ready, and watchdog pause/slim remain his calls.
