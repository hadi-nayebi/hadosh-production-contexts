# LAYER-B067-1-R2 report (row 14443-R, 2026-12-14 02:32 EST, dispatcher worker)

STATS: gaps_closed=0 json_writes=0 plan_ready=no stills=3 (390x218) validator_compartments=0e/0w validator_scene_nosmooth=0e/48w github_calls=0 enqueued=0

## Base measured
- Staging copy work/33458-pristine; target system/scenes/section-zero/b066-071.json git blob
  8796fa1ed304df4fc331cc5d9c7b0adc3da4b67f = stage state.json rem blob for that path (current;
  root in that copy is pre-row-19313, which touched only B079/B079.1 pauses + root cache, after B067).
- B067 compartment: timing.src [507.479564, 514.033772], dur 6.554208 s, derived film start
  S=508.969251 (scene_sequence resolve; no absolute film second stored in the fragment).
  Beat-local join = local 0.000 (film 508.969251, content 507.479564, root-clock node 499.746231
  = b067-void time[0] exactly). Beat-local midpoint = local 3.277104 (film 512.246355,
  content 510.756668, node 503.023335, inside b067-void [499.746231, 504.920835]).
  Old spec equivalents: join 447.978274 / midpoint 450.565576 in the pre-compartment clock.

## Stills (390x218, review.py --scale 0.3046875 --no-overlay --no-audio, warm server)
Delivered as local files (binary; not in the text commit):
- work/14443-r/b067-join-390.png — exact join, film 508.969251. sha256 9a62d1854902ca97b3f29c13b31b55e7418012a97993a0a873dc3625bb10d505
- work/14443-r/b067-prejoin-390.png — film 508.869251 (0.1 s before join). Byte-identical sha256 to join still.
- work/14443-r/b067-midpoint-390.png — midpoint, film 512.246355. sha256 cf335f65a440ae7abd6655bf6c3868b435504a5cfaee283a3a16b021558a7d1b
- work/14443-r/b067-section.mp4 + b067-section-contact.png — B067 section at fps 2 (13 frames).

## What the stills show (checked by eye)
- Midpoint: computer-void background IS present (dark blue-black, corners ~(1,4,7)-(5,11,13),
  mean RGB 15.9/20.7/22.0), carried flat homes map, '?' chip, stone manor prop top-right,
  timber-cabin label dimmed lower-left, skeleton caption text overlaid centre.
- Join (and pre-join, identical): NO void visible — B066 skeleton caption card on pure black
  (corners 0,0,0), held across the join. Section contact sheet: frame local 0.0 = B066 caption
  on black; local 0.5 onward = void + map. Cause in JSON: skel-cap-b066 node time ends
  499.996231, i.e. 0.25 s of content time after b067-void starts (499.746231), and the opaque
  caption card covers the void/map at the join. So the b067-void node itself starts exactly at
  the beat join, but the visible join is a black caption hold, not a seamless void.
  This row is proof-only (json_writes=0 per job); the caption-overlap fix belongs to a
  LAYER/caption row, not silently patched here.

## Unit 7 PDF panel comparison
- Panels P3/P4 (unit-07-storyboard-v4.pdf; lettered art out/lettered/p03.jpg, p04.jpg;
  desc_v3.json panels 3-4, VISUAL_NARRATION_v4.md B067): TARGET new visual — 13 lit 3D tube
  arrows opening round a glowing local origin on a dark void, timber cabin + stone cottage
  side by side lower-right, shared label "both: 48 sq m, 75 yr", '?' chip beside the pair in P4.
- Match (this row's layer, background): dark void background present at midpoint, same family
  as panel void; '?' chip present by midpoint.
- Mismatch (foreground, NOT LAYER-B067-1): film today is the flat carried homes map (thin rays,
  stone MANOR 284 sq m/135 yr top-right, no stone cottage, no shared 48/75 label, no incoming
  house bundle, skeleton caption text across centre) vs panel 3D arrows + cottage pair.
  VISUAL_NARRATION_v4.md itself marks P3/P4 TARGET / not yet in film. Background layer proof
  does not close the foreground gap.

## Validators (on the staging copy above)
- tools/validate_compartments.py root: exit 0, "COMPARTMENTS 0 errors, 0 warnings"
  (195 beats, duration 1200.782607). work/14443-r/validate_compartments.txt
- tools/validate_scene.py --no-smooth root: exit 0, "SUMMARY 0 errors, 48 warnings".
  work/14443-r/validate_scene_nosmooth.txt
- tools/validate_scene.py (full, with smoothness): crashes in tools/scene_motion.py:78
  TypeError unhashable list before printing a summary — pre-existing on this staging copy,
  not B067-specific; recorded honestly, not hidden. work/14443-r/validate_scene.txt

## Claims
1. 390px join + midpoint stills rendered from current staging b066-071 (blob = stage rem),
   beat-local join/midpoint derived above — src: work/14443-r/*.png sha256 above.
2. Midpoint void present; join visibly black B066 caption hold (caption node overlaps void
   start by 0.25 s content time) — src: stills + b066-071.json node times.
3. Panel P3/P4 comparison: void family matches; foreground is flat map vs TARGET 3D pair —
   src: unit-07 out/lettered/p03.jpg, p04.jpg, VISUAL_NARRATION_v4.md B067.
4. Validators 0 errors (compartments 0/0; scene --no-smooth 0/48; full scene smoothness crash
   noted) — src: work/14443-r/validate_*.txt.
5. Duplicate row 3277-R carries the same proof and says dedupe against this row; this report
   is the single proof for both. gaps_closed=0 json_writes=0 until a different worker verifies
   still+panel (L-488).
