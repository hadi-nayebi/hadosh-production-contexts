# LAYER-BG-U04 — local package built, PARKED for main live promotion (2026-12-14 15:36 EST)

Row 20555, claimed_by dispatcher, taken_from noema. AUDIO-BASE-100 not a gate.
No GitHub calls, no live edit, no staging enqueue (see why below). json_writes=3 (local package only).

## Measured first
- Row recipe is stale in two places: (1) there is no live unit-05 `nodes.background`
  (LAYER-BG-U05 settled 2026-12-13 15:55: nothing live, prototype only in work/layer-bg/wt);
  staging sz-next unit-04/unit-05 compartments also have no nodes/background and root has
  no unit-NN cues and no audio-layer-visuals group. (2) `["unit-04.end", 1.0]` on a root
  child would end ~16 s late: root clock last key [261.57115, 245.556667], lag 16.01448 s,
  root-child node times are root-local, unit cues are film time (prototype clock trap,
  reports/LAYER-BG-U05.md claim 2). Correct binding for +1.0 s film fade on a root child:
  `["unit-04.end", -15.01448]`.
- Staging route refused as wrong-tree: sz-next root carries visual film includes
  b040-045…b102-109 and only unit-04/05 compartments; ending the workshop there does not
  implement the live-target row and would break later staging visuals. Live promotion is
  main-only curated per-change (ALLOC-LIVE-PROMO-0151). No faked enqueue.
- Unit-04 background needs no new node: workshop world 3D (b036-world) is already drawn
  live and held; a duplicate bg-unit-04 image node would cover it. The work is ending the
  held workshop/tray/map at the unit boundary (LAYER1_BACKGROUND.md unit-4 row).

## Local package (work/20555/root, hardlink copy of live mirror work/37717-u04live)
Unit window derived by scene_include.load on the mirror: B040 start 288.175484,
B048 end 329.735942 film (= B049 start); duration 1211.314963.
1. system/scenes/section-zero-b001-035.final.json blob c386de23fe40 -> 38fb0eb8a469:
   cues unit-04.start=288.175484, unit-04.end=329.735942; root two-numbers group
   time end 1e9 -> ["unit-04.end", -15.01448] (= local 314.721462 = film 330.735942).
2. system/scenes/section-zero/b036-040.json blob 9f7c4a318b4b -> 29d80028c59f:
   b036-world, b039-map-halo, b039-map time end 1e9 -> ["unit-04.end", -15.01448].
3. system/scenes/section-zero/unit-04.json blob 04f7383f47b6 -> 8fca3dc67091:
   units[0].background = held b036-world (plan cited), theme look updated.
   No nodes.background duplicate, no HTML change, no visual elements.

## Validation (edited vs base mirror)
- tools/audio_layout.py --check: ok (195 beats/clips, duration 1211.314963 unchanged).
- validate_compartments: 0 errors, 0 warnings.
- validate_scene.py --no-smooth: 4 errors, 32 warnings BOTH base and edited;
  ERROR/WARN sets identical (pre-existing, none from this change).
- Frames via render_slot heavy + warm_png: edited 09300 (310 s, mid-unit),
  09840 (328 s), 10050 (335 s, after end) all identical solid background colour
  (md5 8a7e8688, 4255 B); base-mirror 09300 is byte-identical, so this mirror does
  not render the workshop at 310 s in either tree — frame check inconclusive here,
  edit changed no pixels. Main must frame-check on current live (prototype
  work/layer-bg/frames4/10030.png shows the workshop at old-timing 334.33 s).

## Exact main promotion step (parked on this)
Re-derive unit-04 window on CURRENT live (mirror is 2026-12-14 06:02 EST; live moved
since, e.g. cac05d6c cue root), re-apply the 3-file change above on current live blobs
(cues + two-numbers end + b036 film ends + unit-04 background record; keep the
-15.01448 offset only if root-clock lag is still 16.01448), run
live_promote.py check manifest (full-tree validated, base blobs named) + load_tree,
curated non-force live commit with CHANGELOG card, then warm PNG mid-unit (workshop
visible) and after unit-04.end+1 (workshop/tray/map gone; void arrives with
LAYER-BG-U05 row 20595). Note: stored unit cues are a cache like root duration —
main decides whether sequence_cache.py regenerates them on pause edits.
