# REV-U2-DUMP-ACCEPT-4 — review of U2-DUMP-ACCEPT-4 (check_dump.py, 4th pass)

Reviewer 536cf2d7, 2026-12-25 05:34–05:40 EST. No Blender, no ffmpeg, no kit CI. Each test alone under `flock render-slot/cpu.lock nice -n 15`.

## Verdict: SHORTCUT (narrow — the finite source list is incomplete, and its verify item would not close the gap)

## What holds (rerun)
- `check_dump.py --selftest`: **PASS 57/57**.
- probe3 (REV-3): **0 of 17 misses**. Round-2 probe: 1 of 8 "miss" = "compositor off should pass", now refused on purpose (use_nodes must stay True) — stricter, not a false pass.
- Real dump `fix1 --exclude-clear-copies 297`: **PASS rc 0**, 18 intervals / 326 frames, 6 unproven listed.
- My probe `scratch/rev-dump-accept-4/probe4.py` (sources S1, S3–S8 only, one field changed on the live inventory dump): **17 of 18 correct**. The one "miss" (view-layer `use` = int 1 instead of True) is not real: dump_build writes JSON booleans, and 1 also means enabled. No action.
- Field-by-field against `unit1-inventory/inv_method/dump_build.py`: every DUMPED field that can change Fac, view-layer use or compositor state is on the list (scene.anim, compositor_nodes.anim/types/groups, view_layers, compositor=use_nodes, handlers, sequencer; top-level node_groups is harmless because a group node would break the exact `types` set). S1–S9 are correctly checked.

## The defect — sources NOT dumped that are missing from the list (and from the verify item)
The docstring's "NOT DUMPED" section is meant to finish the finite list. It names only Python side effects and sub-frame Fac. These static, not-dumped settings also change Fac or the composited picture and are neither checked nor named:
1. **A link into the Mix Fac socket.** A linked input ignores its default value (and its F-curve). An RLayers output (e.g. Under-the-prints Alpha) wired to Fac makes Fac non-zero outside the intervals. U2-VERIFY-COMP-LINKS would **not** catch it: it reads `inputs[0].default_value` after frame_set (still the keyed 0) and its pass rule requires the three expected links, not *exactly* three links / `Fac.is_linked == False`.
2. **Node mute** (Mix muted passes Image 1 through; Composite/RLayers mute). Not dumped, not checked in the verify pass rule.
3. **`render.use_compositing`** (Post Processing → Compositing; off = compositor skipped). dissolve.py L47 sets it True — a code fact, not dumped, not in verify.
4. **`render.use_sequencer`** with S8 is fine only while strips are sound-only — covered; but **`render.use_single_layer`** (render only the active layer) and **RLayers `.scene`** (a Render Layers node can read another scene) are not dumped and not in verify.

Live truth is fine (dissolve.py L46–59: three links, Fac keyed, use_compositing True). The claim again reaches further than the proof.

Sources: Blender Manual, Post Processing panel (Compositing / Sequencer) https://docs.blender.org/manual/en/4.0/render/output/properties/post_processing.html ; claim-scope-equals-proven-scope lesson (worker_ops); REV-3 lesson "probe every source that can drive a value".

## Redo registered: U2-DUMP-ACCEPT-5 (build, est 6) + REV-U2-DUMP-ACCEPT-5 (review, est 5)
Docs + verify-item only; no new dump, no Blender now:
1. Add to UNPROVEN (docstring + acceptance JSON) items 7–10: Fac socket link, node mute (all 4 nodes), render.use_compositing, render.use_single_layer + RLayers.scene. Enumerate the not-dumped list from the RNA of the four node types + RenderSettings post-processing fields, and say that is the boundary.
2. Amend U2-VERIFY-COMP-LINKS pass rule: link set EXACTLY the 3 links; `Mix.inputs[0].is_linked == False`; no node muted; RLayers.scene == the scene; `use_compositing` True and `use_single_layer` False on every frame (read after frame_set); depends_on → U2-DUMP-ACCEPT-5.
3. Tests: none possible in plain Python for not-dumped fields; the acceptance JSON test asserts the 10 unproven items are listed.

## Flags (no redo)
- U2-VERIFY-COMP-LINKS depends_on still names U2-DUMP-ACCEPT-3 (superseded) — fold into redo item 2.
- This checker has now had 5 review rounds; the remaining items are all closed by one read in the next admitted session. Stop growing the plain-Python check after this redo.
