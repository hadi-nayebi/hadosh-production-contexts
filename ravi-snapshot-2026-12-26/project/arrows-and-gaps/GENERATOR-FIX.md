# Generator fix: arrow standard at the source (Units 5/6)

Build worker, Dec 23, 2026, about 14:55–15:01 EST (~6 min of the 40 min estimate). Copies only: no delivered file, unit scene or kit file was changed. kit/arrows.py was not edited; a second worker owns it.

## What changed (patched copies in `arrows-and-gaps/work/generators/`)
Layout mirrors the Unit 6 project, so both generators run as they do in production. `unit-05/` holds copies of the Unit 5 .py/.json files, with assets, actions, light and stems symlinked to unit5-ravi-v1. `unit-06/` holds the Unit 6 builder copies. `production.py/.json` sit at the top.

- **`unit-05/arrow_hook.py` (new, about 40 lines, no maths):** groups the baked arrow objects and calls the kit. It uses `arrows.baked_groups`, a `CameraTrack`, `group_ref_depth` per family (boats, house, mean; mean shares the boats reference) and `upgrade_baked_arrow` with the Mean outline extras. Every number comes from kit/arrows.py: real-world thickness shared per group with the 0.6–1.8 clamp, the head ratios, the base and shaft floors, the head ≤ ½-arrow and base ≤ 30 px caps, and shaded mode (`flat=False`).
- **`unit-05/stage.py`** (shared by Units 5 and 6): new `arrow_standard()`, called inside `save()` right after the per-frame tracks are baked. `ARROW_STANDARD=0` switches it off, for comparison only.
- **`unit-05/build.py`:** TEST (sampled-frame) path also calls `s.arrow_standard()`. New `NORENDER=1` saves the sampled scene instead of rendering it.
- **`unit-06/build.py`:** calls `s.arrow_standard()` after its bake loop, so it covers both the full build and TEST. Same `NORENDER` option.

Because the hook calls the kit, the generators pick up the away-arrow fix automatically when it lands in kit/arrows.py. No second copy needs updating.

## Proof: patched generator vs the converter output (`u5-after.blend`, `u6-after.blend`)
Generator frames are Cut 16 numbering. The delivered scenes are re-timed (Unit 5 +6 @821, +4 @1439; Unit 6 +17 @365, −11 @1613), so I compared mapped frames. The tool measures on-screen start/end points and widths of every arrow part (`measure_arrows.py`, `cmp.py`).

| Comparison | Frames (generator → delivered) | Parts | Worst difference |
|---|---|---|---|
| Unit 5 patched generator vs u5-after | 1284→1290, 1790→1800 | 26 / 442 | **0.001 px** |
| Unit 5 patched generator vs u5-after (Mean arrow + outlines) | 2300→2310 | 30 | **0.000 px** |
| Unit 6 patched generator vs u6-after | 1393→1410, 2184→2190 | 28 / 26 | **0.000 px** |
| Control: unpatched generator vs delivered v1 RETIMED | same | same | 0.001 / 0.000 px |
| Sanity: patched vs unpatched generator | same | same | 17.9–24.7 px (Unit 5), 11.7–21.6 px (Unit 6) |

The `flat` flags match too: 0 mismatches. kit/arrows.py was unchanged during the test (19:52 UTC, no CHANGELOG yet). Once the away-arrow fix lands, u5/u6-after are stale and new diffs against them are expected, not bugs.

## Important for the rollout
- **Re-running the generator does NOT rebuild the delivered Units 5/6.** Its code is byte-identical to Cut 16. All Ravi v1 changes (fastedit worker edits, leader fades, label grows, re-timing) were made in the .blend files, not in the code. A regenerated scene is Cut 16 timing and content plus standard arrows. So the generator fix protects future rebuilds, for example Unit 7, which continues this computer space. It is not the Cut 17 route.
- **What the Cut 17 rollout runs:** the kit converter (`tools/apply_arrows.py baked`, same kit functions, same grouping) on copies of `Direction-05-Ravi-v1-RETIMED.blend` and `unit-06/Direction-06-Ravi-v1-RETIMED.blend`, after the away-arrow kit fix lands. Then render. Plan on about 28 s and 15 s to apply.
- **Keep one copy of the grouping logic.** The family grouping now exists in both `arrow_hook.py` and `tools/apply_arrows.py`. Recommend apply_arrows import `arrow_hook.apply` once the other worker is done with the tools, so there is one copy.
- **Promote the patch** to the production generator sources (the unit-05 folder shared by Units 5/6 in the next cut package) in the Cut 17 publish, so the repo code carries the rule.
- **Not done:** a full 3,075-frame generator rebuild. Only sampled frames were run (about 15 s each). Arrow groups that are absent at the sampled frames are not created, so the TEST runs show 13–14 Unit 5 and 27 Unit 6 groups, against the converter's 14 and 28.

## Files
- Patched generators: `arrows-and-gaps/work/generators/unit-05/{arrow_hook.py, stage.py, build.py}`, `arrows-and-gaps/work/generators/unit-06/build.py`
- Tools: `arrows-and-gaps/work/generators/measure_arrows.py`, `cmp.py`
- Test scenes: `arrows-and-gaps/work/generators/out/` (u5-std, u5-old, u5-std-mean, u6-std, u6-old)
- Measurements: `arrows-and-gaps/work/generators/measure/*.json`
