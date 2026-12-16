# PDF-ASSEMBLE review r11 — Ravi, 2026-12-15
type: PDF-ASSEMBLE v10
Convergence round: r10 problems on v9 (template panel_map_file cannot seal; target_paths named as directory; pages_files_csv second unbound copy), owner resp10 fixed all three in v10. Re-checked only the r10 lines plus regression of every deliverable. Plants in ~/workspace/scratch/tldr2329/ (plants.py, plants2.py; fixtures copied from tldr2312 work: segments seg-a/sc-a panels p1,p2 + seg-b/sc-b panel p3, pages-a/pages-b, good.pdf 3 pages, banana.pdf), checks run verbatim from ~/workspace/section-zero/polish with placeholders substituted. Claim PDF-ASSEMBLE.review.v10.lock held by stream tldr2329.

## Prior lines vs v10
r10-1 (template target admits nothing): fixed. panel_map_file is the concrete minted path <record_file dir>/panel_map.json, pre-created at mint {panel_id: null} in PDF order. Planted: null map deliverable-5 check exit 1 (hash != recomputed), --emit exit 0 filling the same keys in place [p1,p2,p3], check exit 0. No template string remains in the type; mint substitution has nothing late-bound to miss.
r10-2 (target_paths as directory): fixed. Mint rule states target_paths exactly ['/<panel_id>', ...] and may_create_paths []. Planted commit_check: filling the three nulls inside target_paths exit 0. Key add p4 / key remove p3 pass commit_check (exit 0) but refuse at the deliverable check (extra-p4 exit 1 panel order, missing-p3 exit 1) — outcome safe, mechanism differs from step 1 prose (minor below).
r10-3 (pages_files_csv second copy): fixed. Fill deleted; deliverable 5 derives the csv from the single pages_files list at run time (",".join(files)). Planted verbatim-shape check exit 0 on honest pages; there is no second copy left to diverge. --record binds record pdf_sha to sha256(pdf): record-zero exit 1. --map-name panel_map.json: wrong basename panel_map_deadbeef.json exit 1. Hand-written p1 hash exit 1, re-emit restores exit 0.
pdf_checks.py --selftest PASS 106/106.

step 1: Claim via jobs.py claim, mint refuses target_files missing any deliverable/note path, panel_map_file concrete pre-created null map with JSON-pointer target_paths — runnable as written; the r10 mint impossibility is gone.
step 2: Assemble in segment_ids order, page 1 from in-step pdfscore JSON verbatim, scene lines from segments_file, record pdf_sha + segment_ids exact line, panel map emitted by the deliverable-5 command with --emit appended — planted emit exit 0 in place, keys unchanged, so the step runs on the minted contract with no invented filename.
step 3: Seal + FETCH_HEAD readback per target file + submit note instance/result — target_files now names only concrete paths, readback list is satisfiable.

deliverable 1: pdf assembled --pages 3 --require-page1 score,changes,gaps — planted-fail: good.pdf exit 0, --pages 4 exit 1.
deliverable 2: sha_record record-sha-full — planted-fail: real sha exit 0, all-zero exit 3 REFUSED.
deliverable 3: segment_coverage exact segment_ids line + jq + recompute over pages_files — planted-fail: honest pages-a/pages-b exit 0, swapped order exit 1, panel_count mismatch exit 1 (r10 plants, unchanged in v10); v10 touches only deliverable 5's csv source, which now reads the same pages_files list deliverable 3 validates.
deliverable 4: scene_lines --expect-ids-from segments_file — planted-fail: good exit 0, banana/potato exit 1.
deliverable 5: panel_map recompute + --map-name + --record binding, csv derived from pages_files — planted-fail: null map exit 1, emit exit 0, honest exit 0, record-zero exit 1, wrong basename exit 1, hand-written hash exit 1, extra p4 exit 1, missing p3 exit 1.
deliverable 6: hq_note container_checks note --keys result — planted-fail: note with instance + result exit 0, empty note exit 1 (r10 plants, unchanged in v10).

standards: transcript T1; visual V5 (lettering), V7 (panels_per_page, STOP if missing); exist in plans/context/STANDARDS.draft.json (verified r10, groups unchanged in v10).
deps: PDF-SEGMENT (segments.json order, panels, scene ids), PDF-SEG-IMAGE (sealed pages files: segment/panel_ids/panel_count, panel_images image_sha, balloons lettering) — producer shapes carry exactly the keys panel-map recomputes from; consumer UNIT-SYNC-PDF reads the map at the minted panel_map_file path at each seal sha, pdf_sha binding in record_file.

## Four lenses
category: atomic builder, pdf/production, 8 min bucket 10 kill 20 — map emission inside assembly is the right compartment; seal mechanics now match the contract.
video-agnostic: clean — ids, counts, paths and shas arrive from fill and producer files.
compartment: unit; the map is a unit-level producer record beside record_file, concrete name, sha binding in the record.
information flow: transcript->PDF; one pages_files edge feeds both coverage and map recompute, map+record+PDF bound as one triple at check time.

r10-1: verified planted python3 ~/workspace/scratch/tldr2329/plants.py null-map-check exit 1, emit exit 0, d5-good exit 0
r10-2: verified planted python3 ~/workspace/scratch/tldr2329/plants2.py cc-fill-nulls-in-target-paths exit 0, extra-p4 deliverable check exit 1
r10-3: verified planted python3 ~/workspace/scratch/tldr2329/plants.py d5-good derived-csv exit 0, d5-record-zero exit 1

## Minor (owner-first, for _later)
minor: step 1 / done-check prose says panel_map key add/remove refuses at commit (target_paths), but planted commit_check exits 0 on both; refusal happens at the deliverable-5 recompute (exit 1). Prose overclaims the gate; no wrong output seals. Fix wording next bump, no rerun.

All three r10 majors are fixed in code and planted; no regression.
verdict: accept
