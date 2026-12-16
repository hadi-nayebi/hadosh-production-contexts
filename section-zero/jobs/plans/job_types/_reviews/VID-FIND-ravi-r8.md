# VID-FIND review r8 — Ravi, 2026-12-15
type: VID-FIND v7
Re-check of r7 problems + owner resp7, plus regression (convergence r-821; new line only on proven edge or the Hadi 21:07 ab_role contract). Claim held: VID-FIND.review.v7.lock. Fixtures in ~/workspace/scratch/tldr2129-vidfind/ (run.py, results.txt; ffmpeg testsrc2 clip 1920x1080, 5.0 s, sha 050a5f21, plus an audio-stream twin; honest/lie/nc/wrong-sha/duration-999/dims-9999/no-width/off-source provenance records, good/off-pool candidates, good/short fit files, bound/unbound notes). Every check below is the type's deliverable check verbatim with placeholders substituted, run from ~/workspace/section-zero/polish. Fill: source_pool pixabay.com,mixkit.co, licence_allow cc0,cc-by,cc-by-sa,pixabay,mixkit, planned 3..8 s, video_min 1280x720, frame 1920x1080, image_min_std 12, samples 8, clip_max_bytes 50000000, panel P3.2, instance T1. check_types 0 defects (99 files), producer_check 98 types 0 orphans.

Prior r7-1 (licence/source lie sealed): FIXED v7. Deliverable 2 adds min-words licence_proof:4 and review_method now requires a non-maker to open source_url and licence_url, confirm the page grants this use and names this author, licence unclear = REJECTED (the IMG-FIND/AUD-MUSIC-FIND/AUD-SFX-FIND division: mechanical checks tie name/host/proof-words, the reviewer proves page truth). The exact r7 plant (cc0 claimed on a pixabay.com source, author Fake Person, licence_proof banana) now refuses at d2 exit 3 (licence_proof 'banana' has fewer than 4 distinct words); honest pixabay record exit 0. A 4+-word proof on the same lie still passes d2/d3/d4 mechanically (exit 0) — that residue is exactly what the new reviewer-proves step covers, as in the siblings; not re-raised.
Prior r7-2 (EDGE ASSET-REGISTER/VID-EDIT duration+dims): FIXED on this type's side v7. Step 2 requires width/height/duration_s measured from the clip probe in provenance, and new deliverable 7 (provenance_measured) binds them: provenance --require width,height,duration_s --track refuses duration_s 999 against the 5.0 s clip exit 3, and exact-dims extracted from the record refuses width/height 9999x9999 exit 3 and a missing width exit 3; honest measured record exit 0. ASSET-REGISTER now has a bound producer record to copy measured from; the register's own unverified copy stays filed in ASSET-REGISTER r6 (minor/parked per resp7), not a defect of this type.
r7-1: verified planted r7 licence lie (cc0 on pixabay.com source, licence_proof banana) at d2 verbatim exit 3, honest record exit 0
r7-2: verified planted duration_s 999 and width/height 9999x9999 at d7 verbatim exit 3 each, honest measured exit 0
ab_role: declared v7 — `ab_role: variant-scoped`, `ab_existing: refuse`, matching the AB_MODEL.md row for VID-FIND (new asset id per alt). No ab_role problem.

step 1: Claim, resolve instance_fill from the plan row and standards, source_pool hostnames, licence_allow names, storage_dir paths — runnable as written.
step 2: Search source_pool only, log rejected candidates plus chosen, write fit_file, strip audio, key: value provenance with clip_sha, licence_proof of 4+ distinct words, and width/height/duration_s measured from the clip probe — runnable; the measured record is bound by deliverable 7 (r7-2).
step 3: Run checks, hand to ASSET-REGISTER, seal with remote-head readback and hq note; reviewer opens source_url/licence_url and proves licence truth, unclear = REJECTED — runnable (r7-1).

deliverable 1: clip dims/aspect/duration/content/streams/motion/byte cap — planted-fail: good clip exit 0; audio-stream clip exit 3 streams (1,1,0)!=(1,0,0); clip_max_bytes 1000 exit 1.
deliverable 2: provenance-strict licence allow-list and licence_url host/path tie, plus min-words licence_proof:4 — planted-fail: honest pixabay provenance exit 0; r7 licence lie with licence_proof banana exit 3 (r7-1 fixed); same lie with a 4+-word proof exit 0 mechanically, refused by the reviewer-proves step; cc-by-nc exit 3 not in allow-list.
deliverable 3: provenance_sha record-sha-full clip_sha — planted-fail: honest record exit 0; wrong sha exit 3; licence-lie record exit 0 (sha binds bytes; licence truth is the reviewer step, r7-1).
deliverable 4: provenance_source record-eq source_url plus pool host test — planted-fail: honest record exit 0; off-pool record against honest token exit 3; off-pool source_url token with matching record exit 1 (host test refuses).
deliverable 5: candidates distinct rejects, chosen source, candidate host pool test — planted-fail: good candidates exit 0; off-pool rejected candidate exit 1.
deliverable 6: fit panel_cite/panel_still/source_url greps, eight-word fit_reason, panel still exists — planted-fail: good fit exit 0; two-word fit_reason exit 1.
deliverable 7: provenance_measured width/height/duration_s bound to the clip probe — planted-fail: honest measured record exit 0; duration_s 999 exit 3; width/height 9999x9999 exit 3 exact-dims; missing width exit 3 (r7-2 fixed).
deliverable 8: hq_note asset_checks note --require result — planted-fail: note with result exit 0; note without result exit 3.

standards: visual V10 image_min_std, V11 video_check_samples, V30 video_min_w, V31 video_min_h, V32 frame_w, V33 frame_h, V34 planned_min_s, V35 planned_max_s; structure S4 licence_allow, S5 found_provenance_keys, S7 clip_max_bytes — all ids exist in plans/context/STANDARDS.draft.json, as in r7.
deps: ASSET-PLAN produces the find row with panel cite, planned length and source pool; ASSET-REGISTER consumes clip_file and provenance, now including the bound measured width/height/duration_s; VID-EDIT consumes the registered clip with width, height and duration.

## Four lenses
category: atomic asset builder, one found clip, bucket 10 kill 20 — fits.
video-agnostic: clean; pool, licences, sizes and lengths are minted tokens, none literal.
compartment: none (registry) or one scene by placement, never beat — right for a found clip; variant-scoped per AB_MODEL, new asset id per alt.
information flow: PDF->assets; plan row -> pool-only search -> clip plus provenance -> register -> edit, and both r7 edges now close on this side: licence truth is reviewer-proved with a mechanical proof-words floor, and measured dims/duration leave bound to the clip probe for register to copy.

verdict: accept
