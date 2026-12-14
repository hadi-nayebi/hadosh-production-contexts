# ATOM-B082d-1 — B082.4 space (PLAN, row 3670, 2026-12-14)
- What: space layer only for silent B082.4 — dark void background + curved
  dotted sphere-surface shell below, camera rising off it (move, then
  settle). No arrows/labels (B082.5 owns the handful), no caption/narration.
- Source: units/unit-08/TRANSCRIPT_LOCKED.md:44 (silent, "rise off the
  surface"; supersedes row 3670's pre-lock thinning line); PROMPTS.md
  N13/P13 (shell curving away below, void above); STANDARDS.md floor.
- Now (mirror work/compartments/wt unit-08.json): beats[B082.4]
  visual.layers=[], timing.hold_s=2.0, src=TRANSCRIPT_LOCKED#B082.4.
- Change (EXEC, muse/sz-next unit-08.json, beats[B082.4] only): add void
  background + surface-shell layers, camera rise keyed ["@B082.4",0] →
  settle before beat end; hold_s 2.0 → 2.5 (0.8–2.0 s move + settle);
  each layer src=TRANSCRIPT_LOCKED.md#B082.4 + P13, why cites locked rise.
  Beat-local only; continuity anchors ["@B082.2",…]/["@B082.5",…];
  no absolute film second; neighbours untouched.
- Gate: EXEC pending until AUDIO-BASE-100 + approved unit-08 PDF.
- Verify: validate_compartments + validate_scene 0 errors; 390 px stills
  start/mid/settle (shell receding, no labels); identity framemd5 equal;
  silent compartment; absolute-second grep on diff = 0.
