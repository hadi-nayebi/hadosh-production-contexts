# REV-U1-SCALEHIDE: Unit 1 "hidden by scale 1e-4"

**Verdict: shortcut.** The fix is written as spec data and proven in plain Python. No Blender was run.

## What FIX1 does
16 animated roots key scale down to 1e-4 to stand for "not here". They cover 12 hierarchies and 65 renderable objects:
- WORDS, NUMBERS, ENGLISH, 1,2,3
- the three turning leaves
- the prompt card with its pencil and dashes
- the Two-possibilities/Echo graphic
- the lamp and rays
- the sign bench
- the Direction head

The objects stay in the render the whole time, about 0.06 px across.

## The professional method (researched)
- **Blender 4.3 manual, Object Properties > Visibility > Show In > Renders** ("The object is able to be in the final render"): https://docs.blender.org/manual/ru/3.6/scene_layout/object/properties/visibility.html. The API property is `Object.hide_render`. Booleans are animatable and key with Constant steps. Keying the visibility icons is standard: https://tutorialscenter.com/blender/keyframes-and-timeline
- **Scale expresses size; visibility expresses presence.** Using scale for absence means:
  - every hidden object is still synced into Cycles every frame;
  - frame checks and gates have to guess "tiny = absent" (the old alpha < .05 / thin-exclude rules);
  - a degenerate near-zero matrix stays in the scene.
- Visibility is not inherited through parenting, which is why each renderable object gets its own channel, or one channel on a collection-instance empty.

## What stays the same
The visible grow (from the 3% dot at launch) and the shrink-away are real motion, so their scale keys stay exactly as the arc specs and FIX1 give them. Only the *absent* frames change: from "scale 1e-4, still rendered" to "hide_render = True".

## The fix
`unit1-build/spec/u1-hide-render.json`: 65 objects, 187 Constant keys, plus mapping notes for the builder:
- linked instances get one key channel on their instancer empty;
- the dictionary leaves get hide_render driven from the `DICT | controls` leaf_n values;
- the 12 old dash objects are replaced by 2 ink-dash strokes that take the card's runs;
- the sign's runs come from U1-ARC-SIGN.

## Proof (`python3 unit1-build/rev_scalehide.py` → PASS)
- The predicted hidden set equals the dump's world-scale-1e-4 set on 1365 object-frame checks. That covers 15 frames in motion (`dump-fix1-dict.json`) and 6 frames (`dump-fix1.json`), with 0 fails.
- The only exception is the sign at f1123–1136, which U1-ARC-SIGN intentionally keeps.
- No frame where an object is visible (scale ≥ 3% dot) is marked hidden.
- While hidden, every object's projected size is ≤ 0.057 px. This upper bound assumes a 3 u largest prop, with camera positions from FIX1 keys, a 35 mm lens and a 36 mm sensor. So taking them out of the render changes no visible pixel.

## Build-session asserts
- `fcurve.evaluate()` on each hide_render channel equals the runs on every frame.
- In a render-visibility listing, the hidden set equals the spec on frames 1, 211, 232, 510, 985, 1113 and 1356.
- Use hide_render only, not hide_viewport, so viewport depsgraph dumps and `kit/eval_state` keep every object for the FIX1 equality proof.
