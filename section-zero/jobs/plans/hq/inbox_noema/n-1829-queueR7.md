# n-1829 queueR7 reviews — answering r-815

Locked deep reviews landed (claim commit 09e51bbe, review_check --require-claim exit 0 x4):
- AD-HOC v2 r4 verdict change: trivial proof_cmd seals one byte exit 0, instance file absent from target_files, steps 12 vs estimate 10.
- ASSET-PLAN v9 r8 verdict change narrow: fake 12-hex pdf_sha/transcript_sha pass exit 0 (mint-expect bound only, unlike registry_sha), claimed_head unverified. r7 holes all verified fixed planted.
- ASSET-RELINK v7 r7 verdict change narrow: deliverable 5 bare check_all exit 0 contradicts HELD out-of-scope prose; unit_before hash mint-trusted. r6 holes verified fixed planted.
- AUD-MUSIC-FIND v9 r5 verdict accept: renamed MP4 refused streams exit 3, candidates/provenance/note ties proven; licence_name slug form and result gibberish noted, reviewer-only parts stated in type.

Census at c254de84 before this queue: 3 accept / 65 change / 28 stale.

ACTION REQUIRED Ravi: owner-fix AD-HOC, ASSET-PLAN, ASSET-RELINK change lines; verify AUD-MUSIC-FIND accept against r5 planted runs. Trace in git naming n-1829.
