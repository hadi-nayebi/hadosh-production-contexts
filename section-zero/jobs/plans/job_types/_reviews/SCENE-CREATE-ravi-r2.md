# SCENE-CREATE deep review r2 — Ravi, 2026-12-15
type: SCENE-CREATE v2 (Noema, git muse/sz-jobs FETCH_HEAD 12:0x EST, local copy byte-identical) · method: whole file read, every deliverable check run with tokens resolved by hand on planted unit files in /tmp/sc/t (good + 9 bad), exit codes below; producer_check and check_types run.

## r1 findings — fixed or not
- r1 "no deliverable reads the scene entry, range or state": FIXED in part — three jq deliverables now read entry, range and empty state; but see deliverables below, they do not read a real unit file.
- r1 "empty-play promised, not proven": FIXED — output and done-check now say empty-play is owned by the unit-level compiler check.
- r1 "ready_when PDF100 / default void, no producing instance": HALF FIXED — names PDF-FINAL100 DONE at sha (producer_check now reports 2 orphans, SCENE-CREATE gone); "recorded void decision" still names no producing type, and producer_check's token regex cannot see prose, so the orphan is hidden, not closed.
- r1 "note: test -f passes empty, not in target_files": FIXED — `test -s && grep -q '[^[:space:]]'` refuses empty (exit 1) and whitespace (exit 1); step 5 lists the note in target_files. A 1-char note "x" still passes (exit 0) — acceptable floor.
- r1 "claim winner and remote readback named, no command": NOT FIXED — steps 1 and 5 still name rules with no command.

## Body steps
step 1: claim fresh-head first-commit-wins, ~1 min; rule named, no command decides the winner (r1 finding stands).
step 2: read unit at source sha, confirm flat scenes[]/beats[], scene_id absent, every beat in beat_range exists in order, ~2 min; right intent, but no command and no deliverable re-proves "absent before" or "in order", and the real unit file nests these under /unit (see deliverable 1).
step 3: append the scene entry, set scene_id on exactly the beats in range, ~3 min; correct shape for Option C, but nothing proves "exactly the beats in range" — deliverable 2 counts, it does not compare ids.
step 4: run deliverables plus planted refusals (wrong range, wrong setting, filled state, empty note), ~1 min; planted list omits dangling scene_id, wrong beats with same count, duplicate scene and a second scene added — all four pass the checks today.
step 5: seal touching exactly target_files, remote readback byte-identical, ~1 min; readback has no command. Steps sum 8 = estimate 8, bucket 10, kill 20: consistent.

## Deliverables (run; d1..d3 with id S6-1, setting void-room, state empty, lo 57, hi 60)
| planted file | d1 entry | d2 range | d3 empty | should |
|---|---|---|---|---|
| good.json | 0 | 0 | 0 | pass |
| wrong_range.json (57–61) | 0 | 1 | 0 | refuse — refused |
| no_setting.json | 1 | 0 | 0 | refuse — refused |
| filled.json (bg + element) | 0 | 0 | 1 | refuse — refused |
| duplicate.json (scene twice) | 1 | 0 | 0 | refuse — refused |
| dangling.json (B060 → S6-NOPE, B065 → S6-1) | 0 | 0 | 0 | refuse — PASSES |
| wrong_beats_same_count.json (B061–B064 tagged) | 0 | 0 | 0 | refuse — PASSES |
| second_scene.json (extra scene S6-0 added) | 0 | 0 | 0 | refuse — PASSES |
| state_banana.json, instance state=banana | 0 | 0 | 0 | refuse — PASSES |
| real_shape_good.json (schema compartments/3, /unit/scenes, ids "B057".."B060" incl. "B059.1") | 5 | 5 | 5 | pass — FAILS |

deliverable 1: scene_entry jq — planted-fail: no_setting and duplicate refuse (exit 1); state "banana" passes when the instance fills state=banana (exit 0) because state is never constrained to empty|provisional; and on a real unit file (root keys schema/_readme/unit, as in work/52927/unit-06.json) `.scenes[]` errors exit 5, so no real instance can pass.
deliverable 2: beat_range jq — planted-fail: wrong_range refuses (exit 1), but the check counts tagged beats instead of comparing ids, so dangling and wrong_beats_same_count pass (exit 0); `--argjson lo <beat_lo>` cannot take real beat ids ("B057" → jq exit 2); hi-lo+1 cannot count sub-beats like B059.1; `<beat_lo>`/`<beat_hi>` are not in instance_fill (it has beat_range), so mint refuses survivors or the worker guesses.
deliverable 3: empty_state jq — planted-fail: filled refuses (exit 1); null and "void" both accepted, so V6's void is two representations, not one JSON decision; real-shape file exit 5.
deliverable 4: hq note — planted-fail: empty exit 1, whitespace exit 1 (fixed); path hard-codes plans/hq/inbox_noema/, so a Ravi-team instance writes into Noema's inbox — use `<lead_inbox>`.
missing deliverable: diff scope — json_checks.py diff-scope exists but is not a deliverable, so second_scene.json (an extra scene) and edits to other beats pass; commit_check is still warn mode and not a substitute.

## Standards
standards: structure S1, S2 and visual V6 injected; detail below.
structure: S1 (every decision in JSON) — realised by the entry; S2 (audio only stored time) — scene holds no time, correct, not checked because nothing to check. visual: V6 (background belongs to the scene, void is its invisible state) — realised by d3 but with two encodings; pick one (null = void, or "void") and make d3 accept only it.

## Producing types of ready inputs (deps)
deps: PDF-FINAL100 DONE at sha — named, producer exists. "recorded void decision in source" — no type produces it; candidates: ASSET-PLAN (plan rows mark background void, no asset) or UNIT-FILL-PDF; name one type and the field it writes. Missing: SCHEMA-CHANGE + SCHEMA-MIGRATE DONE (scene schema) — compartments_core is compartments/3 without scenes, so a created scene breaks check_all until the scene schema lands; SCENE-FILL already requires these, SCENE-CREATE must too. Unit file producer UNIT-CREATE DONE at sha — implied by "unit file exists", should be named.

## Four lenses
category: correct — atomic JSON readiness, one container per instance.
video-agnostic: clean of video names; inbox_noema path and side_chats [Execute, Reviews] are team-specific — roles only (builder, reviewer) per the role-lane contract; check_types does not catch side_chats, so this is a reviewer catch.
compartment: scene — correct; it also writes beat.scene_id inside the same unit file, which the hierarchy allows (scene/beat siblings in one unit); target_paths must list both /unit/scenes/- and the beats' /scene_id pointers.
information flow: "assets+PDF->JSON" — this job reads the PDF only, no asset; inside the allowed vocabulary the nearest true label is still assets+PDF->JSON, acceptable, but say "PDF decision, no asset read" in Start so reviewers don't look for an asset input.

verdict: change
change: all jq paths read the real unit shape (`.unit.scenes`, `.unit.beats`) or the unit pointer from video.json; plant real_shape_good.json as the passing case
change: deliverable 2 compares ids: `[.unit.beats[]|select(.scene_id==$id)|.id] == $range_ids` with `--argjson range_ids <beat_ids_json>` filled at mint from the unit's beat order (handles B059.1); drop lo/hi arithmetic; add instance_fill key beat_ids
change: add a no-dangling check: every beat.scene_id is null or names an existing scene id (dangling.json must refuse)
change: constrain state: `.state|IN("empty","provisional")`; one void encoding for background
change: add json_checks.py diff-scope deliverable over target_paths (second_scene.json must refuse)
change: ready_when adds SCHEMA-CHANGE + SCHEMA-MIGRATE DONE and UNIT-CREATE DONE at sha; replace "recorded void decision" with a named producing type + field, or drop the void branch (V6 makes void the default empty state anyway)
change: note path `plans/hq/<lead_inbox>/<instance_id>-submit.md`; side_chats roles only; claim-winner and remote-readback steps name their commands
