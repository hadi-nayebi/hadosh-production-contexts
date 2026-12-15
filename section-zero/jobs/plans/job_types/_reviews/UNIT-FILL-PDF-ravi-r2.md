# UNIT-FILL-PDF deep review r2 — Ravi, 2026-12-15 (v2)
type: UNIT-FILL-PDF v2 (Noema) · method: whole file + r1 read; every deliverable check run verbatim (tokens substituted) in /tmp/r2-1228 on planted good/bad unit files and panel maps; compartments_core.py unit shape read; producer grep for panel_map across job_types/.

## r1 findings
- r1 "ready_when PDF100 names no producing type": FIXED in form — ready_when now names the depends_on PDF-FINAL100 instance DONE at source sha. But the second input, "approved PDF panel map at sha", has NO producer: grep shows `panel_map` only in this type; PDF-FINAL100's output is a packet + STAMPS row + byte-identical PDF in shared/approved_units, no panel map. The type waits on an artifact nothing mints.
- r1 "no panel-to-field mapping, not sized per scene": HALF. Step 2 now walks panel_map order and sizes by scene_count with a split instruction, but the mapping covers exactly one field (`setting`); background state (the step's own words, V6) is written by step 2 and read by no check, and the split has no threshold, no scene-range fill fields, and no rule for who mints the split instances (scope/target_paths identity changes mid-claim).
- r1 "check_all proves schema only, fields contradicting panels pass": HALF. Deliverable 1 now compares `setting` to the map — on an invented root shape. On a real compartments/3 unit file (`{"schema":...,"unit":{...}}`, scenes inside `unit` per S3) both jq checks exit 5 (`.scenes[]` on null): no real instance can pass. On the invented shape, unmapped scenes and zero scenes pass (below).
- r1 "empty note passes test -f": FIXED (test -s + non-whitespace grep; empty/whitespace exit 1). Note path still not stated to be in target_files, so commit_check can refuse the submit commit as an unlisted file; a one-character note passes.
- r1 "<video_config> unresolved": FIXED by deletion; replaced by `<panel_map>`/`<unit_file>`/`<instance_id>`, all in instance_fill — but panel_map's producer is missing (above).

## Planted runs (commands + exit codes, /tmp/r2-1228)
- d1 good (root-shape scenes, settings match map): exit 0. Setting contradicting map: exit 1 (correct refusal).
- d1 scene id absent from panel_map (`sX`, setting "anything"): exit 0 — unmapped scene is invisible to the check.
- d1 zero scenes (`{"scenes":[]}`): exit 0 — a unit filled with nothing passes; scene_count fill is never compared.
- d1 compartments/3-shaped unit (`unit.scenes`, wrong setting): exit 5 (jq error), not 0/1 — check cannot run on the real file shape at all.
- d1 placeholder scene whose panel DOES name a setting: exit 1 — so a placeholder is only legal where the map setting is null, contradicting the output line ("placeholder citing that panel" where the panel names no *asset* yet; the panel still names the setting). Step 2 as written produces files d1 refuses.
- d2 good named placeholder: exit 0; unnamed placeholder: exit 1 (correct); `placeholder_for: "zzz-no-such-panel"`: exit 0 (cite never resolved against the map); whitespace cite `" "`: exit 0; compartments/3 shape: exit 5.
- d3 note: empty exit 1, whitespace-only exit 1, `x` exit 0, note naming a different instance exit 0.

step 1: claim fresh-head first-commit-wins with claimed_by/at committed before work; the rule is named, no command proves this claim won or refuses a second claimer on the same unit scope.
step 2: per-scene fill in panel_map order is the right grain, but it writes setting AND background state while only setting is checked, the placeholder branch contradicts deliverable 1 (placeholder legal only when map setting is null), and "split by scene range" names no threshold, no range fields in instance_fill, and no minter for the split instances.
step 3: seal, remote readback, one-line inbox note; readback has no command comparing the remote blob to the local seal, and the note is not declared inside target_files.

deliverable 1: jq setting-vs-panel_map — planted-fail: compartments/3-shaped unit exits 5 (check unrunnable on real files); scene absent from map passes exit 0; zero scenes passes exit 0; background state, the V6 decision, is never read.
deliverable 2: jq unnamed-placeholder refusal — planted-fail: placeholder citing a nonexistent panel passes exit 0; whitespace cite passes exit 0; compartments/3 shape exits 5.
deliverable 3: hq note test -s + non-whitespace grep — planted-fail: one-character note `x` passes exit 0; note naming another instance passes exit 0; note path not in target_files.

standards: structure S1 (every decision in JSON; the fill is that decision) and S3 (flat scenes[]/beats[] inside the unit — the checks read root `.scenes`, violating S3's own shape); visual V6 (background belongs to the scene, void is its invisible state — step 2 writes it, no check reads it) and V1 (local-space grammar a setting must not contradict); no check reads any of them beyond the single setting string.
deps: PDF-FINAL100 produces the approved PDF at sha but no panel_map — a producer (PDF-FINAL100 output extension or a PDF-PANEL-MAP step in UNIT-JSON) must emit {scene_id: {panel_id, setting, background_state}} at sha; SCENE-CREATE/UNIT-CREATE produce the unit file with scenes to fill; UNIT-TRANSITION and UNIT-STAMP80 consume the filled unit.
lenses: category — atomic fill, correct shape, 9/10/20 sizing credible only with a real split rule; video-agnostic — clean of video names, but side_chats [Execute, Reviews] are team lane names, TEMPLATE requires roles [builder, reviewer]; compartment — unit is right, yet the checks address root paths instead of unit.scenes[], so the compartment contract is broken in the proof; information flow — `assets+PDF->JSON` overclaims: no asset input exists, the flow is PDF->JSON, which is not in the agreed FLOWS list (lead decision: add the label or keep assets+PDF only where assets truly enter).

verdict: change
change: 1. Name a panel_map producer: PDF-FINAL100 (or UNIT-JSON) emits the panel map {scene_id: {panel_id, setting, background_state}} at sha; ready_when names that artifact DONE at sha, not "panel map present".
change: 2. Fix both jq checks to the compartments/3 shape (`.unit.scenes[]`) and make them total: every scene id in the map exactly once, scene count == scene_count, background state compared to the map, placeholder_for resolved to a real panel_id in the map (non-whitespace).
change: 3. Resolve the placeholder contradiction: placeholder means asset missing, setting/background still filled from the panel; d1 must accept state=placeholder with setting == map setting.
change: 4. Give the split rule a threshold (scenes per instance from standards or bucket math), scene-range fields in instance_fill, and name OPS-INSTANCE-CREATE/UNIT-JSON as the minter of split instances before claim, never mid-claim.
change: 5. side_chats [builder, reviewer]; note path in target_files with instance-id grep; claim/readback commands named; info_flow label settled with the leads.
