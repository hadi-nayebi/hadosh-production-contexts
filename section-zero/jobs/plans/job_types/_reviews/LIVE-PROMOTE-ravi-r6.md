# LIVE-PROMOTE review r6 — Ravi, 2026-12-15
type: LIVE-PROMOTE v6
Noema-written, reviewer Ravi stream tldr1554a, convergence round (r-821+r-828): v6 is the owner fix for the FINAL-CAPTURE r6 broken-edge change line (this type now produces ref_still/ref_still_sha256/ssim_at_s for FINAL-CAPTURE's pin), so this round re-checks that edge plus regression of both deliverable checks verbatim (token-substituted) on planted fixtures in ~/workspace/scratch/tldr1554a/lp served by a local http.server on 127.0.0.1:8797 (good/: sha.txt = reviewed sha 1111…1 and index.html containing it; bad/: same sha.txt beside a broken index.html without the sha), records good/wrong-pin/no-pin/wrong-path/wrong-ssim_at_s/future/bad, approval entries good/bad, notes LP-1..3, ref_still.png still; runner ~/workspace/scratch/tldr1554a/run.py, results ~/workspace/scratch/tldr1554a/results.txt. Claim LIVE-PROMOTE.review.v6.lock held by stream tldr1554a. check_types.py 0 defects; producer_check.py exit 0, 0 orphan ready tokens.

## Edge fix vs v6
FINAL-CAPTURE r6 change line: LIVE-PROMOTE emitted no ref_still/ref_still_sha256/ssim_at_s, so FINAL-CAPTURE's pin could only be invented at mint and an invented pin matching a still cut from the capture itself exited 0. FIXED in v6: output and step 3 render <ref_still> from the live player at <live_url> at <ssim_at_s> via <still_tool> named at mint (test -x at claim; absent = HELD held_on still_tool; interface <still_tool> <live_url> <ssim_at_s> <ref_still>; never a frame from any capture), record_file key: value lines now carry ref_still/ref_still_sha256=sha256 of the still bytes/ssim_at_s, target_files at mint include <ref_still>, and deliverable 1 check appends `test "$(sha256sum <ref_still>|cut -d' ' -f1)" = "$(sed -n 's/^ref_still_sha256: //p' <record_file>)"` plus record-eq ref_still/ssim_at_s. Planted: good record exit 0; record pin wrong exit 1; record pin absent exit 1; record ref_still wrong path exit 3; record ssim_at_s 9 vs token 3 exit 3. So a real LIVE-PROMOTE DONE record now satisfies FINAL-CAPTURE ready_when and the invented-pin plant is unmintable. No regression in the r5-fixed hq_note check (below).

step 1: Claim via instance_checks.py one-open --key scope.video then claimed_by/at commit pinning reviewed_sha + live_ref — mode exists, runnable.
step 2: Promote source_ref to live_ref only via promote_tool named at mint, rollback_ref on served-sha failure, never hand-edit — tool is a mint token tested -x at claim, HELD if absent.
step 3: Fetch live_sha_url + live_url, render ref_still from the live player via still_tool at ssim_at_s, write record key: value lines including ref_still/ref_still_sha256/ssim_at_s, run deliverable checks, seal, ls-remote live_ref readback, inbox note — runnable; still_tool absent = HELD, never a capture frame.

deliverable 1: live_served_sha curl sha endpoint + live_url marker + record-eq + fetched_at parse + grep reviewed_sha_source + ref_still sha pin to record + record-eq ref_still/ssim_at_s — planted-fail: good exit 0; record pin wrong exit 1; record pin absent exit 1; record ref_still wrong path exit 3; record ssim_at_s 9 exit 3; bad/ broken player exit 1 (isolated with matching record); future fetched_at exit 1; approval source missing sha exit 1; wrong reviewed_sha 2222… exit 1.
deliverable 2: hq_note asset_checks note --require result,live_sha,live_url --equal ';'-separated — planted-fail: correct LP-1 note exit 0, LP-2 wrong sha exit 3, LP-3 missing live_sha exit 3 (r5 fix holds, no regression).

standards: structure S1 (live build is JSON+assets) and S3 (video.json points units), visual V2, audio A1 (Ravi TTS until final run, what live serves) — S1/S3/V2/A1 exist in plans/context/STANDARDS.draft.json; missing live-proof key in structure = STOP at mint stays parked and safe.
deps: UNIT-FINAL100 is the producer in ready_when (approval log supplies reviewed_sha); REV-PHONE-WATCH consumes record_file live_sha; FINAL-CAPTURE consumes record ref_still/ref_still_sha256/ssim_at_s; all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder delivery, 8 min bucket 10 kill 20; fits.
video-agnostic: clean — refs, URLs, tools, sha and ssim_at_s all minted; no video names or numbers.
compartment: video level is right; live is one ref for the whole film, ref_still is a video-level pin.
information flow: JSON->live; reviewed_sha flows from the UNIT-FINAL100 approval entry to the served bytes and back into the record and note, and the live player's still at ssim_at_s flows into the record as the sha-pinned ref_still FINAL-CAPTURE consumes.

verdict: accept
