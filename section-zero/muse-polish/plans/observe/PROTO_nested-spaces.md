# PROTO — nested local spaces (P029, J0032, f7fb9109): PROTOTYPE / REFERENCE, not a final asset

## Where it stands (Hadi's direction, newest first)
- **00:53 EST, current:** no Blender, glass or hairline. Use the video's EXISTING clean arrow style (the B027–B035 arrows and chips), drawn as 3D lines and arrows with proper thickness. Curves come from tangent-type equations, so roads run to infinity and merges are asymptotic. Everything is built from fabricated but structured seeded data, inside our JSON player. A soft halo is optional and later.
- **00:42 hairline style C and 00:40 refinement (slot reels, highway pull-back, real boat models):** a Blender build was made, then **dropped per Hadi 00:53**. `nested_spaces.py` (glass) and `hairline_spaces.py` (hairline) remain only as dead references. Never ship them.
  - Measured: Cycles CPU (Eevee impossible headless: no libEGL), 13–30 s per frame at 540×960. Too slow for the two-minute rule anyway.

## What's built (v3)
- **Generator** `3d-proto/gen_spaces.py`, seed 29, deterministic. It writes:
  - **Data**, under `3d-proto/data/`: `boat_space.json` (12 chip boats + 30 unlabelled, 8 properties, 3 reel spins with local coordinates per spin), `things_people_make.json`, `inventions.json` (cos to "things people make" = 0.97) and `world.json` (6 arms × 12 lightning-kinked origins). All fabricated and illustrative: `data/README.md`.
  - **Curves for P032**: `data/curves_space3d.json`, TOOL-3DLINE `polyline` + `arrow` prims.
  - **Proof scene**: `proof/proof_scene.json` (muse-scene/2).
- **Curve maths and thickness**: [CURVES_nested-spaces.md](CURVES_nested-spaces.md).
  - x = k·tan(πu/2) and w = w0(1−u), so lanes approach the centre line like 1 − (2/π)atan(x).
  - Hermite C1 on-ramps join each arrow tail to its lane.
  - Widths are measured from the live layers: rays 2.6 px, arrows 6 + 1.6 px at 1280×720, ×1.5 at 1080×1920.
- **Proof through OUR player:** review.py warm server, RENDER_LANE=fast, 40 frames at 10 fps, 1280×720, **0.062 s per frame**, about 3 s wall per render.
  - Static camera; the projection is baked by the generator into the player's existing SVG `path` nodes with `draw` tracks, plus the existing chip images.
  - The tails reveal outward from the boats and two clusters merge into one road running to a vanishing point.
  - Drive: https://drive.google.com/file/d/1TNmURGY6Nw6GjfWnpsaO_FkGw5l_zFJq/view
  - Contact sheet: https://drive.google.com/file/d/17jldR4GDB8CpHRfrHX9XrBVV2JlNuU9m/view

## Known gaps (honest)
- **Camera is static.** The orbit and travel need P032's `space3d` layer, which bakes nothing.
- **Slot-reel spin not in the proof yet.** The data has the 3 spins, but re-shaping tips needs per-frame curves, i.e. `space3d` or analytic `road` prims (CURVES §5c).
- **The road's far end is a hard cap.** It needs `fadeEnd` (CURVES §5b).
- **Labels still overlap their arrows a little** (canoe/kayak); a chip-placement rule is still needed.
- The things-people-make and inventions spaces exist as data but are not drawn yet. The halo has not been tried.

## How it maps to the JSON-driven generic layer
- Data assets (`data/*.json`) are read by a generator that bakes `space3d` prims, or are read directly once the analytic `road` prim exists.
- Every decision is a JSON value: k, h, w0, widths, colours, spin keys and camera tracks.
- The player stays generic (TOOL-3DLINE §3 + R-new a–c).
- Nothing about this video goes into the HTML.
