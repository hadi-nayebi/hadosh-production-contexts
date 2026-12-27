# REV-U2-DISSOLVE — verdict: U2-DISSOLVE = right way

Review 2026-12-25 05:52–05:56 EST. Fade layer only (U2-SPEC-2 was landing concurrently;
spec/fades.json judged at sha256 16abc3ef…, mtime 05:44:57 EST, unchanged during the review;
roundtrip.py sha256 9f28561f…). No Blender/ffmpeg/full CI. Probe:
unit2-build/scratch/rev-dissolve/probe.py (read-only, re-runnable).

## What holds (independently recomputed)
- Exactly one event: F-1453-walnut_cover, control `B016 | Walnut cover` (EMPTY), enter
  f1453–1468, path driver, handle 0.333333. Members = 29 = anim `replaced_by=U2-DISSOLVE`
  owners = control's layout children = fades18 `originals_with_alpha_fade`. 17 intervals
  listed no_gen_fade, exact match (frames/kind/status) to fades18's non-real intervals.
  Placeholder file gone, INDEX lists fades not fades-placeholder, intended-differences
  U2-DISSOLVE applied. `kit/fades.check_spec` clean; validate_fades base = [].
- Ramp: all 29 stored colour[3] ramps identical (spread 0), keys 1453→1468 with flat
  handles at span/3 (1448/1458, 1463/1473). fit_handle = 0.333333, residual 1.19e-07 —
  the claimed fit is exact, target is the measured original alpha, not compositor smoothstep.
- GEN opacity (1 − fade_value at fitted handle) vs evaluated dump colour alpha, every
  member, every frame 1–2748: max diff 2.03e-07 (Porcelain pin.043, f1466), inside the
  2e-6 float32 floor. Alpha 0 at f1452/f1453, 1.0 from f1468.
- Known-bads through validate_fades all fail: second event, frames +1, dropped member,
  swapped member, kind exit, no_gen_fade dropped one, wrong control. Handle 0.25 passes
  validate_fades but fails the opacity check in roundtrip main (max diff 0.0261 ≫ 2e-6).
- extract_spec.py re-authors the same layer from fades18.json: asserts exactly one real
  fade, members = control's kept children, identical ramps (spread ≤1e-6), handle fitted;
  recomputed handle/members/no_gen_fade equal the live fades.json. A re-extraction cannot
  resurrect the placeholder.
- Presence: hide layer shows members f1454–2748 (FIX1); key_fade enter keys merge to
  hidden [1,1452], shown from f1453 at alpha 0 — pixel-identical to FIX1, listed as the
  intended difference. Builder side landed during this review (U2-SPEC-2): build_unit
  L5b_fades applies the layer via kit/fades.apply_spec + ensure_fade_material, folds the
  presence merge into the hide plan for verify_hide, and fades_applied_problems fails the
  build if the layer exists unapplied. The builder's "build_unit does not apply fades"
  flag is therefore closed in code; GEN-BUILD must still show L5b log (driven 29).

## Flags (no redo)
- validate_fades does not enforce `path`, `hide_after`, or `measured_alpha`: path
  'instancer' or a wrong measured_alpha would pass F (spec as authored is correct:
  driver, hide_after true, measured_alpha within 4.5e-07 of the ramp). If GEN-BUILD's
  L5b log ever shows path != driver or driven != 29, that is a build defect. Cheap
  hardening for a later spec job: assert path/hide_after in validate_fades.
- curve 'smoothstep' would also pass F; at handle 1/3 it is the identical curve, so
  this is not a picture risk.

Method: one control empty + 1:1 drivers + shared kit fade material is the professional
group-fade construction (kit/fades.py, REV-U2-FADES lesson: reference is the measured
curve of what Hadi watched). No per-object alpha keys remain in GEN (anim channels are
reference-only, replaced_by).
