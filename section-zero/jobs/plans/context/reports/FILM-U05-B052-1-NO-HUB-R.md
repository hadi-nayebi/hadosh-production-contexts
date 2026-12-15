# FILM-U05-B052-1-NO-HUB-R (row 58358) — producer report

2026-12-14 20:38 EST, owner ravi. No GitHub calls, never live, no staging change.

## STATS
- staging rem unit-05.json = 02048105f9886e3fb459ad9335ec427cf1c2f41d (85854B, head be6dc07);
  queue holds no unit-05 entry (landed); render-tree bytes hash == rem (unit-05, player
  54a83cb8, root 9eecf8c7). B052.1 byte-identical vs d7d40180; only B056 changed since.
- stills: render_slot fast warm_png frames 10927/11017/11062/11137 (B052.1 +2/+5/+6.5/+9s,
  P12/P123/P123/P14) rc0, no unresolved-cue error; all 4 PNGs md5 53155e82, work/58358/png/.
- check_all compartments rc0 findings 0; validate_visual_compartments rc1, 11 errors
  (10 pre-existing asset + B050 enum, none B052.1), B052.1 warnings 2 bare -0.02 offsets.
- frame-vs-TARGET score 2/10 (geometry); JSON values match TARGET (39deg, hub_glow 0,
  origin_in_frame false, shaft_fade).

## CLAIMS
- Frame viewed: black void, skeleton header, centred full-transcript caption, ~11
  multicolour arrows from one central meeting point, static across all panel moments.
  P123 TARGET (cone sides, shaft fade, no meeting point/glow, origin out of frame) is in
  the JSON values but not yet rendered: player.js has no arrow-set/off_axis handling.
- Proof package (rem==landed, stills, per-panel diff, player rc0, validator baseline) is
  complete for different-worker review; next film step is generic player wiring of visual
  layers, not a B052.1 value change. Zero film-geometry credit claimed.
