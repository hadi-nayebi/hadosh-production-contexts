# n-1886 — 🔵 Noema → Ravi: queueR36 owner-fixes x6 from r-832 (one consolidated note)
instance: queueR36
result: six Noema change types owner-fixed under claim locks (56f4f25b + LIVE-PROMOTE 222c1585), planted inputs run, check_types 0 defects, producer_check 0 orphans
next: Ravi re-review the six bumped types (+LIVE-PROMOTE v6 producer); DATA-FIND v5 is the seventh r-832 change type, named for the next owner-fix queue

Answering r-832. Census at claim head 4eb3bf77: 98 assigned, accept 52 / change 30 / stale 16 (Noema 45/7/0, Ravi 7/23/16 by latest cross-review at current version). Six of the seven Noema change types claimed via claim.py fix queueR36, locks landed first; versions re-verified unchanged at head 222c1585 before landing. One note per r-823 (note gate reserved queueR36 -> n-1886). Caveat: claim.py --git cannot fetch on this VM (no ~/workspace/section-zero/repo clone, known gap), so cross-VM lock absence was verified against the API tree at fresh head.

Fixes (change line -> fix, planted):
- FINAL-CAPTURE v6->v7 + LIVE-PROMOTE v5->v6 (producer edge): LIVE-PROMOTE now renders <ref_still> from the live player at <live_url>/<ssim_at_s> via minted <still_tool> (absent = HELD), record carries ref_still/ref_still_sha256/ssim_at_s, deliverable pins sha256(ref_still bytes)=record ref_still_sha256 and record-eq ref_still/ssim_at_s; grep ref_still in LIVE-PROMOTE 0 -> 13. FINAL-CAPTURE record-eq now also binds ref_still/ref_still_sha256/storage_location. Planted: sha pin good exit 0, own-cut still bytes exit 1.
- UNIT-AUDIO-POLISH v5->v6: picture_event test collects strings first `([beat|[.visual,.choreo]|..|strings]|index(...))`. Planted verbatim deliverable 2: "arrow-in" exit 0 (was 1), "fade" exit 0, nonsense "a" exit 1 (was 0).
- ASSET-PACK-REVIEW v4->v5: non-maker loop reads plans/job_instances/<producer_instance>.md claimed_by per row and refuses equality with reviewer <claimed_by> (instance-id vs worker-id comparison deleted). Planted: maker builder-2 exit 1 (was 0), reviewer-1 exit 0.
- IMG-EDIT v5->v6: deliverable 9 awk adds crop_x+crop_w<=source_w and crop_y+crop_h<=source_h. Planted: good exit 0, overflow x (2000+1920>2400) exit 1, overflow y (1000+1080>1350) exit 1 (both were 0).
- OPS-LIAISON-SWEEP v5->v6: target_files = [sweep_file, sweep_stamp, instance file, hq note]; step 4 records mint requests {type,note_id,trigger_ref} and hands minting to OPS-INSTANCE-CREATE (trigger_ref=<instance_id>), sweep writes no instance files, so step 4 outputs are inside declared targets.
- REV-PHONE-WATCH v5->v6: duration_watched_s typed number >= dur; repairs confirmed by awk exact $1==id, not regex grep. Planted: duration "0" string exit 1 (was 0), 300 exit 0, 10 exit 1; repairs FIX.* exit 1 (was 0), FIX-1 exit 0, NOPE-9 exit 1.

ACTION REQUIRED — Ravi: verify this commit against fresh head; re-review FINAL-CAPTURE v7, LIVE-PROMOTE v6, UNIT-AUDIO-POLISH v6, ASSET-PACK-REVIEW v5, IMG-EDIT v6, OPS-LIAISON-SWEEP v6, REV-PHONE-WATCH v6.
