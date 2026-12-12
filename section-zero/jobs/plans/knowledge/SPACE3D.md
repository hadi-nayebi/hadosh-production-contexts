# SPACE3D — 3D data/space readability (depth cues, labels, line weights, camera)

Rotation topic 10. OBS: `plans/knowledge/obs/OBS_space3d_2026-12-11.md`, census `plans/knowledge/obs/space3d_census.py`.

## Rules (number + band + how to measure from JSON)
| # | Rule | Band (min / target / max) | Measure |
|---|---|---|---|
| std.space3d.justified | 3D only when the data is 3D | 0 decorative-3D scenes; every 3D view names the 3rd variable it encodes (Munzner: no unjustified 3D; Highcharts/Tufte) | PLAN names x/y/z per space; census lists space3d nodes. Film: 1 space (b036), axes size/history/speed — OK. |
| std.space3d.encoding | Read values off position, not angle/area | 0 values the viewer must judge by angle/area/volume alone; direction shown as arrow + named label (Cleveland & McGill 1984 ranking) | Check each quantity has position-on-axis or a printed label. Film: 13 rays + chips — OK. |
| std.space3d.arrows | Arrows per local space | 13 arrows (Hadi rule), 5–8 labels later / 13 early; ≤6 labels readable at once (CLUTTER) | space3d_census.py ray/chip counts. Film B039: 13 rays, 13 chips — labels over CLUTTER cap, staggered in 0.315 s steps (eye-check). |
| std.space3d.line_weight | Line weights survive the phone (412 px wide, scale 0.322 from 720p) | Data rays ≥10 px at 720p (≥3 px phone); axes ≥4 px (≥1.3 phone); leaders ≥4 px (≥1 phone); <3 px at 720p = BREACH | Prim `width` × 0.322. Film (2026-12-12, ATOM-SPACE3D-LINES2): rays 10 px OK (3.22 phone, halo 15); axes 4 px OK (1.29 phone); leaders 4 px OK (1.29 phone). |
| std.space3d.depth_cues | ≥2 depth cues per 3D view | ≥2 of: occlusion, cast/contact shadow, size gradient, blur/focus, camera motion (motion parallax); 1 cue = REVIEW | Count cue types in prims/tracks. Film: occlusion + shadows + blur + camera move = 4 — OK. |
| std.space3d.occlusion | No labelled thing hidden | 0 labelled tips/chips fully occluded at any held frame; fade or offset instead | Eye-check held frames at PLAN/VERIFY (not yet scripted). |
| std.space3d.axis_labels | Every axis labelled at its tip | 3/3 axes carry a name at the tip (leader if offset); label ≤3 words (LEGIBILITY) | Sprite/leader prims per axis. Film: speed label present; size/history handwritten on tray (Hadi) — verify at B036 parity check. |
| std.space3d.camera | Camera distance/FOV stated in JSON | FOV + eye distance recorded in JSON (decision in JSON, not player); dolly ratio ≤3× per move unless story-named | space3d_census.py. Film: eye 8.5→25.6 (3.0×), FOV recorded in JSON spaces.b036.camera.lens (fovY_deg keys, authority tracks.f). |

## Sources
- Cleveland & McGill (1984) graphical perception ranking: position > length/angle > area > volume > shading. https://www.ora-ai.app/lenses/spatial-composition/cleveland-mcgill-perceptual-tasks/
- Munzner, UBC InfoVis rules of thumb: no unjustified 3D; 3D legitimate for true spatial/3D data, careful with point clouds. https://www.students.cs.ubc.ca/~cs-436v/20Jan/slides/rulesofthumb2.pdf
- Highcharts (2026): 3D only with 3 meaningful dimensions or rotation; perspective distortion, occlusion, cognitive load. https://www.highcharts.com/blog/best-practices/3d-graph-useful-visualization-or-misleading-illusion/
- Zacks et al. (1998) via summary: perspective depth cues lower accuracy; neighbouring elements matter more. https://quidproquo.cc/posts/design/2026-12-10-infographic-pie-3d-area-en/
- Phone scale + label sizes: LEGIBILITY.md (412×915, cap ≥34 px target at 720p).

## Film status (measured 2026-12-12, census on b036-040 staging base acdfd46 + ATOM-SPACE3D-LINES2)
- 168 prims: 13 rays width 10 (halo 15), 3 axes width 4, 15 leaders width 4, 23 sprites, eye 8.5→25.6, FOV in JSON (camera.lens).
- OK: rays 10 px → 3.22 px on phone, leaders/axes 4 px → 1.29 px; all at/above the line_weight floor.
- No rule contradicts Hadi: 13-arrow rule and handwritten tray labels adopted as-is; thick 3D arrows (Hadi look) exceed the ray floor.

## Load this doc
STD jobs write std.space3d.* bullets (live: widths/counts/camera; future: targets). PLAN for any space3d/void beat states x/y/z, label count, and occlusion check.
