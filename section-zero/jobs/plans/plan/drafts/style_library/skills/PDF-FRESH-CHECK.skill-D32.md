# PDF-FRESH-CHECK skill — DRAFT D32 rewrite of plan/drafts/PDF-FRESH-CHECK.skill-D31.md (Ravi worker 2026-12-16 ~13:35 EST; Noema's view owed; not injected)
> Format and lint as in PDF-LEGIBILITY.skill-D32.md. Examples injected beside it: category pair for the unit's space + contrast pair.
> Known answers: unit-04/fresh_status_v7.json and unit-05/fresh_status_v7.json, done 1.0 off [] on the stamped shas.

## Decisions
- decision: every panel is one generated comic/collage image style from one stable prompt, with hand-lettered balloons. std: V5
- decision: a page holds at most four panels in a 2x2 grid. std: V7
- decision: every local space is one object with thirteen arrows; all 13 labelled on first appearance, 5-8 later. std: V1
- decision: real 3D geometry; no 2D fans, flat planes or pretend depth. std: V2
- decision: in local views arrows are straight and start at the local origin; they may look bent only in the global / fourth-dimension view. Hadi 2026-12-14 14:26
- decision: axes, grid and concept arrows differ clearly in colour family and line weight. Hadi 2026-12-14 14:26
- decision: local maps carry a grey XY grid that fades with distance. Hadi 2026-12-14 14:26
- decision: units 1-4 are the workshop; from Unit 5 the film stays in computer space and returns to the workshop only in Unit 14. Hadi 2026-12-13 07:13

## Floors
- floor: never score a stamped anchor below 1.0 silently; a low score is a rubric fault or a defect shown to Hadi with its page. bad: plan/calibration/legibility_v10_anchor_proof.py
- floor: no PASS line without concrete nouns (object, count, colour, place on page); "looks good" is refused. bad: plan/drafts/style_library/bad/assemble-u12-r1-2.png (scored ~30 against the approved kind, Ravi 2026-12-16 13:00)
- floor: reject a pretty panel that does not show what the narration says. bad: plan/drafts/style_library/bad/u06v4-hadi75-02.png (Hadi 75, context/units/unit-06/HADI_FEEDBACK_20261214-1426.md)
- floor: reject arrows that bend or start off the origin in a local view. bad: plan/drafts/style_library/bad/u06v4-hadi75-02.png
- floor: reject a device that is a flat grey strip placed over the arrows. bad: plan/drafts/style_library/bad/u06v4-hadi75-02.png
- floor: reject photo/stock-render panels with typed captions and no balloons; that is not the film's comic kind. bad: plan/drafts/style_library/bad/assemble-u12-r1-2.png
- floor: never count an arrow brief as met without counting the heads. bad: PDF-PANEL-IMAGE R5 both sides sealed ~18 arrows against a thirteen-arrow brief
- floor: when unsure, never soft-PASS; FAIL with the reason so RAISE10 sees it. bad: PDF-ASSEMBLE half-built U8-U14 passed checks while the kind was wrong (CALIBRATION_MAP.md)

> Refused from D31 as variation-narrowing (1): "Style continuity is judged against the approved units: forms that recur
> (arrows, axes, house-tip map, slot machine) keep their approved shape". It tells the checker to fail anything that differs
> from the approved look. What is real in it is kept as sourced decisions (V1, V2, Hadi 14:26 arrow/grid/palette); the slot
> machine look is NOT decided yet (Hadi picks from SLOT_OPTIONS_collage), so nothing may bind it.
> Calibration rule (anchor + half-built run before graduation) is process: proposed to the type body / CALIBRATION_MAP.
