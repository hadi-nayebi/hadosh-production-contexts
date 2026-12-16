# PUBLISH-PACK deep review r7 — Ravi, 2026-12-15
type: PUBLISH-PACK v7 (Noema) · method: verify round (resp6) under convergence r-821 + edge exception: re-check r6-1 only, regression of every v7 deliverable, new problem only if a proven broken edge; claim held stream tldr1942a (lock PUBLISH-PACK.review.v7). Plants run verbatim with tokens substituted in ~/workspace/scratch/tldr1942a/ (plant.py; deliverable checks extracted from the v7 front matter, run from ~/workspace/section-zero/polish, note path pointed at the scratch note).

r6-1: verified python3 ~/workspace/scratch/tldr1942a/plant.py exit 0 (record-eq good exit 0, unrelated capture_sha256 exit 3, live_sha mismatch exit 3)

step 1: Claim via instance_checks.py one-open --key scope.video, verify capture identity from the minted producer records before work — record-eq final_capture_record capture_sha256/live_sha/voice_mode=clone and record-eq live_record live_sha, absent record or any mismatch HELD on the exact record, never substitute a self-consistent capture — claimed_by/at commit; the tokens r6 found missing (final_capture_record, live_record, live_sha) are now in instance_fill and the claim step names the commands that refuse.
step 2: Run credits_script (HELD if absent), write DESCRIPTION from video_config bound by video_config_sha, manifest files[] including capture_file with sha256 == capture_sha256 and the four licence files, credits subset of registry, no upload/post/send — unchanged from r6, and capture_sha256 is now pinned to the producer record in step 1 and deliverable 1, so the artefacts bind to the FINAL-CAPTURE output, not to a minter-named token.
step 3: Run checks, seal, git ls-remote pack_branch readback of manifest/description/credits, note — runnable; readback proves the pack at head is the pack checked, and the record-eq pair in the manifest check proves its capture is the FINAL-CAPTURE/LIVE-PROMOTE output.

deliverable 1: manifest record-eq on both producer records (capture_sha256 + live_sha + voice_mode=clone, then live_sha) + jq capture/licence/credits + sha256sum -c + licence files non-empty — good pack exit 0 (3 values equal, 1 value equal, all files OK); planted-fail: self-consistent manifest around an unrelated capture (minted capture_sha256 92d33c2e… beside a FINAL-CAPTURE record naming 27bae1b7…) exit 3 REFUSED capture_sha256, live_record live_sha deadbeefother vs minted abc123live exit 3 REFUSED live_sha, voice_mode ravi-tts in the final-capture record exit 3.
deliverable 2: description jq vs video_config + config sha256 + grep -Fx live:/licence:/capture_sha256: — good description exit 0; planted-fail: wrong video_config_sha (64 zeros) exit 1, regression unchanged from r5/r6.
deliverable 3: credits jq non-empty string array subset of registry entry ids — good credits exit 0; planted-fail: banana credit id exit 1, empty credits array exit 1.
deliverable 4: hq_note asset_checks note --instance --require result — good note exit 0; planted-fail: empty result exit 3 REFUSED note key result empty.

standards: structure S4 (found-media licences), S5 (provenance keys) and S6 (repo-licence via licence_standard_id mint token, STOP/HELD when absent) exist; audio A1/A4 and visual V8/V11 bind the referenced capture via FINAL-CAPTURE checks. standards_groups [structure, audio, visual] injects all three whole; capture identity needs no new standard, it is copied from the producer records at mint.
deps: FINAL-CAPTURE produces the capture and final_capture_record (capture_sha256, live_sha, voice_mode=clone), LIVE-PROMOTE produces live_record with live_sha, UNIT-FINAL100, RUNTIME-TRIM and ASSET-REGISTER are the other ready_when producers; Hadi publishes, nothing downstream. producer_check 98 types, 0 orphan ready tokens exit 0; check_types 99 files, 0 defects exit 0.

## Four lenses
category: atomic builder delivery, 8 minutes bucket 10 kill 20; prepares only, hadi_verdict true, Hadi publishes.
video-agnostic: clean; live link, licence line, capture sha, producer records and paths are minted tokens, no film values in the type.
compartment: video level is right; one pack per film, and the capture it packs now arrives inside the same video compartment bound to its producer records.
information flow: JSON->live; ready_when, step 1 and review_method promise captured sha == live sha == FINAL-CAPTURE record, and v7 carries that edge in tokens plus record-eq checks, so the r6 self-consistent unrelated capture now refuses exit 3 instead of sealing.

verdict: accept
