---
row: 39611
id: G4-MOCKUP-STUDY
status: done-unreviewed
updated: "2026-12-14 07:38 EST"
token: learn0737-1214
---
# G4 mockup study — phantom origins 3D hypersphere (Unit 10)

Source read at muse/sz-jobs head 0f5f25fd: `plans/shared/ref/examples/phantom_origins_3d_hypersphere_mockup.html`
(60955 B, sha256 edf2ef499202…, matches row check) against `plans/shared/VISUAL_REQUIREMENTS.md`
§ Unit 10 (B087–B094.1), § Phantom origins, § Word-sphere symbol. Hadi 2026-12-14 04:08: "a good
start… still requires a lot of work" (row src). Study only: no film/JSON use, AUDIO-BASE-100 gates
visuals; nothing here enters a fragment.

## KEEP (≥5, each mapped to a VISUAL_REQUIREMENTS § Unit 10 bullet)
1. **Phantom-origin chain as geometry** — 18 origins × 3 local axes = 54 dims, origins spaced along
   one path with a fractal-scale (origin spacing) control. Maps: "At each local space, a bright
   origin with a 3D grid fades in" + § Phantom origins "origins one after another along a path".
2. **Reverse Highway Zoom (boat) Play Ride** — a named ride mode along boat, not free orbit only.
   Maps: "The camera rides backward along boat as if along a 3D road (B090)".
3. **Parent spines toggle** — dashed parent line behind each origin is a first-class layer.
   Maps: "sibling arrows bend steeply toward a dashed parent line behind the origin".
4. **Pocket grids toggle + click-to-fly focus** — each local space can be entered and read alone.
   Maps: "Close up, arrows are thick 3D geometry. Local spaces loom… like skyscrapers".
5. **Outer sphere + Sphere/Fractal view modes** — pullback reveals the containing hypersphere.
   Maps: "Zoom out: straight inside, curved outside… reveals the inside of Unit 8's hypersphere".
6. **Boat + ness as named, focusable arrows** (boat 54D sparse vector panel; ness steps present).
   Maps: "Start at the tip of boat, with the tiny perpendicular '-ness' step pointing up (B087.3)"
   and "all the '-ness' steps… line up and shoot up together as 'ness' itself (B094–B094.3)".
7. **Background dim (gray-out) + spotlight** — crowd thins so one family stays readable.
   Maps: silent-beat rule B082.4 pattern and "readable neighbourhoods" (B079.4/B080 pointing row).

## IMPROVE (≥5, each mapped to a VISUAL_REQUIREMENTS § Unit 10 bullet)
1. **Count discipline: 180 arrows / 18 spaces is far over the ~50 on screen** the film holds
   (B088.5 "roughly fifty directions on screen at once"; § Phantom origins "about fifty").
   Improvement: ride shows ≤~50, rest dimmed/absent; 180 stays a data pool, never the picture.
2. **No punch-through beat**: ride must pass *through* each origin — grid dissolves, dashed parent
   line turns solid and becomes the new road, order boats → inventions (house on-ramp, houseness)
   → ideas (newness/usefulness/cleverness). Mockup has modes/toggles, not this ordered sequence.
   Maps: "Punch through… Order: boats → inventions… → ideas".
3. **Curved-outside must not bend the direction**: CatmullRom smoothing can read as boat itself
   bending at origins. § Phantom origins: "Still one straight direction (B088.6)… If the path
   looks bent where it meets a phantom origin, that is [wrong]". Improvement: straight segments
   through origins up close; curvature only as far-out projection, labelled by the pullback.
4. **Labels are UI chrome, not film labels**: 10–12px pills, top bar, control panel, "54D · 180
   arrows" badge. Film rule: legible on a phone, labels ≤3 words, narration never says "thirteen"
   (and picture words road/highway stay out of narration). Improvement: strip chrome for film
   frames; keep only word labels at film size.
5. **No word-sphere birth**: Unit 10 ends by collapsing curved boat + ness into the compact
   sphere-with-arrow symbol carried into Units 11–13. Mockup never collapses. Improvement: final
   ride beat = collapse to symbol under the word, same look every later appearance.
6. **One true origin is not visually privileged**: 18 equal origins risk reading as 18 true origins.
   § Phantom origins: "There is one true origin that every direction shares (B088.3)".
   Improvement: global origin distinct (brightness/scale), phantom origins visibly effective/local.
7. **Timing is interaction time, not beat time**: no B087–B094.1 beat map, holds, or caption-safe
   pacing. Improvement: ride keyed to locked beats with holds; spec first, render after audio gate.

## Seed for a future 3D reverse-zoom asset
Seedable parts: the 18-origin hierarchy data model (origin chain + 3 local axes each), parent-spine
layer, pocket-grid fade, click-to-fly camera path along boat, outer-sphere pullback, and dim/spotlight
crowd control. Not seedable as-is: label/UI layer, 180-arrow density, CatmullRom path smoothing, and
any timing. Asset build stays gated (AUDIO-BASE-100); this study is the input spec, flip owner
different-worker (Reviews/Main allocation), producer Learning excluded.
gaps_closed=0 json_writes=0 token learn0737-1214
