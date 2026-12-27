# KIT-EVAL-FCURVE-EXACT — code-done evidence

Cause (register): `eval_fcurve` cast f to float32 but compared against
unrounded float64 key x with a 1e-8 exact window, returning NaN where
Blender returns a value (U3 cam rig had to offset remap keys half a frame).

Blender reference (archived fcurve.c monolith, same function split into
fcurve.cc in 4.3; 4.3 text not retrievable here, values named as such):
`fcurve_eval_keyframes_interpolate` exact-matches via
`binarysearch_bezt_index_ex(..., 0.0001, &exact)` — 0.0001, not 0.001
(comment: 0.001 too coarse T40332, 0.00001 too fine T39207); exact returns
that key's value; following key within eps=1e-8 returns its value;
findzero failure only debug-prints, cvalue stays initial 0.0f.
IS_EQT(a,b,c) is |a-b| <= c. Insert threshold 0.01 is separate, untouched.

Fix (`kit/sparse_keys.py` eval_fcurve + `_binarysearch_bezt_index_ex`,
regression checks in `kit/selftest_sparse_keys.py`; report-tier, freeze
held, pins/manifests/delivery untouched):
- Key co/hl/hr evaluated as float32 (BezTriple vec), f float32.
- Exact window 0.0001 via Blender binary-search semantics (which key wins
  when two are in window = Blender's), eps 1e-8 following-key check kept.
- Findzero failure returns 0.0, never NaN.
- NaN only where Blender undefined: non-finite/non-numeric f or coords,
  unsorted keys. Bool/string coords refused (NaN), numpy scalars accepted.
- Flat-handles shortcut before correct_bezpart, Blender order.

Proof:
- Known-bad first (`before.log`, rc 1, 8 failures): float64 key x sampled
  exactly -> NaN; exact window inside interpolated; CONSTANT following-key
  missed; endpoint y not float32; findzero failure NaN; f=inf -> last y;
  key y=inf -> inf.
- After (`proof.log`, rc 0, under cpulock): probe 17/17 PASS +
  `kit/selftest_sparse_keys.py` SELFTEST PASS (58 checks, enumeration
  2866 spec key sets / 19674 keys). Probe re-run right before code-done,
  diffed identical.
- Consumer (`consumer.log`): Unit 2 frames 1-2748 and Unit 3 frames
  1-4084 dolly+aim all finite, 0 non-finite.

Named limits:
- 4.3 fcurve.cc text itself not retrieved; threshold/eps/failure value
  from archived fcurve.c of the same function + register statement.
  Reviewer may confirm against 4.3 source/empirical Blender.
- Exact window is absolute in curve units: percent-scaled remap snaps
  within 1e-6 of a 0..1 key, 0..1-domain eval within 0.0001, so scaled
  vs 0..1 composition holds only up to the snap (sampled max 5.83e-05,
  dense max 1.66e-04 at d=0.0001); selftest bound updated 2e-6 -> 2e-4
  with basis. Consumer domain alignment (spec_eval remap in 0..1 vs
  Blender percent curve) is follow-up KIT-REMAP-EVAL-DOMAIN, between
  units; Unit 1/2 rig landing/identity proofs unchanged and passing.
- Easing interpolation modes and LINEAR extrapolation slope unchanged
  (pre-existing, outside exact/findzero boundary).
- Findzero failure branch is defensive: 500k random in-segment shapes
  found no solver failure; branch tested by forcing solver failure.
