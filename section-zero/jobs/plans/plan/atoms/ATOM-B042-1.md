# ATOM-B042-1 — pulse on B042 houseboat/cutter → WAITING-CONTEXT (5853 take not on staging); no new key, re-time only
- Asked: one pulse for the named object (peak = stressed onset −20 ms, ≥0.5 s from any other cue, object on screen).
- Source row: plans/context/B042.md:71 open_questions[1] (rings exist, pair.py L8-15, staggered houseboat then cutter) — times there are context only, not current clock.
- Current staging (muse/sz-next head 6e1b5cb, stage/state.json rem: b040-045.json 50b53a7c, b036-040.json in rem, B042_ravi.wav 69a6c5a2; mirror work/alt-land-b082-mirror hash-checked equal):
  - B042 284.0→286.666 in b040-045.json; both pulses ALREADY exist in system/scenes/section-zero/b036-040.json:
    signals["pulse-houseboat-b042"] at [say-houseboat-b042, −0.15], attack 0.15 → peak 284.44 (onset 284.46 − 20 ms)
    signals["pulse-cutter-b042"] at [say-cutter-b042, −0.15], attack 0.15 → peak 285.62 (onset 285.64 − 20 ms); gap 1.18 s ≥ 0.5 ✓
  - Anchors are absolute: b036-040.json events (L7620-7621) "say-houseboat-b042": 284.44, "say-cutter-b042": 285.62 — derived from the OLD take (EXEC-B042 T0).
- Blocker: SKEL-FIX-B042-PACE (row 5853, done-unreviewed) replaced the B042 take (new sha256 1e558855…, clip 283.929687, speed 115) and shifts B042 start to 283.929687; enqueued 1797057505604-SKEL-FIX-B042-PACE, NOT landed (rem fragment/wav still old blobs). The two event times will be wrong once it lands.
- Planned change after 5853 lands (no new signal key — adding one would duplicate a mention):
  b036-040.json events["say-houseboat-b042"] and events["say-cutter-b042"] = (new stressed onset of "HOUSE-boat"/"CUT-ter" in placed B042_ravi.wav, film time) − 0.020, measured by 10 ms RMS+HF scan; keep the ≥0.5 s gap and update each signal's "mention"/"sync" text.
- Verify: on a mirror at the landed head, `git hash-object` of B042_ravi.wav = new take; recompute onsets; peaks = onset−0.020 ±1 frame; tools/validate_scene.py 0 errors; 390 px still at each peak (review.py --time --scale).
- Status: waiting-context, waiting_for: 5853 landing on muse/sz-next. No EXEC row yet.
