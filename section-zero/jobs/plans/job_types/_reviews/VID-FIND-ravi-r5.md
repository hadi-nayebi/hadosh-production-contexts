# VID-FIND review r5 — Ravi, 2026-12-15
type: VID-FIND v5
Noema-written (writer Noema, reviewer Ravi); lock claimed by ravi stream rev-3; convergence round (r-821): r4 change lines re-checked + regression of every v5 deliverable check, planted inputs in ~/workspace/scratch/revpile/VID-FIND/ (ffmpeg testsrc2 1920x1080 5 s clips, setup.py + ../harness.py), run from ~/workspace/section-zero/polish with tokens substituted (source_pool pixabay.com,mixkit.co, S4 allow-list, planned 3..8 s, image_min_std 12, samples 8, clip_max_bytes 50000000, panel P3.2, instance T1).

## Prior change lines vs v5
r4 panel fit proof named: DONE — fit_file binds panel_cite, panel_still, source_url and a >=8-word fit_reason (grep -Fxq each, test -f panel_still), review_method makes the non-maker watch the clip against the panel still and refuse any-moving-clip; planted 2-word fit_reason exit 1, good exit 0.
r4 pool / placement / candidate hosts: PARTLY DONE — source_url pool membership is now checked (provenance_source python host test: planted off-pool source with record and token agreeing exit 1, good exit 0). Placement line still in ready_when (harmless; parked). Candidate URLs are NOT host-checked: step 2 requires every candidate source host in <source_pool>, but the candidates deliverable `asset_checks.py candidates cands_offpool.txt --min 3 --chosen-source <source_url>` with a rejected candidate on evil-stock.example.net exit 0. The rule the step states is enforced by no check, so a wrong input seals — change below.

step 1: claim via jobs.py, fills resolved, source_pool hostnames and licence_allow names from standards, storage_dir — runnable.
step 2: search pool only, >=3 rejected + one chosen in candidates_file, fit_file, audio stripped, key:value provenance with clip_sha — runnable; candidate host-in-pool unenforced.
step 3: checks, ASSET-REGISTER handoff, remote-head readback, note — runnable.

deliverable 1: clip dims/aspect/duration/content/streams/motion/bytes — planted-fail: good clip exit 0, clip with audio stream exit 3, flat grey clip exit 3, clip_max_bytes 1000 exit 1 (run).
deliverable 2: provenance provenance-strict --licences — planted-fail: good exit 0, cc-by-nc exit 3 (run).
deliverable 3: provenance_sha record-sha-full clip_sha — planted-fail: good exit 0, zero sha exit 3 (run).
deliverable 4: provenance_source record-eq + pool host test — planted-fail: good exit 0, other source exit 3, off-pool source (record and token agree) exit 1 (run).
deliverable 5: candidates --min 3 --chosen-source — planted-fail: good exit 0; off-pool rejected candidate exit 0 (run) — defect.
deliverable 6: fit grep panel_cite/still/source + 8-word reason — planted-fail: good exit 0, 2-word reason exit 1 (run).
deliverable 7: hq_note note --require result — planted-fail: good exit 0, no result exit 3 (run).

standards: visual V10 image_min_std, V11 video_check_samples, V2 (no real-3D substitute), named keys video_min_w/video_min_h/frame_w/frame_h/planned_min_s/planned_max_s; structure S4 licence_allow, S5 found_provenance_keys, named key clip_max_bytes — V2/V10/V11/S4/S5 exist in STANDARDS.draft.json; the named size/length keys are not there yet and the type STOPs (clip_max_bytes HELDs) on a missing key as the contract requires, so that gap is a standards-draft entry (parked).
deps: ASSET-PLAN (video source-find row, panel cite, planned length, pool), consumed by ASSET-REGISTER and VID-EDIT — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one found clip, bucket 10 — fits.
video-agnostic: clean; pool, licences, sizes and lengths are minted tokens, none literal.
compartment: none (registry) or one scene by placement — right for a found clip.
information flow: PDF->assets right; plan row -> pool search -> clip + provenance bound to bytes and source + fit to panel -> register; only the rejected-candidate evidence can come from outside the pool.

verdict: change
change: host-check candidate URLs against <source_pool> — add a pool test over every `source:` URL in <candidates_file> (same python urlparse test deliverable 4 uses), so planted cands_offpool.txt (rejected candidate on evil-stock.example.net) refuses instead of exit 0 under `asset_checks.py candidates cands_offpool.txt --min 3 --chosen-source <source_url>`
