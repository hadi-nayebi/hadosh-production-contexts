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

## P035 (J0047, agents 704e85ed → 05b0384c), v5: boat space → reel spin → pull back along the road. PROTOTYPE
- **Clip, rendered through our player with P032's `space3d` layer, nothing baked:** 1080×1920 scene, 0.75-scale proxy 810×1440, 24 fps, 9.5 s, 228 frames. https://drive.google.com/file/d/1aI5vNioljbRZJh-hyXSrckTDVdV48Gbc/view
  - Contact sheet: https://drive.google.com/file/d/1RxoutKqNzd_wsZCqxOmse_E61rZAsusZ/view
  - Landscape 1280×720 check: https://drive.google.com/file/d/1seZOdZejz3iQ7zP1R75edaOZw5W1LjFp/view
- **Geometry is one equation per member** (`3d-proto/p035/gen_p035b.py`). It replaced v4's hand-made Hermite ramps, which tangled and made V-kinks.
  - Tip T = O + D·d + L.
  - Lane P(s) = O + D·(d+s) + L·(1 − tanh(s/a)). It leaves the tip almost straight, because tanh has its inflection at 0. It then bends and approaches the road axis asymptotically, never touching and never kinking.
  - The arrow is the last 0.42 of the lane, with its head on the tip.
  - The road is x = k·tan(πu/2) out to the vanishing point. It is drawn in 40 bands whose opacity fades to 0, so there is no hard cap.
  - Tails sit far behind the local origin, not at it.
  - P is linear in (d, L), so keying every sample between spin 0 and spin 1 is exact.
- **Look:** the existing B027–B035 arrow style, measured from the live JSON. Main arrows are 6 + 1.6 px at 720p (×1.5 portrait), context arrows 3.2 px, the road 14 + 3.2 px. Widths thin with depth (`widthMode depth`, k 0.4–1.5) and far lane bands fade (1 / .85 / .6 / .35). The chips are the live chip plate re-typeset, with cap 53 px portrait (≥34 px @720p). The background is the live beige.
- **Motion:**
  - One C1 camera path. It is an eased orbit around the boat space, 26° → −2° azimuth, then a pull-back up and away so the road climbs the frame. Distance and target are solved per key so the subject fills about 70%.
  - One slot-reel spin, 1.2 s eased (size·speed·age → cost·material·cargo). The tips re-shape; the plaques dip out during the spin and reappear, so they never slide across each other.
  - The boat plaques and reels fade as the camera leaves. "things people make" fades in riding ON the road.
- **Measured (python mirror):**
  - Portrait fill: w 0.72–0.84 and h 0.39–0.57 in the boat phase. In the pull-back the road spans the frame height and the fan is about 0.5 w.
  - Landscape fill: w 0.73–0.83 in the boat phase, but only 0.33 w in the pull-back.
  - Chip-vs-line overlaps: 8–15 crossings by the mirror. Visually, a few context lanes pass behind the kayak/canoe/yacht plaques.
- **Honest verdict:** clean, readable and in the video's style. It is a real improvement over v3 (25% fill, hairlines, flat, hard road end). It reads as a tidy 2.5D fan that becomes a road, with only modest depth. It is **not yet a "wow" shot**.
  - Gaps: the last ~3 s are almost static; some plaques sit near crossing lanes; the opening fan is left of centre with an empty band above the reels; the landscape pull-back is small.
  - Next, inside the real build: a longer travel along the road into the next local space; a stronger orbit (parallax) or a slow continuous drift at the end; leader-style placement for plaques; a halo/glow (R45) on the highlighted lane.
