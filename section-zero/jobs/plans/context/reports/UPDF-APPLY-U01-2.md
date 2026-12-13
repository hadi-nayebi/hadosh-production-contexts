# UPDF-APPLY-U01-2 producer report (row 7170, 2026-12-12 22:12 EST)

Change (JSON only, resumed edit verified vs pristine, not redone): `system/scenes/section-zero/b001-005.json`
group `writing` no longer has a `clock`; the clock is folded into its subtree keys/spans by exact
inverse, so JSON key time = screen time. Cue-referenced times resolved to folded numerics:
fork-upper/option-upper 19.3966 (19.40±0.02), fork-lower/option-lower 19.4880 (19.49±0.02),
writing-angle 16.5207–19.7133, junction-ring move 16.7179–19.7133, ring glow rise 19.9281–21.8933.
Root cues untouched. Blob 68a42f5 → 37b5c68.

Checks (measured):
- Identity render 14.1–23.9 s: frames 423–717 @30 fps, 295 frames, 1280×720 PNG, cold,
  render_slot heavy, venv-capture python. Before (pristine) vs after (edited) 295/295 md5-equal;
  list md5 743b533fa344e5eef41bb644b760a1aa both, 165 distinct frames.
  Evidence: plans/jobs/UPDF-APPLY-U01-2/before.txt, after1.txt, render2.log.
- Offsets (plans/jobs/UPDF-APPLY-U01-2/offsets.md, re-run 22:12): writing-angle +0.421→+0.0000,
  junction-ring +0.461→+0.0000, option-upper +0.567→+0.0000, option-lower +0.530→+0.0000.
- Equivalence: 1,380,000 samples, 0 span/frame mismatches, max |diff| 7.05e-08 (equiv.txt).
- Validator --no-smooth: sorted output identical to pristine (41 lines; 1 old ERROR missing
  B044_ravi.wav, 0 new errors/warnings). validator-7170-root*.txt.
- Enqueue: stage_writer once, queue `1797131549357-UPDF-APPLY-U01-2`, --base-from pristine;
  spool sha 37b5c68c0554fa0f9116bdbde02d12feda034c4f != base sha
  68a42f561d223f4028d70bc9e6bb98595735785b. 0 GitHub calls; live branch untouched.

Note: prior attempt's identity render failed (system python lacks playwright, render.log);
this resume used ~/workspace/tools/venv-capture/bin/python, the canonical capture venv.
