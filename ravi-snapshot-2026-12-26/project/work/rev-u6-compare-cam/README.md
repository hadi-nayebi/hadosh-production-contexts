# REV-U6-COMPARE-CAM — right way

Reviewed `unit6-build/compare_u6.py` camera judge (U6-COMPARE-CAM):
GEN camera vs `spec/camera.json` rig.mf9 intended path at cam_tol 1e-4,
objects still vs retime-mapped reference, declared intended difference
required, NaN fail-closed. No MUST-FIX, no ARCHIVE.

Critical list (check/gate): passes on intended path, fails known-bads,
fail-closed on missing/NaN, hermetic synthetic dumps, no live files
touched, heavy steps under cpulock `--job REV-U6-COMPARE-CAM`.

Evidence, rerun by reviewer on the current file:
- From PROJ `python3 unit6-build/compare_u6.py --selftest`
  (`work/rev-u6-compare-cam/selftest-rerun.log`): PASS; mf9 scope
  [1, 1319], rig-vs-intended worst 8.960e-06 <= 1e-4 every frame,
  reference-vs-intended worst 0.3543 (plant discriminates); plants
  intended PASS hold+move, object-off-reference, reference-path,
  off-path, NaN, out-of-scope, no-mf9 (rc 2), undeclared all FAIL by
  name. Code-done derived claims re-derived exactly.
- Intended-path formula read against `unit6-build/check_cam_rig_u6.py`:
  same un-orbited endpoints, reference move profile projected on the
  held-framing segment, holds forced; rig-mirror binding above is the
  every-frame anchor, not a re-computation by identical code alone.
- Reviewer unseen plants (`work/rev-u6-compare-cam/probe.py`, log
  `probe.log`, 9/9): shift 9e-5 PASS, 1.1e-4 FAIL
  camera-not-on-mf9-intended-path (boundary at tol); inf camera and
  mirrored camera (negated rotation column, same position) FAIL by
  name; declaration kind `intended ` (trailing space, unseen spelling)
  and partial span [1, 4] FAIL camera-mf9-undeclared; mf9 orbit_deg 0
  and NaN refuse rc 2 by name. Census: 1 live camera entry in
  intended-differences.json (82 entries), 0 outside exact
  kind=intended/channel=matrix, span [1, 1319] covers C1 1-702.

Concurrent U6-AXIS-DASH-2: edited `spec/intended-differences.json`
(16:28:52 EST, 3 gen_only Axis dash entries now live) and
`compare_u6.py` (16:29:20 EST, gen_only exemption; builder's
selftest.log predates it, judged dict there lacks gen_only_declared).
No camera-scope conflict: reviewer selftest rerun and probes ran on
the post-edit file and pass; camera judge is independent of the
object exemption — plant with gen_only + removed entries naming the
camera and camera on the reference path still FAILs
camera-not-on-mf9-intended-path. The gen_only exemption's own
correctness is U6-AXIS-DASH-2's review, not this one.

Named limit accepted (builder's, with consumer): no GEN dump yet;
first real run is the U6-GEN-C1 compare. Not archived (already lives
in the job evidence).
