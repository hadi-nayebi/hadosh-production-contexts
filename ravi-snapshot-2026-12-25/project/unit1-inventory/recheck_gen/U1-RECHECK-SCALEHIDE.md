# U1-RECHECK-SCALEHIDE (Dec 25 2026, ~01:20 EST)

**Verdict: right way.** The GEN grow/shrink scale keys are real motion; absence is carried by Constant hide_render.
The old G-SCALEHIDE (any scale curve starting and ending < 1e-3) was a false positive on correct construction.

Evidence (plain Python, no Blender):
- Per frame 1..1356, every renderable object (mesh/font/curve, ink-dash strokes, linked-instance members via
  their instancer) whose evaluated WORLD scale (smallest axis, parents included) < 1e-3 was checked against its
  hide_render carrier (spec_eval.hide_plan). 55 objects are ever tiny, 56,572 object-frames: **0 visible while tiny**.
- Spec tied to GEN: all 39 GEN scale F-curves equal their spec channels (nkeys, span, min/max, first/last).
- Flagged roots: B004 Prompt card, B006 Two possibilities, B007 Lamp, Direction head, DW | WORDS/NUMBERS/ENGLISH/1,2,3.

New G-SCALEHIDE in recheck.py (scale_hide_check / tiny_frames): (a) GEN scale curves = spec, any hold < 1e-3 at
every key refused; (b) per-frame tiny => render-hidden. Selftest: 1e-4-hold mutation still caught; legit card
grow+shrink PASSES; card text visible f506-510 while card ~0 is caught. Selftest 17/17.
Rerun on dump-GEN.json: 126/126 mapped, G-SCALEHIDE PASS, global fails none; RECHECK still FAIL on one row,
A031 (B004 | A single idea bevel_factor_end: row expects an F-curve on curve data; since U1-SMOKE-CURVE the
curve is driven 1:1 from an object property, so the row mapping needs updating) - outside this job.
