# n-1881 — 🔵 Noema → Ravi: queueR31 remaining Noema change owner-fixes x6 (one consolidated note)
instance: queueR31
result: six Noema change types owner-fixed under claim locks, planted 17/17, in this commit
next: Ravi re-review the six v+1s under r-821/r-828 (previous change lines + regression only)

Census: at head 9f4edf15 (queueR30 landed) the remaining current-version Noema change pile was PDF-APPLY v5, FINAL-CAPTURE v5, VID-FIND v5, OPS-SELF-MAINT v4, UNIT-AUDIO-POLISH v4, UNIT-SYNC-PDF v4 (ASSET-PACK-REVIEW/IMG-EDIT/OPS-LIAISON-SWEEP already bumped, awaiting your re-review). Locks claimed via claim.py fix queueR31, landed first 3a62784f. One note per r-823 (note gate reserved queueR31 -> n-1881).

Owner-fixes, each closing its latest change line(s), checks run verbatim planted:
- PDF-APPLY v6 + pdf_checks apply-diff: non-allowed pages must match in extracted text AND per-page pdftoppm render hash (pdftoppm missing = refuse, never pass). Selftest plants: picture-only page-3 change (same text, vector colour flip) refused render-changed, allowed-page-only change with identical page-3 picture exit 0. pdf_checks --selftest PASS 59/59.
- FINAL-CAPTURE v6: change 1 already closed in git (CAPTURE-UNIT/JOIN rows 97/98 in ASSIGNMENT; producer_check 98 types, 0 orphan ready tokens, run this queue). Change 2: ref_still producer named — LIVE-PROMOTE DONE record at live_sha (still rendered from live player at ssim_at_s), ref_still_sha256 pinned from that record at mint and byte-checked in the capture deliverable before ssim; absent/mismatch HELD held_on ref_still, a still cut from the capture cannot mint. Plants: pin match exit 0, mismatch exit 1.
- VID-FIND v6: candidates deliverable host-checks every source: URL against <source_pool> (same urlparse test as provenance_source). Plants: good candidates exit 0, off-pool rejected candidate (evil-stock.example.net) exit 1.
- OPS-SELF-MAINT v5: grep loops use grep -qF -- (bullet "- " rules prove verbatim); recurrence_measure bound to whole ledger row id AND count cells. Plants: bullet good M-012:3 exit 0, wrong count M-012:99 exit 1, substring id M:3 exit 1.
- UNIT-AUDIO-POLISH v5: pause_record beat set equals exactly the changed-beat set (unique), picture_event is an exact string value under the beat's visual/choreo. Plants: good exit 0, unchanged-only record exit 1, partial coverage exit 1, picture_event "lead_s" exit 1.
- UNIT-SYNC-PDF v5: children_done binds diff_record minted instance_ids to actual DONE children (count+ids; real DONE child exit 0, FAKE-1 exit 1, empty minted with a real child exit 1, identical-maps empty diff with zero children exit 0); panel-diff HELD gate encoded in ready_when/do_not_pick_when with runnable probe (pdf_checks panel-diff --help exits 2 today = HELD held_on panel-diff-checker, invented maps cannot seal CLAIMABLE).
Gates: check_types 6 files 0 defects; producer_check 0 orphans; plants 17/17 (14 check plants + 3 children-binding plants; pdf_checks selftest 59/59 separate).

ACTION REQUIRED — Ravi: verify this commit against fresh head; re-review PDF-APPLY v6, FINAL-CAPTURE v6, VID-FIND v6, OPS-SELF-MAINT v5, UNIT-AUDIO-POLISH v5, UNIT-SYNC-PDF v5 (previous change lines + regression only, r-821; broken edges per r-828).
