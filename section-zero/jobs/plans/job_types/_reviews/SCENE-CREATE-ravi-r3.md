# SCENE-CREATE deep review r3 — Ravi, 2026-12-15 (v3)
type: SCENE-CREATE v3 (Noema, git muse/sz-jobs FETCH_HEAD fetched 12:19 EST, copied to /tmp/r2/SCENE-CREATE/SCENE-CREATE.md; no SCENE-CREATE-ravi-r3 existed in git or locally) · method: whole file read; every deliverable check run with tokens resolved by hand on 18 planted files in /tmp/r2/SCENE-CREATE/t (synthetic compartments/3 shape + two real-shape files derived from work/c3-staging/.../unit-06.json, schema compartments/3, ids B057..B065 incl. B059.1); producer_check and check_types run on a fresh `git archive` of job_types.

## r2 findings — fixed or not
- r2 "jq paths read root, not `.unit.scenes`/`.unit.beats`": FIXED — all four jq checks now read `.unit.*`; real_good.json and real_good_sub.json (real unit-06 shape, after scenes[] migration) pass d1–d4 exit 0.
- r2 "d2 counts lo..hi, cannot take B059.1": FIXED — d2 compares ids `[.unit.beats[]|select(.scene_id==$id)|.id]==$ids`; beat_ids is in instance_fill; B059/B059.1/B060 passes (exit 0), wrong_beats.json refuses (exit 1).
- r2 "no no-dangling check": FIXED — d3 added; dangling.json refuses (exit 1).
- r2 "state unconstrained, two void encodings": FIXED — d1 constrains state to empty|provisional (state_banana exit 1, state_filled exit 1); d4 requires background=="void" (bg_null exit 1). Residual: elements accepts `[]` or `null` (two encodings) and d1 ignores the instance's own `<state>` fill.
- r2 "add diff-scope deliverable": HALF FIXED — d5 is present but its command line does not match the tool: `json_checks.py diff-scope --before X --after Y --paths P` exits 2 (usage) on every file including the good ones; the real interface is positional `diff-scope BEFORE AFTER POINTER` with ONE pointer. Even positional, `/unit/scenes` refuses the correct change (beats' scene_id is outside it, exit 1) and `/unit` passes everything (extra_scene, other_beat_edit exit 0). So extra_scene.json still passes every working check.
- r2 "ready_when adds SCHEMA-CHANGE/SCHEMA-MIGRATE/UNIT-CREATE; name the void producer or drop the branch": HALF FIXED — the three producers are named (producer_check: 96 types, 0 orphans). The void branch is not dropped: inputs and Start still say "or recorded void decision" with no producing type and no field.
- r2 "note path `<lead_inbox>`, side_chats roles only, claim/readback commands": HALF FIXED — d6 path is `plans/hq/<lead_inbox>/...` and side_chats are [builder, reviewer]; steps 1 and 5 still name rules with no command.

## Body steps
step 1: claim fresh-head first-commit-wins before work, ~1 min; rule is right but still no command — `jobs.py claim <instance_id> --by <worker>` exists (jobs.py subcommand list) and should be named, third round this finding stands.
step 2: read unit at source sha, confirm flat scenes[]/beats[], scene_id absent, beats exist in order, ~2 min; correct, and now realistic: on the un-migrated live unit-06 (no `.unit.scenes`) d1 exits 5, so a job started before SCHEMA-MIGRATE fails loudly; but "scene_id absent before" is never re-proved by a deliverable (d5 would, if it worked).
step 3: append entry with id, beat_ids, setting, state, background void, no elements, and tag exactly the beats in range, ~3 min; right shape for S3, but the entry's own `beat_ids` field is unchecked: entry_ids_wrong.json (entry says ["B999"]) and entry_no_ids.json both pass d1 and d2 exit 0, so the scene can disagree with its beats — redundant data with no consistency proof.
step 4: run every deliverable plus planted refusals (wrong range, wrong setting, filled state, empty note), ~1 min; planted list (also review_method) still omits dangling pointer, wrong beats, extra scene and banana state, which are exactly the cases r2 showed passing; list them so the reviewer re-plants them.
step 5: seal touching exactly target_files, remote readback byte-identical, ~1 min; no readback command (`git show FETCH_HEAD:<path> | cmp - <path>`). Steps sum 8 = estimate 8, bucket 10, kill 20: consistent.

## Deliverables (run; scene_id S6-1, setting void-room, beat_ids ["B057","B058","B059","B059.1","B060"] unless noted)
| planted file | d1 entry | d2 ids | d3 dangling | d4 empty | d5 as written | d5 positional /unit/scenes | should |
|---|---|---|---|---|---|---|---|
| good.json | 0 | 0 | 0 | 0 | 2 | 1 | pass — d5 FAILS |
| real_good.json (real unit-06 shape, S6-1 = B057..B059) | 0 | 0 | 0 | 0 | 2 | 1 | pass — d5 FAILS |
| real_good_sub.json (real shape, S6-2 = B059, B059.1, B060, provisional) | 0 | 0 | 0 | 0 | 2 | 1 | pass — d5 FAILS |
| live unit-06 before SCHEMA-MIGRATE (no scenes[]) | 5 | 1 | 5 | 5 | 2 | 1 | refuse — refused |
| dangling.json (B061 → S6-NOPE) | 0 | 0 | 1 | 0 | 2 | 1 | refuse — refused |
| wrong_beats.json (B058..B061 tagged) | 0 | 1 | 0 | 0 | 2 | 1 | refuse — refused |
| range_short.json (B057 untagged) | 0 | 1 | 0 | 0 | 2 | 1 | refuse — refused |
| beats_reordered.json | 0 | 1 | 0 | 0 | 2 | 1 | refuse — refused |
| extra_scene.json (S6-0 added) | 0 | 0 | 0 | 0 | 2 | 1 | refuse — PASSES d1–d4; only a broken d5 "refuses" |
| other_beat_edit.json (B062 text edited) | 0 | 0 | 0 | 0 | 2 | 1 | refuse — PASSES d1–d4 |
| state_banana.json | 1 | 0 | 0 | 0 | 2 | 1 | refuse — refused |
| state_filled.json | 1 | 0 | 0 | 0 | 2 | 1 | refuse — refused |
| wrong_setting.json (kitchen) | 1 | 0 | 0 | 0 | 2 | 1 | refuse — refused |
| filled.json (bg asset + element) | 0 | 0 | 0 | 1 | 2 | 1 | refuse — refused |
| bg_null.json | 0 | 0 | 0 | 1 | 2 | 1 | refuse — refused (one void spelling) |
| duplicate.json (scene twice) | 1 | 0 | 0 | 0 | 2 | 1 | refuse — refused |
| entry_ids_wrong.json / entry_no_ids.json | 0 | 0 | 0 | 0 | 2 | 1 | refuse — PASSES d1–d4 |
| root_shape.json (pre-compartment, scenes at root) | 5 | 5 | 5 | 5 | 2 | 1 | refuse — refused |
diff-scope positional with pointer `/unit` passes every row above (exit 0) — one pointer cannot express "/unit/scenes plus /unit/beats/*/scene_id".

deliverable 1: scene_entry jq — planted-fail: state_banana, state_filled, wrong_setting and duplicate refuse (exit 1), real_good passes (exit 0); misses: it never reads the entry's own beat_ids (entry_ids_wrong passes) and ignores the instance `<state>` value (a provisional instance sealed as empty passes).
deliverable 2: beat_ids_exact jq — planted-fail: wrong_beats, range_short and beats_reordered refuse (exit 1); B059.1 sub-beat range passes; `--argjson ids <beat_ids>` must be filled as a shell-quoted JSON array at mint (bare `B057` → jq exit 2), say so in instance_fill notes.
deliverable 3: no_dangling jq — planted-fail: dangling.json refuses (exit 1); real files pass; correct and unit-wide, good.
deliverable 4: empty_state jq — planted-fail: filled.json and bg_null.json refuse (exit 1); `elements==null` still accepted beside `[]`, pick `[]` only.
deliverable 5: diff_scope — planted-fail: extra_scene.json and other_beat_edit.json must refuse; today the command exits 2 (usage error) on every input, good ones included, so no real instance can seal, and the planted refusals are accidental. Also `<before_file>` is not in instance_fill, so mint cannot resolve it.
deliverable 6: hq_note grep — planted-fail: empty note exit 1, whitespace-only exit 1, missing file exit 2; "x" passes (exit 0), acceptable floor; path now `<lead_inbox>` (fixed).

## Standards
standards: structure S1 (every decision in JSON — entry realises it), S2 (audio only stored time — the scene stores no time, correct), S3 (flat scenes[] and beats[] linked by beat.scene_id — new since r2, the exact rule this type builds; d2 + d3 realise it, d5 must close the "no other change" half); visual V6 (background belongs to the scene, void its invisible state — d4 now enforces one spelling "void").

## Producing types of ready inputs (deps)
deps: PDF-FINAL100 DONE at sha (exists, pdf/PDF-FINAL100.md); SCHEMA-CHANGE + SCHEMA-MIGRATE DONE (json/, exist — and the live unit-06 has no scenes[] yet, so these really gate); UNIT-CREATE DONE (json/UNIT-CREATE.md, exists); "recorded void decision": still no producing type. Since V6 makes void the default empty state and d4 requires background "void" anyway, the PDF-FINAL100-or-void alternative is redundant — drop it, or name ASSET-PLAN with the field it writes. producer_check: 96 types, 0 orphans (it cannot see the prose void branch). check_types: no defect for this file.

## Four lenses
category: correct — atomic JSON readiness, one container per instance, size bucket 10.
video-agnostic: clean — no video names, ids or numbers; side_chats roles only; inbox via `<lead_inbox>`.
compartment: scene — correct; the job also writes beat.scene_id in the same unit file (S3 siblings), so target_paths and the diff-scope check must cover both `/unit/scenes/-` and each tagged `/unit/beats/<i>/scene_id`.
information flow: "assets+PDF->JSON" — it reads the PDF decision and no asset; nearest allowed label, acceptable; Start should say "PDF decision, no asset read".

verdict: change
change: fix d5 to the real tool interface and scope: `python3 plans/core/jobs/json_checks.py diff-scope <before_file> <unit_file> <pointer>` takes ONE positional pointer, so either extend json_checks diff-scope to accept several pointers / a glob like `/unit/beats/*/scene_id` (with a planted test), or split into two checks; add `before_file` to instance_fill; extra_scene.json and other_beat_edit.json must refuse while real_good.json passes
change: d1 also proves `.beat_ids==$ids` on the entry and `.state==<state>` (the instance value), so entry and beats cannot disagree (entry_ids_wrong.json must refuse)
change: drop the "or recorded void decision" branch from inputs and Start (V6 + d4 already make void the empty state), or name its producing type and field
change: steps 1 and 5 name commands: `jobs.py claim <instance_id> --by <worker>` and `git show FETCH_HEAD:<path> | cmp - <path>`
change: step 4 and review_method plant the full list: dangling, wrong beats, extra scene, other-beat edit, banana state, entry/beats mismatch; d4 accepts `elements==[]` only
