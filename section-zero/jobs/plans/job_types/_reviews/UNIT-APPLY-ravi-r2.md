# UNIT-APPLY deep review r2 — Ravi, 2026-12-15 (v2)
type: UNIT-APPLY v2 (Noema), fresh git muse/sz-jobs 12:24 EST · method: whole file read; checks run in /tmp/r2j/t on the real unit file work/52927/unit-06.json (compartments/3, `unit` at root, beats B057…B065 incl. B059.1) and planted edits; minted strings reproduced with jobs.py's raw `<token>` substitution (lists render as Python `str(list)`).

## r1 findings
- r1 "check_all on unresolved <video_config>; unchanged unit passes": HALF. Deliverable 1 is now `json_checks.py diff-scope <before_file> <unit_file> <target_paths>`, which does confine edits — but an unchanged file still passes (exit 0), and the minted pointer is broken (below).
- r1 "no item-closed check": HALF. Deliverable 2 greps `<item_id>` in the note; it proves the id was written, not that the item was applied.
- r1 "ready_when 'stamp80 feedback' has no producer": HALF. Now names UNIT-STAMP80 DONE at sha "naming feedback item", but UNIT-STAMP80's output is a packet + approval log + Hadi's exact words in a feedback file; it mints no item ids, so `<item_id>` has no producer.
- r1 "empty note passes test -f": FIXED to non-whitespace grep (whitespace-only exits 1); note still not in target_files.
- r1 "step 2 names no empty-play command": NOT FIXED.

## Planted runs (commands + exit codes)
- good, single pointer: `diff-scope good_text.json apply_ok.json /unit/beats/3` exit 0.
- MINTED form: target_paths is a list, so mint renders `"['/unit/beats/3']"`; `diff-scope good_text.json apply_ok.json "['/unit/beats/3']"` exit 1 on the CORRECT apply ("changes outside ['/unit/beats/3']"). No real instance can pass deliverable 1.
- two target paths passed as two args → exit 2 (usage); diff-scope takes one pointer.
- unchanged file (no apply at all) → exit 0.
- stray edit to beat 5 → exit 1 (correct).
- target_paths `/unit` with a root `name` rewrite → exit 0 (scope as broad as the fill allows; nothing bounds it to the item).
- tampered before_file (worker copies the after file as before) → exit 0; before_file is a worker-written fill, not a pinned `git show <source sha>:<unit_file>`.
- item grep: note `closed FB-12` passes `grep -q FB-1` exit 0 (substring); note `FB-1 NOT applied, refused` passes exit 0.

step 1: claim fresh-head first-commit-wins with claimed_by/at committed before work; the rule is named, no command proves the claim commit landed first or refuses a second claimer on the same unit.
step 2: "apply one item recheck empty-play" in three minutes names neither where the item text comes from (Hadi's feedback file from UNIT-STAMP80) nor the empty-play command, so a reviewer cannot re-run the recheck and any edit satisfies the step.
step 3: seal final commit, remote readback and one-line inbox note; readback has no command comparing the remote blob to the local seal.

deliverable 1: json_checks diff-scope before/after/target_paths — planted-fail: minted list string makes the correct apply exit 1; unchanged file passes exit 0; before_file copied from after passes exit 0; target `/unit` lets a root rewrite pass exit 0.
deliverable 2: item id grep in the note — planted-fail: `closed FB-12` satisfies FB-1 (substring) exit 0; a note saying the item was NOT applied passes exit 0; item ids are produced by no type.
deliverable 3: note non-whitespace grep — planted-fail: one-character note `x` passes exit 0; note path not in target_files so commit_check refuses the submit commit as an unlisted file.

standards: structure S1 (decision in JSON), S2 (visual times are anchor + named offset — an apply that writes an absolute time must be refused), S3; visual V1 (stage limits) and V2 (real 3D) are the rules a visual feedback item most often touches; no check reads any of them.
deps: UNIT-STAMP80 produces the stage-80 approval and Hadi's exact words, but no itemised feedback list with ids; UNIT-JSON is the composite that should mint one UNIT-APPLY per item; UNIT-FINAL100 consumes UNIT-APPLY DONE — that chain needs an item producer.
lenses: category — readiness/apply, correct; video-agnostic — clean; compartment — unit, correct (scope may narrow to beat or scene via target_paths); information flow — `assets+PDF->JSON` is wrong: the input is Hadi's feedback on the live film (review → JSON); closest allowed label is `review` or add `feedback->JSON` through the lead decision on info_flow labels.

verdict: change
change: UNIT-STAMP80 (or a new step in UNIT-JSON) writes an itemised feedback list `{item_id, quote, pointer}` from Hadi's exact words; UNIT-APPLY's ready_when names that list entry DONE at sha and the item's pointer becomes target_paths.
change: deliverable 1 takes one pointer per item (`<item_pointer>` single token) or json_checks diff-scope accepts a JSON list; before is `git show <source_sha>:<unit_file>` inside the check, never a worker fill; refuse an unchanged file (add a `changed` flag or `json_checks.py eq` on the new value from the item).
change: deliverable 2 reads a structured close record (`item_id`, `before`, `after`, `status: applied`) with exact-id match, not a substring grep of the note.
change: name the empty-play command in step 2 as a deliverable (`check_all.py` on the unit with the video config resolved); split step 2 if it exceeds three minutes.
change: note path in target_files with `test -s`; claim/readback commands; info_flow label fixed.
