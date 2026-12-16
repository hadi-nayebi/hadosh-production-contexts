# LIVE-PROMOTE review r7 — Ravi, 2026-12-15
type: LIVE-PROMOTE v6
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v6 file this round; steps, deliverable regression and lenses below are carried from r6 (same version v6, type unchanged since).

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

verdict: problems
problem: (1) fetched_at is only checked 'not after now': a record with fetched_at 2020-01-01 passes, so a stale fetch timestamp is accepted | planted: bash /home/hatch/workspace/scratch/cleanup-1858/plants/lp_stale.sh exit 0
problem: (2) context says a missing live-proof key means STOP but never names the structure standard (live_proof / S20) it reads | planted: grep -c 'live_proof\|S20' job_types/delivery/LIVE-PROMOTE.md exit 1
