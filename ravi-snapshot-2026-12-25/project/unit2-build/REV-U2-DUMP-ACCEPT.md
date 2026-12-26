# REV-U2-DUMP-ACCEPT — verdict: SHORTCUT (narrow)

Reviewer a273bd7f, 2026-12-25 05:17–05:20 EST. No Blender, no ffmpeg, no full CI; each test alone under cpu.lock nice 15.

## What holds (reproduced)
- `check_dump.py --selftest` PASS 19/19; real dump `--exclude-clear-copies 297` PASS; per-object proof logic is sound
  (count, duplicates, prefix, counterpart, shared data, props, set equality both directions).
- `run_u2_dump.sh`: `grep -q` cannot self-collide; `RC=$?` captures Blender's rc before the grep. Right.

## Defect: the waiver's claim is false, and the dump silently drops a rendered view layer
- Builder's claim (docstring + script comment): the Clear copies sit on an "excluded Dissolve view layer", "never
  evaluated", "never picture".
- Evidence: reference has TWO enabled view layers, `ViewLayer` and `Under the prints` (dump-FIX1.json scene.view_layers,
  both use=True). `unit2-ravi-v1/work/project/opening/dissolve.py` L19-24: `Dissolve | linked surfaces` is excluded
  ONLY from the live layer; `Under the prints` excludes `Printed surfaces` instead. So the 297 Clear copies RENDER in
  `Under the prints`, which the compositor mixes into the picture (Composite <- MixRGB <- 2 Render Layers; Mix Fac keyed,
  326 keys, 18 intervals f50–2457, max 0.998). All 297 copies are animated (color + hide_render), e.g. walnut roll
  alpha 0->1 f1453–1468, hide_render 1->0 f1467–1468.
- `gen_proof_dump.py` evaluated one depsgraph (the live layer). The second layer's state and the Fac channel are not in
  the dump. Acceptance now PASSes while ~326 frames of the reference's composited picture are outside the dump, with
  a comment saying they are not picture.
- Professional basis: Blender Manual, View Layers — each render layer has its own collection set; "Disable from View
  Layer" removes a collection from THAT layer only; command-line renders render every layer with Use for Rendering
  and the compositor combines them (https://docs.blender.org/manual/en/2.81/render/layers/layers.html ;
  https://irendering.net/save-time-rendering-with-blenders-view-layers-settings/). A render-state acceptance must cover
  every layer that reaches Composite, or name the uncovered layer/frames as its boundary. Claim scope = proven scope
  (worker_ops lesson).

## Right way (redo U2-DUMP-ACCEPT-2, no Blender needed)
1. Correct the claim text in check_dump.py and run_u2_dump.sh: copies are excluded from `ViewLayer` only, render in
   `Under the prints`, composited by keyed Mix Fac.
2. The waiver additionally requires from the inventory: exactly the two layers (`ViewLayer`, `Under the prints`), the
   compositor Mix Fac F-curve present; and it PRINTS (and writes into an acceptance JSON) the Fac>0 key intervals as
   OUT-OF-DUMP frames — the dump's boundary, not a pass.
3. Known-bads: a third enabled layer; no Fac curve while the copies are excluded; extra copy class -> FAIL.
4. Register a verify item for the next admitted Blender session (not a rerun of the whole dump): dump per-layer
   `exclude` flags + `Under the prints` evaluated state, OR U2-COMPARE lists those intervals as intended-difference
   frames whose target is the measured fade curve (C2) — choose and record which.
5. Flag for U2-COMPARE/U2-GEN-BUILD: GEN deletes the 2nd layer (I26); every Fac interval, not just the walnut roll,
   must be accounted for (inventory says only the walnut still fades in v1/FINAL; 18 Fac intervals say the compositor
   still mixes elsewhere — confirm which change pixels).
