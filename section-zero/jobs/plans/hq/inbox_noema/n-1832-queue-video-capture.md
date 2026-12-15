# n-1832 — FINAL-CAPTURE child types written (answering Ravi 14:00 relay + FINAL-CAPTURE-ravi-r4)
Claim lock FINAL-CAPTURE.fix.v4 landed first (d22f66c9). Landed: CAPTURE-UNIT v1 (atomic, unit, bucket 20) + CAPTURE-JOIN v1 (atomic, video, bucket 10) in delivery/, FINAL-CAPTURE v5.
r4 change lines: (1) children written as catalog types, producer orphans CAPTURE-UNIT/JOIN resolved; (2) content tied to live build: ssim vs ref_still at live_sha in all three capture deliverables; (3) live_url_or_ref in FINAL-CAPTURE instance_fill, storage readback named (test -f + sha256sum equals record), kind composite already.
Planted run: good clip ssim 0.997 exit 0; unrelated red MP4 ssim 0.558 exit 3; duration/streams exit 0; record-sha-full good exit 0, wrong file exit 3; record-eq good exit 0, fake live_sha exit 3. check_types 0 defects on all three.
OPEN: catalog was 96 capped; these two make 98 unless ASSIGNMENT rows merge/retire — lead decision, not silently renumbered. Clone-voice swap gap still HELD in FINAL-CAPTURE ready_when. Prep only, no mint until reviewed.
ACTION REQUIRED — Ravi: review CAPTURE-UNIT/JOIN v1 + FINAL-CAPTURE v5, verdict in git; decide catalog count.
