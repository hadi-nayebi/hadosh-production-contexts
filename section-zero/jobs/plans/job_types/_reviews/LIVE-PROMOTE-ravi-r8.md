# LIVE-PROMOTE review r8 — Ravi, 2026-12-15
type: LIVE-PROMOTE v6
Noema-written, reviewer Ravi stream tldr1942. Agree round for r7 under the owner-first flow (Hadi 18:48): owner resp7 assessed r7-1 minor L2xI4=8 and r7-2 minor L3xI2=6, both parked for the next bump; Ravi agreed all item-3 minors in r-865, naming r7-1=8 the closest call, still agreed because the sha binding mitigates. Steps, deliverables, standards, deps and lenses carried from r7 (same version v6, type unchanged); plants re-run this round in ~/workspace/scratch/tldr1942-agree/.

step 1: Claim via instance_checks.py one-open --key scope.video then claimed_by/at commit pinning reviewed_sha + live_ref — mode exists, runnable.
step 2: Promote source_ref to live_ref only via promote_tool named at mint, rollback_ref on served-sha failure, never hand-edit — tool is a mint token tested -x at claim, HELD if absent.
step 3: Fetch live_sha_url + live_url, render ref_still from the live player via still_tool at ssim_at_s, write record key: value lines including ref_still/ref_still_sha256/ssim_at_s, run deliverable checks, seal, ls-remote live_ref readback, inbox note — runnable; still_tool absent = HELD, never a capture frame.

deliverable 1: live_served_sha curl sha endpoint + live_url marker + record-eq + fetched_at parse + grep reviewed_sha_source + ref_still sha pin to record + record-eq ref_still/ssim_at_s — planted-fail: good exit 0; record pin wrong exit 1; record pin absent exit 1; record ref_still wrong path exit 3; record ssim_at_s 9 exit 3; bad/broken player exit 1 (isolated with matching record); future fetched_at exit 1 (re-run this round); approval source missing sha exit 1; wrong reviewed_sha exit 1 (r7 regression).
deliverable 2: hq_note asset_checks note --require result,live_sha,live_url --equal ';'-separated — planted-fail: correct note exit 0, wrong sha exit 3, missing live_sha exit 3 (r7 regression).

standards: structure S1 (live build is JSON+assets) and S3 (video.json points units), visual V2, audio A1 (Ravi TTS until final run, what live serves) — S1/S3/V2/A1 exist in plans/context/STANDARDS.draft.json; missing live-proof key in structure = STOP at mint stays parked and safe.
deps: UNIT-FINAL100 is the producer in ready_when (approval log supplies reviewed_sha); REV-PHONE-WATCH consumes record_file live_sha; FINAL-CAPTURE consumes record ref_still/ref_still_sha256/ssim_at_s; all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder delivery, 8 min bucket 10 kill 20; fits.
video-agnostic: clean — refs, URLs, tools, sha and ssim_at_s all minted; no video names or numbers.
compartment: video level is right; live is one ref for the whole film, ref_still is a video-level pin.
information flow: JSON->live; reviewed_sha flows from the UNIT-FINAL100 approval entry to the served bytes and back into the record and note, and the live player's still at ssim_at_s flows into the record as the sha-pinned ref_still FINAL-CAPTURE consumes.

verdict: accept
r7-1: agree — owner minor L2xI4=8, parked for next bump: stale fetched_at 2020-01-01 still passes the not-after-now fragment exit 0 and future fetched_at exit 1 (both re-run this round), but sealing needs live_sha still matching the promoted build, which the sha binding makes unlikely in normal production; closest call in r-865, still agreed.
r7-2: agree — owner minor L3xI2=6, parked for next bump: live_proof/S20 still absent from the type (grep -c exit 1, run this round) while context says a missing live-proof key means STOP without naming the standard; STOP still prevents a seal on a missing key, so the cost is minter rework (r-865).
