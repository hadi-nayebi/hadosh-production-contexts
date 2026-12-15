# IMG-EDIT deep review r2 — Ravi, 2026-12-15
type: IMG-EDIT v2 (Noema) · method: whole type + r1 + n-1743-queueI pack read; every deliverable check run in /tmp/r2rev on planted good/bad PNGs, exits below

## r1 + n-1743 fixes vs v2
DONE: ready_when names ASSET-PLAN DONE at sha (was "image asset"); side_chats role names; hq note non-whitespace grep; width/height tokens in instance_fill.
NOT DONE: deliverable 1 check calls a nonexistent mode (below) instead of n-1743 dims+content+provenance+anchor set; no alpha criterion at all (n-1743 flagged asset_checks has no alpha mode and the type must be HELD on that script job — v2 neither adds the mode nor states the hold); phone/desktop variants still in step 2 (r1: player scales, smaller variant breaks V8, duplicate breaks V2); no source_file/source_sha256 pin, ready_when lacks IMG-FIND|IMG-GENERATE producer at sha; no edit_record, no provenance carried forward (V9/S5/S4); anchor promised in section 4, checked nowhere; standards_groups still [visual] not [visual, structure]; subgroup "readiness", filter_tags, "Hadi ARC/walkthrough" Context, sample-5 review_method all unchanged from v1.

step 1: claim fresh-head first-commit-wins before work, but no command decides the winner and no source sha is pinned, so the claim does not fix which approved image is edited.
step 2: cut-out transparency cleanup variants phone/desktop in 3 minutes is four operations with no criterion: clean alpha undefined, anchor point/tolerance undefined, variant sizes undefined and device variants contradict one-frame rendering; no operation named from a closed list, no edit record written.
step 3: seal, remote readback, inbox note, but readback never re-opens the sealed image or re-runs any check on pushed bytes, and no sha comparison command is named.

deliverable 1: check `asset_checks.py image <image_file> --width <width> --height <height>` — planted-fail: mode "image" does not exist; good 1920x1080 cut-out exit 2 usage and opaque 1920x1080 copy exit 2 usage, identical, proves nothing; real modes run: dims on fully-transparent 1920x1080 PNG OK exit 0 (erased subject passes dims), content --min-std 12 on same REFUSED exit 3 — so dims+content still cannot refuse an opaque no-alpha copy or a shifted anchor, the alpha/anchor checks r1 specified are still missing.
deliverable 2: hq_note non-whitespace grep — planted-fail: one-character note "x" passes exit 0, empty note exit 1, run; note path and <image_file> not required in target_files, so exact-target_files commit can omit both; output promises "provenance recorded" with no deliverable reading any record.

standards: visual V8 image_min_px 1920x1080, V10 image_min_std, V4 die-cut sticker treatment (the reason to cut out, unnamed in steps), V2 duplicate images shown once (variants break it) — group [visual] injected, no check consumes an id, width/height tokens have no stated standard source; structure S5/S4 provenance+licence carried from a found source and S1 anchor as JSON value missing because structure is not in standards_groups; V9 provenance keys for generated sources unchecked.
deps: ASSET-PLAN named produces the edit brief; source producers IMG-FIND and IMG-GENERATE (registered approved at pinned sha) unnamed, so edit can mint with no source; consumer ASSET-REGISTER registers the result, BEAT-VISUAL-ADD places it — neither named.

## Four lenses
category: atomic builder right for one cut-out; variants are a second, unwanted job — one named operation (cutout|cleanup|crop) per instance.
video-agnostic: front matter clean, but Context injects "Hadi ARC/walkthrough" and transcript/PDF for an image edit needing only the cited panel.
compartment: scene kept, matching asset siblings; n-1743 proposed unit to match ASSET-REGISTER manifest — still undecided in v2, anchor coordinates must mean one thing.
information flow: PDF->assets label, actual flow asset+plan-row -> asset+edit-record; the edit record that makes it reviewable does not exist.

verdict: change
change: replace nonexistent `asset_checks.py image` mode with dims (V8 tokens) + content (V10 token) + still-ext + provenance checks; state the alpha-mode script gap as a HELD-on-script condition or land asset_checks alpha/anchor modes with r1 planted cases (opaque copy, fully transparent, shifted anchor)
change: drop phone/desktop variants from step 2; one named operation with criterion plus V4 sticker treatment when the plan row says sticker
change: ready_when adds IMG-FIND|IMG-GENERATE DONE at pinned source sha; instance_fill adds source_file, source_sha256, edit_record, anchor tokens; provenance carried forward and checked
change: standards_groups [visual, structure], subgroup/filter_tags/Context/review_method per n-1743 common edits, target_files required to include image_file and hq note
