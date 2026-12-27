# REV-U3-GEN-C6 — verdict: right way, no must-fix

Dec 26 2026. Reviewed U3-GEN-C6 (code-done) against its task/claim_proof; evidence
work/u3-gen-c6/README.md + work/u3-bead-on-arrow/README.md. Read-only; heavy steps
under render-slot/cpulock --job REV-U3-GEN-C6; no pins/manifests/delivery touched.

## Critical list covered (derived re-runs, rerun.log)
- Compare re-run identical: U3-COMPARE PASS fails 0 frames 3432-4084, judged matrix
  523509 presence 558315 colour 541166 head_geometry 7836 boat_arrow 7836 leader
  1959 bead 26, camera worst 3.55e-05 px. Speedboat episode judged vs v6 axis PASS.
- Bead proof re-run identical: BEAD PASS, worst axis_dist 0.0 along_err 0.0
  basis_err 2e-06; bead rim+core drawn exactly f3926-3938 in C6 (probe.py census
  on current dump-gen-c06, seal fdbc8d35 = live blend SHA).
- Draft 209 PNGs f3462-4084 step-3 grid, none empty; draft_core check re-run
  problems 0 manifest_problems []. Film checks recorded PASS draft-frames /
  every-frame-compare / unit-gate, all bound blend fdbc8d35; pin script + 5 input
  SHAs match live files. Unit gate re-run OVERALL PASS (G11 clear), JSON identical
  to builder's gate-c06.json.
- Story order: no GridZ/spindle key in GEN dump; spec sets.json z_axis false with
  reason (Z first introduced Unit 4). Leaders exactly the 3 kept threads
  (carrack, houseboat, B035 copper), each drawn all 623 C6 frames; 12 word labels
  on screen throughout C6 (many-label stage), fleet shapes Houseboat+Speedboat
  drawn to f3643, gone f3644. Fleet threads kept and flagged for Hadi in task,
  checkpoint and evidence — not decided. Nothing delivered (no unit3-c6 folder).

## Own plants (plants.py/log, real copies, inode asserted)
- Bead presence off f3930: compare FAIL by name rc1 (presence_judged does not
  cover absence).
- NaN matrix on drawn Word | speedboat f3800: FAIL rc1 (leader-ends inf).
- Leader thread presence off f3800: compare PASS — hole, see archive.

## Archive (1 row, disposition job U3-COMPARE-HARDEN, requirement folded into its task)
Leader-rig-ends declared difference has no presence_judged, so a leader thread
silently dropped on any frame passes compare (plant above). Not must-fix for this
build: the product is correct (all 3 threads drawn every C6 frame, census above),
so no a/b on the delivered chunk; the hole is in the compare judge, owned between
chunks by U3-COMPARE-HARDEN (fix shape: presence_judged true like bead-on-arrow,
then re-pin; doing it now would stale the C6 pin and c01-c05 rebinds).

## Named limits
- Composition bad 32 in build log (bead hub-height lift 0.0202 vs layout-parent
  expectation) is information-only; compare is the film judge and passes.
- C6 not delivered: DAILY-U3-C6 waits on this verdict + c01-c05 rebinds.
- Fleet-thread keep/drop and Q4 remain Hadi judgments.
