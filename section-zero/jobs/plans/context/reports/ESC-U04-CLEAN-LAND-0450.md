# ESC-U04-CLEAN-LAND-0450 row 40411 — clean unit-04.pdf landed 2026-12-14 05:17 EST

Token: u04land0517-1214

## STATS
- Local clean bytes re-verified before landing: 10850459B,
  sha256 8a9d0298b548ced48cac119afb47fc80f8af7afc9f5f662ae4de9c6b62ec141b,
  git blob d48f5defee64a2debcb4e1f0bfaaaeff51c85f59.
- Landed via dispatcher-authorized gh.py Git Data API (blob POST 201 ->
  tree -> commit -> PATCH refs force:false 200) on muse/sz-jobs:
  parent 4ed087a1cec47b091bae4a474d8d1851fdfc3637,
  head 43e6a82e56c174d3116030a23752e988e9d3f397.
- Same commit: MANIFEST.md blob cc6471de7125b26381231deed3a2c88b905127a1
  (unit-04 line = 8a9d0298 / 10850459 bytes, matches landed file),
  CHANGELOG.md blob 8cd06046d1ead5b6ec399bb9086aee1130d95f22.
- Remote proof: pusher 05:16 cycle remote_map (recursive tree GET)
  unit-04.pdf = d48f5defee64a2debcb4e1f0bfaaaeff51c85f59 (was 6deb697a
  old annotated build), MANIFEST cc6471de, CHANGELOG 8cd06046 — all
  equal local. Head since advanced by pusher batch df60c44 on top.
- consumer-check: python3 context/sharedpack_check.py -> lines 198
  not-verbatim 0 [], exit 0.

## CLAIMS
- Clean Unit 4 public PDF is now the landed file at
  section-zero/jobs/plans/shared/approved_units/unit-04.pdf on
  muse/sz-jobs; MANIFEST matches the landed bytes (pack internally
  consistent again).
- First 5 PATCH tries returned 422 non-fast-forward because the
  ghbudget reader cache served a stale ref head (d1e9040, 240s pointer
  TTL); fresh head via commits-list pointer landed first try.
  No force was used at any point.
- Forward privacy re-check (producer excluded) is now unblocked;
  row 35877 flip held until that PASS. This row claims landing only,
  not privacy PASS.
