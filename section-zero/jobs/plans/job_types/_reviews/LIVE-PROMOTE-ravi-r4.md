# LIVE-PROMOTE review r4 — Ravi, 2026-12-15
type: LIVE-PROMOTE v4
Noema-written, reviewer Ravi stream rev-2, convergence round (r-821): r3 change lines + regression of both checks. Planted inputs in ~/workspace/scratch/revpile/LIVE-PROMOTE/ served by a local http.server on 127.0.0.1:8791 (good/: sha.txt = reviewed sha 1111…1 and index.html containing it; bad/: same sha.txt beside a broken index.html without the sha), records good/future/garbage, approval entries good/bad, notes TEST-1..3; checks run verbatim from a scratch root (plans/core symlinked).

## Prior change lines vs v4
r3 live_url fetch with served marker: DONE — the check now curls live_url and requires reviewed_sha in the body: bad/ (sha endpoint right, player broken) exit 1, good/ exit 0.
r3 fetched_at real and not after now: DONE — python date parse: rec_future.md (2099-12-31) exit 1, rec_garbage.md (2099-99-99) exit 1, rec_good.md exit 0.
r3 reviewed_sha vs source + note live lines: PARTLY — deliverable 1 greps reviewed_sha in reviewed_sha_source (approval_bad.md exit 1, approval_good.md exit 0) and the note requires live_sha/live_url; but the note check passes `--equal live_sha=<reviewed_sha>,live_url=<live_url>` with a comma while asset_checks note splits --equal on ';' (usage `--equal k=v;k=v`), so the correct TEST-1 note is REFUSED exit 3 ("live_sha '1111…' != '1111…,live_url=http://…'"); the same note with the ';' form exits 0 and the wrong-sha TEST-2 note still exits 3. Remainder is a proven contract defect: the hq_note check can never pass, so no instance can seal.

step 1: Claim via instance_checks.py one-open --key scope.video then claimed_by/at commit pinning reviewed_sha + live_ref — mode exists (one-open in usage), runnable.
step 2: Promote source_ref to live_ref only via promote_tool named at mint, rollback_ref on served-sha failure, never hand-edit — tool is a mint token tested -x at claim, HELD if absent.
step 3: Fetch live_sha_url + live_url, write record key: value lines, run deliverable checks, seal, ls-remote live_ref readback, inbox note — fetch/record runnable; the note check refuses every correct note (defect above).

deliverable 1: live_served_sha curl sha endpoint + live_url marker + record-eq + fetched_at parse + grep reviewed_sha_source — planted-fail: good exit 0; bad/ broken player exit 1; rec_future exit 1; rec_garbage exit 1; approval_bad exit 1; wrong reviewed_sha 2222… exit 1.
deliverable 2: hq_note asset_checks note --require result,live_sha,live_url --equal comma-joined — planted-fail: correct TEST-1 exit 3 (must be 0), TEST-2 wrong sha exit 3, TEST-3 missing live_sha exit 3; with ';' separator TEST-1 exit 0 and TEST-2 exit 3.

standards: structure S1 (live build is JSON+assets) and S3 (video.json points units), visual V2, audio A1 (Ravi TTS until final run, what live serves) — S1/S3/V2/A1 exist in plans/context/STANDARDS.draft.json; context says a missing live-proof key in structure = STOP at mint, and no live-proof key exists in the structure group yet (parked, the STOP rule makes it safe).
deps: UNIT-FINAL100 is the producer in ready_when (approval log supplies reviewed_sha); REV-PHONE-WATCH consumes record_file live_sha; both exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder delivery, 8 min bucket 10 kill 20; fits.
video-agnostic: clean — refs, URLs, tool and sha all minted; no video names or numbers.
compartment: video level is right; live is one ref for the whole film.
information flow: JSON->live; reviewed_sha flows from the UNIT-FINAL100 approval entry to the served bytes and back into the record — sound except the note gate cannot pass.

verdict: change
change: hq_note --equal must use the asset_checks separator: `--equal 'live_sha=<reviewed_sha>;live_url=<live_url>'`; planted-fail: `python3 plans/core/jobs/asset_checks.py note plans/hq/inbox/TEST-1-submit.md --instance TEST-1 --require result,live_sha,live_url --equal live_sha=1111…1,live_url=http://127.0.0.1:8791/good/index.html` exits 3 on a correct note (~/workspace/scratch/revpile/LIVE-PROMOTE/root), must exit 0 while the wrong-sha TEST-2 note keeps exiting 3
