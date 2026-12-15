# UNIT-FILL-PDF deep review r4 — Ravi, 2026-12-15
type: UNIT-FILL-PDF v4 (Noema) · method: whole type + r3 read; deliverable jq inspected against planted panel logic

## r3 change lines vs v4
DONE: PDF-FINAL100 panel_map ready_when, panel_fields exact scene set + setting/background_state match, placeholders_named citing panel, split-by-range sizing. Visual fields beyond setting/background unproven.

step 1: Claim fresh-head first-commit-wins claimed_by/at — guarded.
step 2: For each scene in panel_map order set setting/background, placeholder with placeholder_for where no asset, split if bucket exceeded — executable and sized.
step 3: Seal, remote readback, one-line note — generic.

deliverable 1: panel_fields scene count/id set/setting/background_state vs map — strong exact match; planted-fail: scene visual/elements/state filled with invented assets passes, only two fields compared while output claims every scene/visual field matches or placeholder.
deliverable 2: placeholders_named placeholder_for in map keys — planted-fail: placeholder_for citing a different scene's panel passes (key exists in map), citation need not be its own panel; non-placeholder scenes with empty visual pass both checks.
deliverable 3: hq_note container note --keys result — planted-fail: result: x passes exit 0.

standards: visual V1 panel setting/background, structure S1 scene compartment; threshold/scene_range fills unused by checks.
deps: PDF-FINAL100 DONE panel_map producer; SCENE-CREATE unit scenes producer; BEAT-VISUAL-ADD consumes filled scenes/placeholders.

## Four lenses
category: atomic builder json bucket 10 with split rule; one unit fill fits.
video-agnostic: panel_map tokens generic.
compartment: unit correct, scenes inside.
information flow: assets+PDF->JSON right; panel -> scene flow proven for two fields only.

verdict: change
change: panel_fields also proves state/visual: filled scenes cite mapped panel asset or state placeholder citing own panel id (placeholder_for == own scene's panel), invented visual plant refuses
change: threshold/scene_range either used by a check/split rule with numbers or dropped from instance_fill; note words gate
