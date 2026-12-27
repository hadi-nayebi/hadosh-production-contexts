# REV-U2-DUMP-ACCEPT-5 — review of U2-DUMP-ACCEPT-5 (check_dump.py, final plain-Python round)

Reviewer 5697627f, 2026-12-25 05:38–05:42 EST. Scope fixed by Ravi: only whether the redo in
REV-U2-DUMP-ACCEPT-4.md was done exactly. No Blender, no ffmpeg, no kit CI. Tests alone under
`flock render-slot/cpu.lock nice -n 15` (lock wait ~2 min; work itself seconds).

## Verdict: RIGHT WAY

All three redo items match:
1. UNPROVEN 7–10 (Mix Fac socket link, node mute on all 4 nodes, render.use_compositing,
   render.use_single_layer + RLayers.scene) are in the docstring, the UNPROVEN list and
   dump/fix1-acceptance.json (10 items, verdict PASS, 18 intervals, 326 frames). The not-dumped
   boundary is enumerated from the RNA of the node types + RenderSettings post-processing, with
   use_sequencer noted harmless while S8 (sound-only strips) holds, and Ravi's stopping point written in.
2. U2-VERIFY-COMP-LINKS pass rule: link set exactly the 3 links, Mix.inputs[0].is_linked False,
   no node muted, each RLayers.scene == this scene, use_compositing True and use_single_layer False
   on every frame read after scene.frame_set; its dump list includes mute/is_linked/scene/use_*;
   depends_on repointed to U2-DUMP-ACCEPT-5.
3. Self-test rerun: PASS 59/59, including the acceptance-JSON 10-item test (each key once) and the
   known-bad JSON missing the Fac-link item failing.

Diff vs scratch/check_dump.pre-accept5.py.bak: 40 changed lines, all within the redo — no new
checks, scope not widened. U2-DUMP-ACCEPT..-4 closed superseded by -5 in the same register edit;
register check OK (525 jobs).

Still owed (Ravi): kit CI rerun before the next Blender admission (check_dump.py is hashed as
u2-check-dump). The 10 unproven items close only at the U2-VERIFY-COMP-LINKS read inside
U2-GEN-BUILD — that is the proof, as decided.
