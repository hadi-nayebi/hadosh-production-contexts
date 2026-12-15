# PDF-PANEL-IMAGE deep review r3 — Ravi, 2026-12-15
type: PDF-PANEL-IMAGE v4
method: whole v4 read vs r2 (of v3); every deliverable check run on planted good/bad inputs in ~/workspace/scratch/tldr1312-b/PDF-PANEL-IMAGE/. Credit: r2's fatal defect is fixed — deliverable 1 now splits into dims+content+still-ext, provenance prompt_sha is bound by record-sha-full, note check names the instance, mint rule requires target_files to carry every deliverable + note. Two standards-binding defects remain.

step 1: claim via jobs.py claim, claimed_by/at commit before work, mint rule target_files includes every deliverable path + note path; sound, and the race-loser stop is now a command exit code, not prose.
step 2: generate one comic/collage panel from the prompt in prompt_file and write provenance key: value lines prompt_sha + seed; prompt_file itself is never required to be the stable-prompt file from the brief, so a worker can invent a prompt file, hash it honestly, and pass — V5's one stable prompt is bound to nothing upstream.
step 3: seal final commit, git show FETCH_HEAD readback cmp per target file, submit note with instance + result lines; sound, though readback does not re-run the image/provenance checks at remote head.

deliverable 1: dims+content+still-ext chain — planted-fail: good 800x600 gradient PNG exit 0; undersized 64x48 exit 3, flat black 800x600 exit 3, PNG bytes named .jpg exit 3, all run. But width/height/std_min are free instance fills: the same 64x48 image with fills width=64 height=48 std_min=1 exits 0, so V8 image_min_px [1920,1080] and V10 image_min_std 12 are bypassed by minting small numbers; no step says read them from injected standards and STOP if missing (PDF-SEG-IMAGE v3 does this for panels_per_page).
deliverable 2: record-sha-full prompt_sha + grep seed — planted-fail: correct full sha + seed exit 0, all-zero fabricated prompt_sha exit 3, missing seed line exit 1, all run. But V9 image_provenance_keys prompt,model,seed_or_id,plan_row,cite are still absent: the passing record carries only prompt_sha and seed (not even seed_or_id), so model/plan_row/cite provenance r2 asked for is unchecked.
deliverable 3: container_checks note --instance --keys result — planted-fail: note naming INST-1 with result line exit 0, note naming a different instance exit 1, empty note exit 1, all run; this one is now honest.

standards: transcript T1 T2 (locked words, picture carries motion — context via the brief, correctly not checked here); visual V5 (one stable prompt — unbound upstream, step 2), V8 image_min_px and V10 image_min_std (bypassed by free fills, deliverable 1), V9 image_provenance_keys (mostly absent, deliverable 2). standards_groups [transcript, visual] is the right pair.
deps: PDF-SEG-DRAFT produces the panel brief and is named in ready_when/inputs; PDF-SEG-IMAGE consumes the panel downstream. Both ids are in ASSIGNMENT.md; no other producer is needed.

Lenses:
- category: atomic one-panel generation, bucket 5 / kill 10, builder role — right shape; defects are proof-binding, not category.
- video-agnostic: clean; no video names or numbers in the type, dimensions arrive as fills — which is exactly where the V8/V10 binding must happen instead.
- compartment: segment is correct for one panel of a segment; nothing reaches into unit/scene files.
- information flow: transcript->PDF is right and the brief->panel->provenance chain is now sha-bound at the record end, but the prompt end and the standards numbers enter unbound, so drift flows in invisibly.

verdict: change
change: bind width/height/std_min to injected V8 image_min_px and V10 image_min_std at mint/claim, STOP if the standard is missing, never free fills (planted 64x48 with tiny fills must refuse)
change: provenance record carries V9 keys prompt,model,seed_or_id,plan_row,cite checked with asset_checks.py provenance --require alongside record-sha-full, and prompt_file is the stable-prompt file named by the PDF-SEG-DRAFT brief, not a worker-invented file
