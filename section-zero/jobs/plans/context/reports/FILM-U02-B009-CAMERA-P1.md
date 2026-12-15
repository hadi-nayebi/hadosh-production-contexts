# FILM-U02-B009-CAMERA-P1 — row 45940, measured 2026-12-14 23:10 EST

Verdict: **done-unreviewed. B009 P1 MATCH.** Staging frame 1200 (40.0 s)
meanabs vs approved panel p01 22.962 (9.00%) -> 2.008 (0.79%).

## STATS
- meanabs_before: 22.962 (9.00%)
- meanabs_after: 2.008 (0.79%)
- regions_after: tray 1.92, book 2.00, computer 2.09, table 2.23
- frames_unchanged: 1149 sha256 78ccaac3e0e361ae, 1275 (P2) 5d465ed82d434b36, byte-identical before/after
- staging_spool: 1797307808525-45940, spool sha256 9df04b7a559e7d460360e210d9ee59dc0f70d7d3880119d96337bc8a6ffaf4c3, base sha256 fa95deae70a0aa90f1e3419e854a74eccadd1c0cfece8a4c90d37fecb44a67f8 (spool != base)
- diff: 24 added lines, clock pairs only, in system/scenes/section-zero-b001-035.final.json

## CLAIMS
- Root cause: cameras.push.clock and warps table-top/computer-front clocks
  lacked the push-window pairs [38.733333,36.6],[41.1,38.9667]; interpolation
  from [33.466333,31.333] to [178.71615,168.301667] (slope 0.942) put
  camera/warp local at 37.494 at screen 40.0 while root/pose local was
  37.867, so the push had not landed and the full monitor+keyboard showed
  top-right. The clock_why text already documented the intended mapping
  (push keys 36.60-38.97 seen 38.74-41.10); the pairs were simply missing.
- Fix: inserted those two pairs into all three clocks; no track, pose or
  warp-matrix changes. Camera/warp values are constant outside local
  36.6-38.9667, so only the push window changes.
- Evidence: plans/context/units/unit-02/evidence_v5/frame45940d/01200.png +
  cmp_p1.jpg (panel top / staging bottom, monitor+keyboard cropped
  top-right as panel); VERIFY.md P1 DIFF -> MATCH.
- Landed via stage_writer enqueue 45940 --root work/45940e
  --base-from work/18812/tree (current staging root blob 26a045c8).
  No GitHub calls, live branch untouched.
- Superseded experiments: camera zoom bump + warp advance best 3.46%
  (s1.17+warp38.2), 1.03% (s1.16+warp37.86); clock fix is the real cause
  and needs no bump.
