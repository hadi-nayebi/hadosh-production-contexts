# Arrow standard: measured numbers (build worker, Dec 23, 2026)

Kit: `kit/arrows.py`. Selftest: `kit/selftest_arrows.py` (23 checks, all passing). Proofs: `proof/`.

## Before → after (head length/width relative to shaft, and on screen at 1280×720)

| Construction | Before | After |
|---|---|---|
| K1 Units 3/4 `plane.arrow` (map vectors, B023 history, speed axis, suspended cones) | cone 0.077 × 0.062 on a 0.018 shaft: 4.3× long, 3.4× wide; ~18–20 × 13.5–15 px (inventory) | cone 0.154 × 0.124 (2×), rebuilt at 32 sides about the same apex: 8.5× long, 6.9× wide; ~37 × 28 px |
| K4 Unit 5 rays, frame 1800 | heads 21–33 px long, 12.5–20.5 px base (shafts ~2 px) | 38–50 px long, 23–30 px base (capped at 30 px, ≤½ the arrow on screen) |
| K5 Unit 6 fleet rays, frame 1410 | 16.6–23 px long, 11.5–16 px base | 29.5–43 px long, 20–30 px base |
| K6 Unit 5 bend arcs | chord radius = shaft radius (px-constant) | same factor as their own head and shaft, so no seams |
| K2 Unit 2/3 B016 "Right means larger" | 9.4× shaft, ~55 px | unchanged (already meets the standard) |

World-constant factor per arrow (Units 5/6, whole unit): Unit 5 k = 0.87–1.26, Unit 6 k = 0.82–1.27. In the delivered shots, arrows shown together sit at similar depths, so the change mostly shows on arrows that point toward or away from the lens. The b1 proof shows it plainly: the old rule makes the toward arrow thin at its tip and the away arrow thick, which is inverted. The new rule reverses that.

## Timings (Dec 23, 2026, VM)

- Apply the converter to a whole unit: Unit 5 about 28 s, Unit 6 about 15 s (CameraTrack plus dense per-frame rewrite), Unit 3 about 2 s.
- One proof frame: about 1–2 s with the light renderer. A tray frame through render.py takes 10–15 s (backdrop plus fast pass).

## Addendum: b1 review fix (build worker, Dec 23, 2026, about 15:10 EST)

**The problem (REVIEW.md):** in b1, Unit 5 frame 1290, the arrow pointing away from the camera ended in a 10–12 px round lump. Seen from behind, a cone shows only its round base, so it read as a dot.

**What changed in `kit/arrows.py`** (a changelog at the top of the file lists every new function and parameter):
1. **Visible-length floor.** When an arrow points almost at or away from the camera, the cone is lengthened backwards from the fixed tip until it shows on screen at least as long as its base is wide, and at least 14 px. The width is unchanged, so an arrow going away still gets thinner. The half-the-arrow ceiling still holds. If an arrow is so end-on that the rule cannot be met, the code records `met False` instead of faking it, and that becomes a per-scene call. Function: `view_fit_head_length`. It is used by `arrow_3d(view=, frame=)` and by `upgrade_baked_arrow(view_fit=True)`.
2. **Darker back of the cone.** A disc 30% darker than the head, in the same colour, sits on the cone's base. It shows only while the arrow points away, fading in as the facing value goes from −0.35 to −0.60. Functions: `add_base_cap` and `bake_base_cap`.
3. **Glow cap on heads pointing at the camera.** Bloom eases down to 0.30 as the facing value goes from 0.60 to 0.90. The colour is never changed. Functions: `capped_bloom` and `bake_bloom_cap`. This is code only, with no new proof.
4. **Overlapping heads.** For each frame, of any two heads that overlap on screen, the smaller one shrinks about its own tip until the two at most touch, never below an 11 px base. Functions: `overlap_factors` and `separate_baked_heads`. It is wired into `tools/apply_arrows.py`, once per arrow family. This is code only, with no new proof.

**Selftests:** `selftest_arrows` now passes 37 checks (it was 23; 14 are new: visible length, the cap showing only when pointing away and 30% darker, the glow cap, tip unchanged, an end-on dead arrow flagged honestly, overlap shrink to touching, and the baked separation keeping the tip). The kit `selftest` still passes 21 checks and `selftest_labels` 30.

**b1 re-render** (one frame, `-t 2`, about 5 s, light renderer, on a throwaway copy built from `work/u5-demo.blend`; nothing saved):
| Arrow | facing | Head before fix (v1) | After fix (v2) |
|---|---|---|---|
| Away (tan, top) | −0.89 | round lump, ~10–12 px | cone ×1.73 longer: visible length 16.5 px = base 16.5 px, pointed tip, darker base disc |
| Toward (mint, bottom) | +0.76 | 20 px cone | ×1.22 longer (26.6 px visible = base), glow 0.40 → 0.35 |

Files: `proof/b1-unit5-3D-toward-away-f1290.png`, `-phone.png` and `-zoom.png` (the "AFTER" side is v2; "BEFORE" is still the film's old rule). The old proof is kept as `proof/b1-v1-*`. Raw frame: `work/raw/u5-demo-v2-f1290.png`. Script: `tools/demo_toward_away_v2.py`.

**Phone verdict (390 px wide):** the away arrow now ends in a small pointed tip, not a round dot: it reads as a direction, but it is the smallest head in the frame (about 5 px on the phone). At full size and zoom it is clearly a cone. If Hadi wants it bolder, there are two options. One is to raise the floor from 14 to about 20 px (film-wide). The other is to turn that one arrow or the camera a few degrees in the scene (per scene).

**Not yet proven:** the glow-cap keys on an animated `["bloom"]` property, and the overlap shrink on real Unit 3/5/6 frames. Both get checked in the rollout renders.

## Addendum, Dec 23, 2026 (~15:13 EST): overlap rule extended to the Units 3/4 tray arrows

**Why:** review of proof a (`proof/REVIEW.md`): on Unit 3 frame 2700 the houseboat and speedboat heads merged into one blob on a phone, and kayak/canoe nearly touched. The Units 5/6 overlap rule did not cover tray cones.

**Rule (kit/arrows.py, `separate_tray_heads`, `overlap_factors_tri`):**
- Overlap is tested on each head's true screen triangle (tip + two base corners), not the round footprint used for Units 5/6. Reason: parallel heads side by side would otherwise be shrunk for an overlap that isn't there (selftest proves the round test raises that false alarm, the triangle test does not).
- The tip never moves. The smaller head gives way about its own tip until the two heads are **one phone pixel apart** (3.3 px at 1280×720 = 1280/390). Reason: 1 px at 720p vanishes at phone width and the heads still read as one blob.
- **Equal heads (within 10%) both give way alike.** Reason: the pairs that collide here are pairs the narration compares (houseboat/speedboat "pointed the same way"; canoe/kayak); shrinking only one would make one boat's arrow look less important.
- Never below the 11 px base floor. If two heads still overlap with both at the floor, nothing is faked: the pair is reported `unresolved` and needs a layout nudge in that scene.
- Tray cones are static meshes, so the converter samples every 6th frame of the unit, takes each head's worst-case factor, and shrinks the cone mesh once (stable in motion; keys, parent, material untouched; `obj['arrow_overlap_k']` records it).

**Unit 3 result** (fresh run from `Picture-03-Ravi-v2.blend` → `work/u3-after-v2.blend`, log `work/u3-after-v2.blend.arrows.json`): 14 cones upgraded as before; only two pairs changed, none unresolved.

| Pair | Factor | Head base at f2700 | vs old film head (~14 px) |
|---|---|---|---|
| houseboat + speedboat | 0.612 each | ~18 px (was 29.8 in proof a v1) | ~1.3× |
| canoe + kayak | 0.904 each | ~24.5 px (was 27) | ~1.75× |
| all other cones | 1.0 | 27–30 px | ~2× |

**Proof a re-rendered** (one frame, Unit 3 f2700, `render.py 3 --scene work/u3-after-v2.blend`, -t 2, 29 s): `proof/a-unit3-2D-map-arrows-f2700.png`, `-phone.png`, `-zoom.png` (zoom now covers both pairs). Old proof kept as `proof/a-v1-*`. Raw frame `work/raw/u3-after-v2-f2700.png`; phone-size close-up old vs new, ×6: `work/raw/phone-tray-v1-v2.png`.

**Phone verdict (390 px):** houseboat and speedboat now read as two separate pointed heads with tray between them (v1: one blob). Canoe and kayak are separate. Trade-off, stated plainly: the houseboat/speedboat heads are only about 1.3× the old size, visibly smaller than the other doubled heads on the same map. Their tips are 24 px apart and nearly parallel, so two doubled heads physically cannot fit there without moving a data point.

**If Hadi wants that pair at full size**, the minimal options (no data point moves):
1. Per-frame shrink instead of one worst-case factor: key the cone scale so the pair is only reduced on frames where the camera is wide enough for them to collide, and stays doubled when the camera is closer (e.g. Unit 3's "pointed the same way" moment if it is framed tighter). Code change in the converter only.
2. Frame-specific camera: frame that moment a little tighter so the doubled heads fit.
Shortening or moving either arrow is not an option: the tips are data.

**Converter cost:** the tray pass now takes ~112 s on Unit 3 (was ~2 s), because it steps every 6th frame of 4,145 for the camera. Acceptable for a one-time rollout run; `step=` can be raised if needed.

**Single copy of the Units 5/6 grouping:** `tools/apply_arrows.py baked` now imports `apply()` from `work/generators/unit-05/arrow_hook.py` instead of carrying its own grouping. `arrow_hook.apply()` gained `separate=True`, which runs `separate_baked_heads` per family, so generator rebuilds and converted scenes now get the same overlap separation (before, the generator hook had none). The baked converter has not been re-run in this job; run it on fresh copies of the Unit 5/6 scenes in the rollout.

**Selftests:** `kit/selftest_arrows.py` 44 PASS (37 before + 7 tray-overlap checks: triangle gap, the real Unit 3 pair giving way alike to one phone pixel, floor kept, unequal heads, no false alarm on parallel heads, unresolved reported not faked, Blender cones shrunk about the tip with material kept). `kit/selftest_labels.py` 30 PASS, `kit/selftest.py` 21 PASS.

**Not done:** no Unit 4 render (Unit 4 tray cones use the same converter path and will get the same rule in the rollout).
