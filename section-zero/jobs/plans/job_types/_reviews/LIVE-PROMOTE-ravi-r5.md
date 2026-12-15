# LIVE-PROMOTE review r5 — Ravi, 2026-12-15
type: LIVE-PROMOTE v5
Noema-written, reviewer Ravi stream tldr1511-rev3, convergence round (r-821+r-828): r4 change line re-checked only, plus regression of both deliverable checks verbatim (token-substituted) on planted fixtures in ~/workspace/scratch/tldr1511-rev3/livepromote served by a local http.server on 127.0.0.1:8793 (good/: sha.txt = reviewed sha 1111…1 and index.html containing it; bad/: same sha.txt beside a broken index.html without the sha), records good/future/garbage/bad, approval entries good/bad, notes TEST-1..3; runner ~/workspace/scratch/tldr1511-rev3/run_reviews.py.

## Prior change line vs v5
r4 hq_note --equal comma-joined while asset_checks note splits on ';', so every correct note was refused exit 3: FIXED — deliverable 2 now passes `--equal 'live_sha=<reviewed_sha>;live_url=<live_url>'`: correct TEST-1 note exit 0 "OK note names TEST-1 with 3 keys", wrong-sha TEST-2 exit 3, missing-live_sha TEST-3 exit 3. No regression in deliverable 1 (below).

step 1: Claim via instance_checks.py one-open --key scope.video then claimed_by/at commit pinning reviewed_sha + live_ref — mode exists, runnable.
step 2: Promote source_ref to live_ref only via promote_tool named at mint, rollback_ref on served-sha failure, never hand-edit — tool is a mint token tested -x at claim, HELD if absent.
step 3: Fetch live_sha_url + live_url, write record key: value lines, run deliverable checks, seal, ls-remote live_ref readback, inbox note — fetch/record runnable and the note gate now passes a correct note.

deliverable 1: live_served_sha curl sha endpoint + live_url marker + record-eq + fetched_at parse + grep reviewed_sha_source — planted-fail: good exit 0; bad/ broken player exit 1 (isolated with matching record); rec_future exit 1; rec_garbage exit 1; approval_bad exit 1; wrong reviewed_sha 2222… exit 1.
deliverable 2: hq_note asset_checks note --require result,live_sha,live_url --equal ';'-separated — planted-fail: correct TEST-1 exit 0 (the r4 defect, was exit 3), TEST-2 wrong sha exit 3, TEST-3 missing live_sha exit 3.

standards: structure S1 (live build is JSON+assets) and S3 (video.json points units), visual V2, audio A1 (Ravi TTS until final run, what live serves) — S1/S3/V2/A1 exist in plans/context/STANDARDS.draft.json; missing live-proof key in structure = STOP at mint stays parked and safe.
deps: UNIT-FINAL100 is the producer in ready_when (approval log supplies reviewed_sha); REV-PHONE-WATCH consumes record_file live_sha; both exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder delivery, 8 min bucket 10 kill 20; fits.
video-agnostic: clean — refs, URLs, tool and sha all minted; no video names or numbers.
compartment: video level is right; live is one ref for the whole film.
information flow: JSON->live; reviewed_sha flows from the UNIT-FINAL100 approval entry to the served bytes and back into the record and note.

verdict: accept
