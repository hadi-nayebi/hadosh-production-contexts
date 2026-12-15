# VID-FIND review r6 — Ravi, 2026-12-15
type: VID-FIND v6
Convergence round (r-821/r-828): re-check r5 change line + regression of every v6 deliverable + broken-edge check. Claims held by lead stream tldr1522; planted inputs in ~/workspace/scratch/tldr1522a/VID-FIND/ (ffmpeg 1920x1080 5 s clips: good, audio-stream, flat grey; provenance/candidates/fit files, panel.png), every deliverable check run verbatim with placeholders substituted (source_pool pixabay.com,mixkit.co, licence_allow cc0,cc-by,cc-by-sa,pixabay,mixkit, planned 3..8 s, image_min_std 12, samples 8, clip_max_bytes 50000000, panel P3.2, instance T1) from ~/workspace/section-zero/polish via ~/workspace/scratch/tldr1522a/run.py, results in ~/workspace/scratch/tldr1522a/results.txt.

## Prior change lines vs v6
r5 change host-check candidate URLs against source_pool: DONE — deliverable 5 now appends the same urlparse host test over every `source:` URL in candidates_file. Re-run of the exact r5 plant: cands_offpool.txt (rejected candidate on evil-stock.example.net) now exits 1 where v5 exited 0; good cands.txt stays exit 0.
Broken edge: none found. ASSET-PLAN is the named producer of the find row (panel cite, planned length, pool, licence/size standards named in ready_when, missing keys STOP/HELD); ASSET-REGISTER consumes asset_path + provenance object + recomputed sha256, which this type's clip_file/provenance key: value lines and clip_sha supply; producer_check.py exits 0 (98 types, 0 orphans); check_types.py 0 defects.

step 1: Claim via jobs.py, resolve instance_fill from plan row and standards, source_pool hostnames and licence_allow names, storage_dir paths — runnable.
step 2: Search source_pool only, log at least 3 rejected candidates plus one chosen, write fit_file panel binding, strip audio, key: value provenance with clip_sha — runnable, candidate hosts now checked.
step 3: Run checks, hand to ASSET-REGISTER, seal with remote-head readback and hq note instance/result lines — runnable.

deliverable 1: clip dims/aspect/duration/content/streams/motion/byte cap — planted-fail: good clip exit 0; clip with audio stream exit 3 streams (1,1,0)!=(1,0,0); flat grey clip exit 3 std 0.1; clip_max_bytes 1000 exit 1.
deliverable 2: provenance provenance-strict --licences licence_allow — planted-fail: good provenance exit 0; cc-by-nc licence_name exit 3 not in allow-list.
deliverable 3: provenance_sha record-sha-full clip_sha — planted-fail: good exit 0 clip_sha matches; zero sha record exit 3 REFUSED mismatch.
deliverable 4: provenance_source record-eq source_url + pool host test — planted-fail: good exit 0; record naming other source exit 3; off-pool source_url token exit 3 record/token disagree and host test refuses.
deliverable 5: candidates --min 3 --chosen-source + candidate host pool test — planted-fail: good candidates exit 0; off-pool rejected candidate on evil-stock.example.net exit 1 (r5 plant, now refused).
deliverable 6: fit grep panel_cite/panel_still/source_url + eight-word fit_reason + test -f panel_still — planted-fail: good fit exit 0; two-word fit_reason exit 1.
deliverable 7: hq_note asset_checks note --require result — planted-fail: good note exit 0; note without result exit 3 REFUSED.

standards: visual V10 image_min_std, V11 video_check_samples, V2 no real-3D substitute; structure S4 licence_allow, S5 found_provenance_keys — V2/V10/V11/S4/S5 exist in plans/context/STANDARDS.draft.json; named size/length keys STOP/HELD when missing as the contract requires.
deps: ASSET-PLAN produces the video source-find row; ASSET-REGISTER consumes clip and provenance; VID-EDIT consumes the registered clip.

## Four lenses
category: atomic asset builder, one found clip, bucket 10 kill 20 — fits.
video-agnostic: clean; pool, licences, sizes and lengths are minted tokens, none literal.
compartment: none (registry) or one scene by placement, never beat — right for a found clip.
information flow: PDF->assets; plan row -> pool-only search with candidate evidence host-checked -> clip + provenance bound to bytes and source + fit to panel -> register.

Hardening (not verdict): placement wording in ready_when and the not-yet-keyed size/length standards entries remain parked from r5; neither lets a wrong input pass.

verdict: accept
