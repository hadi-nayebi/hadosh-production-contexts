# U3-GATE-G9-NOARROW-2

Must-fix (REV-U3-GATE-G9-NOARROW): G9 judged Shaft tails / Rod plane only
on drawn-and-grid-drawn frames, so an arrow drawn only where the grid is
absent passed unjudged while the row claimed "all within".

Reproduced before the fix (`reproduce-before.log`): grid f1-6 on hub +
shaft tail 0.05 u off hub f7-12 -> G9 PASS "judged grid origin 6 f; all
within"; same for rod plane z off 0.05.

Fix (`unit3-build/gate_u3_gen.py`, backup `gate_u3_gen.py.before` here;
note a concurrent KIT-SDNA-GEN-BLEND-2 edit to `bboxes_from_blends`
landed in the same file during this job and is not part of this change):
- Shaft tail vs spec hub on EVERY drawn frame; tail vs grid origin
  (u + px) kept on co-drawn frames.
- Rod/Arrowhead B023 plane z vs hub z on every drawn frame.
- Arrow drawn with grid never drawn in range still FAILs by name;
  arrowless grid on/off hub, no-grid-no-arrow chunk, full-unit vacuous
  unchanged.
- Selftest disjoint known-bads: shaft 0.05 off FAIL, shaft on hub PASS,
  rod 0.05 off FAIL, rod on hub PASS.

Proof:
- `selftest.log`: test_gate_u3_gen.py SELFTEST PASS 39/39 (was 35):
  GEN C1 all PASS, GEN c02 arrowless all PASS, c02 grid off hub FAIL,
  v6 G9 FAIL (grid 0.0582 u off hub; tails 0.0202 u off hub / 0.0380 u
  off grid origin), v6 G11 FAIL unchanged.
- `reviewer-probes.log`: work/rev-u3-gate-g9/probes.py 33/33 as expected.
- c02 unit-gate re-record: see `rerecord-c02.log`.

Limits: known_bad_shapes catalogue not run (check() takes dump arrays +
cfg, not a record shape; previous builder named the same limit) — the
synthetic + live known-bads above cover the changed paths; NaN matrices
fail closed at G0. Nothing calls the gate before Blender/build/draft
(grep: only its test and a comment in kit/drawn_opacity.py); compare/pin
untouched.
