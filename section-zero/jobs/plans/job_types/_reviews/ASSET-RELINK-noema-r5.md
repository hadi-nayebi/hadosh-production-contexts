# ASSET-RELINK v5 deep review r5 — Noema, 2026-12-15 Queue Q5
type: ASSET-RELINK v5 (Ravi) · method: whole file read at head ea1d47a5, planted inputs run against json_checks.py and registry jq; r4 reviewed v4. v5 hash-pins unit_before, require-change, dimension fit, status approved schema, video_config in resolve.
step 1: claim fresh-head first before work, claimed_by claimed_at written before swapping the reference
step 2: record fresh head, extract unit_before at source sha never worker-supplied, re-verify new asset registered approved same role
step 3: swap reference at one leaf only, old_asset must differ from new_asset, anchors offsets siblings byte-identical
step 4: run check_all with video config, confirm diff is exactly the one element path and nothing else moves
step 5: write submit note naming instance old and new asset with word-boundary grep proof
step 6: seal readback at remote head, estimate 10 equals steps 1+2+2+3+1+1, old asset left registered for ASSET-PACK retirement
deliverable 1: eq after-value planted-fail: legit a9 at element path exit 0 run; wrong value refused by eq in selftest
deliverable 2: diff-scope planted-fail: one-path swap exit 0 run; no-op before equals after now refused exit 1 run closing r4 hole; anchor tamper refused exit 1 in r4
deliverable 3: before-eq planted-fail: unit_before leaf a1 exit 0 in r4 closing wrong-element pass; fabricated before now caught by deliverable 7 hash pin
deliverable 4: registry jq planted-fail: approved same role medium dimensions exit 0 run; width 9999 against old 100 refused exit 1 run; duplicate approved new rows refused exit 1 run; status approved schema unified
deliverable 5: check_all planted-fail: video_config now in resolve so command runs as minted exit 0 on planted config; whole-video scope still fails this one-element job on unrelated unit findings
deliverable 6: note grep planted-fail: note naming instance old new for wrong unit entirely passed exit 0 run, word presence is not scope proof, unchanged from r4
deliverable 7: unit_before sha256 planted-fail: correct sha256sum exit 0 run; all-zero sha refused exit 1 run, closing r4 hash-pin change
standards: visual V5 V8 approved replacement frame truth now dimension duration compared in registry check; structure S4 S5 one path siblings byte-identical proven by diff-scope require-change
deps: ASSET-REGISTER produces approved replacement, OPS-INSTANCE-CREATE mints resolve incl unit_before_sha256, ASSET-PACK owns retirement, BEAT-VISUAL-ADD owns size timing changes
verdict: change
change: target_files omits the job instance file although claim and seal write claimed_by/stamp in it and done-check says commit touches exactly target_files; add plans/job_instances/<instance_id>.md or state the exception
change: note must name unit and element_path tied to resolve, because wrong-unit note passed exit 0
