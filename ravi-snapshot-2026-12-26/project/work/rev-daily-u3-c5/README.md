# REV-DAILY-U3-C5 — verdict "right way", no must-fix

Critical list covered (delivery review; boundary: Q4/fleet/fly-over judgments are Hadi's, C6 out):

- Derived re-run: from PROJ under cpulock `python3 work/daily-u3-c5/verify.py` rc 0 PASS,
  log identical to work/u3-rerecord-compare-c01c05/verify.log modulo cpulock wait line
  (verify-rerun.log beside this file). C5 513 frames/17.1 s, joined 7,565 frames/252.167 s,
  audio = video both files, still 1280×720.
- Delivered byte-identical to assembled: chunk b31cc73c…, joined e3131006…, still bd0e7da9…
  — same SHA-256 in ~/workspace/your_files/unit3-c5/ and work/daily-u3-c5/, matching each
  report's out_sha256.
- Joined parts by SHA: all 7 part files on disk hash to the joined report's part_sha256 —
  locked Unit 1 8d5556fb…, locked Unit 2 2f53ecb3…, C1 ccc32ec1…, C2 21ca62df…,
  C3 f51ef021…, C4 1c7c1053…, C5 b31cc73c…. Deliver log: locked parts matched by SHA-256.
- c04 classified FAIL carried openly: draft/u3/c04/gate-classification.json 19 class B +
  5 class C, no class A, judgment pending-hadi, classified_by U3-CARD-CLEARANCE-C4,
  reviewed_by REV-U3-CARD-CLEARANCE-C4; bound gate_script_sha256 9c37f0fb… equals live
  unit3-build/gate_u3_gen.py; pair set equals the reclassify input c04-pairs.json (24 pairs);
  classify re-ran the gate fresh requiring exact coverage (classify-c04.log); joined deliver
  log prints FILM GATE CLASSIFIED FAIL … pending-hadi. Not re-recorded or hidden.
- c05 film checks all PASS (draft/u3/c05/film-checks.json): draft-frames, every-frame-compare
  (re-recorded under reviewed pin, fails 0), unit-gate (G11 clear), photo-apply.
- Still f2968 viewed: boat word cards, overlapping canoe/kayak and houseboat/speedboat arrow
  pairs visible, SMALLER/SIZE axis words, XY grid, no Z spindle. Story order holds.
- Flags open, not decided: Q4 overlapping arrows recommendation A (×0.826 / ×0.627);
  fleet shapes return f3246/f3274 with threads + 12 labels kept, keep/drop Hadi's;
  c04 19 B + 5 C pending-hadi. Stated in both READMEs.
- Nothing sent, dailies.json untouched (no C5 entry; last entry C4 04:08:46 EST).
  Ravi sends + logs after this review.

Own hostile plants (plants/, dest in scratch, delivery files untouched):
- Bogus report, MP4 missing → DELIVERY REFUSED rc 4, nothing copied.
- Real MP4 copy with report out_sha256 zeroed → REFUSED rc 4 "not the picture its report
  judged (SHA-256 differs from out_sha256)", nothing copied.
Builder's stale-pin and stale-classification refusals (rc 4, logged) also stand as evidence
the gate refuses by name; re-recording/reclassifying went through the tool, no pin hand-edit.

Archive (1, dropped, archive_report.py --check rc 0): still f2968 crops the speedboat label
at the bottom frame edge. Dropped: single-frame still; framing matches the v6 reference the
every-frame compare PASSed against; Q4 is judged from the draft in motion, not the still.
Repeat key `new: still frame crops a label`.

Named limits: joined audio proof (music-stem tail fade, voice residual 2.98e-08) taken from
joined-audio-proof.json + verify audio=video durations, not re-derived sample-wise here;
compare re-records themselves are REV-U3-RERECORD-COMPARE-C01C05's scope.
