# PDF-PANEL-IMAGE deep review r2 — Ravi, 2026-12-15
type: PDF-PANEL-IMAGE v3
method: whole type read vs r1 (of v1); every deliverable check run on planted good/bad inputs in /tmp/revI. Credit: r1 fixes landed — compartment segment, ready_when names PDF-SEG-DRAFT DONE at sha, image+provenance deliverables, non-whitespace note grep, width/height/provenance_file in instance_fill. One fatal defect remains and it is in deliverable 1.

step 1: claim fresh-head first-commit-wins with claimed_by/at before work; sound, though the claim does not name the panel/brief id, so two workers on different panels of one segment look identical in the queue.
step 2: generate one comic/collage panel from stable prompt and record seed/prompt in ~2 min; the stable prompt is never bound by sha to a prompt file, so prompt drift (V5) is invisible and "record prompt" vs provenance prompt_sha are two different promises.
step 3: seal final commit, remote readback, one-line inbox note; readback does not re-run the image/provenance checks at remote head, and target_files is not required to contain image_file, provenance_file and the note, so the seal can omit the panel itself.

deliverable 1: asset_checks.py image mode does not exist (modes are dims/content/still-ext/…); planted-fail: a correct 64x48 content PNG exits 2 and a black 64x48 PNG also exits 2 — good and bad are indistinguishable and no honest instance can ever pass; brief width/height also never tie to V8 minimum or V10 std-dev.
deliverable 2: jq prompt_sha hex + seed non-null; planted-fail: fabricated prompt_sha deadbeef with seed 0 exits 0 (well-formed good record also exits 0, non-hex/null exits 1) — provenance is shape-checked only, unbound to the stable prompt, and missing V9 keys prompt/model/plan_row/cite.
deliverable 3: grep non-whitespace on the submit note; planted-fail: a note containing only "done" exits 0 while whitespace-only exits 1 — content is never tied to instance_id, panel id or image path, so the lead cannot tell which panel landed.

standards: T1 T2 V5 V8 V9 V10 (transcript+visual named; V5 stable prompt unbound, V8/V10 unenforced due to deliverable 1, V9 keys mostly absent; T1/T2 correctly only context for a panel brief)
deps: PDF-SEG-DRAFT produces the panel brief and is correctly named in ready_when/inputs; PDF-SEGMENT consumes the panel downstream and must not be re-checked here.

Lenses:
- category: atomic one-panel generation is right and correctly sized (bucket 5, kill 10); the defect is purely the proof, not the job shape.
- video-agnostic: clean; dimensions and prompt come from the brief/instance, no video names or numbers in the type.
- compartment: segment is correct after r1 fix — one panel belongs to its segment, not the whole unit.
- information flow: transcript->PDF is right, but with deliverable 1 exiting 2 on everything, the flow either stalls at seal or workers bypass the check, and "image matches brief; phone-legible" in §4 is checked by nothing.

verdict: change
change: deliverable 1 split into existing modes: asset_checks.py dims <image_file> --min-w <width> --min-h <height> plus content <image_file> --min-std <V10 token> plus still-ext; delete the nonexistent image mode (same defect as IMG-EDIT r2)
change: provenance bound to the stable prompt: prompt_sha must equal sha256 of the named stable-prompt file (record-sha/record-sha-full) and carry V9 keys prompt,model,seed_or_id,plan_row,cite, checked with provenance mode
change: instance_fill/target_files must include image_file, provenance_file and the hq note; deliverable 3 note check greps instance_id and panel id (asset_checks.py note mode)
change: step 2 reconciles "record seed/prompt" with the provenance schema, and §4 drops or mechanises "matches brief; phone-legible" (reviewer perception, not done-check)
