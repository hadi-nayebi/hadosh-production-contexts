# Quadrillion: style bible (visual development, Dec 28)

## Progress log (kept so the work survives a cut)
- 12:00 Read review-style-v3 (whole), v1, v2, style guide v3, PLAN change of order, shot plan §1/§2/§5/§5.0, script v8. Research: Wing It! shading blog (EEVEE, paper texture in shader, Kuwahara), Project Gold cloud brushstrokes (EEVEE), Sprite Fright lighting (Cycles 200 spp + OIDN), Blender Kuwahara node, Brushed Shading (brushed normals, works in Cycles).
- Plan: render-rule test (scripts/rr_test.py) first, then cloud sheet, characters, city sheet, colour script, reference board, bible.
- 13:10 Built the kit: scripts/blib.py (painted material system, 5 render rules), bgeo.py (buildings with real openings, sash/casement windows, sills, lintels, bands, mansard/pitched/flat roofs, street, lamp, trees), bpeople.py (soft puppets, IK poses, faces, expressions), bcloud.py (one cloud design: metaball masses + displacement + pouches; painted cloud ramp). rr_test.py builds the corner scene; run_rr.sh renders every rule at 1080p cold+warm (renders/rr/, log.txt). Batch started 13:12.
- 14:05 Render-rule batch at 1080p (warm s/frame): emit 17.3, real 90.2 (OIDN 85.4: noisy without), paint 37.7, toon (Cycles Toon BSDF + real key) 109.4 (OIDN 151.6), paint + Kuwahara 57.2, EEVEE Shader-to-RGB 63.0 (cold 148.5). Real-light rules are 2.5-6x the 25 s budget. Paint is closest; it lacks cast shadows -> added bshadow.py (key shadows baked per act into a vertex attribute by ray casting, zero render cost) and AO samples 4; testing paint+keyvis and a flat-texture floor (what baked textures approach).

- 15:40 Look pass (brick at 28 % coursing, calmer grain, SW key 22 deg, sky wisps, lamp halos); cloud rebuilt as a bank of cumulus cells with honey glow pockets (not a seam network); people rebuilt with swept limbs (no joint bulges). Sheets composed by scripts/make_sheets.py.
- 16:30 All sheets rendered and composed; measurements in appendix C. Bible written.
- 16:50 Type placement finding (sky behind cream text fails at 3.0:1; moved against shaded brick: 11.5:1); brick coursing lowered to 28 %; subtitles wrapped; doubts written (appendix F). DONE.


### Round 2 (Dec 28, after review-bible-v1, 32/100)
- R2-1 Read review-bible-v1 whole; fix order taken from its §5 except the paint-over keys (layout team recomposes keys in 05-keyframes; paint-overs next round). v1 sheets moved to bible/v1/.
- R2-2 Cloud build chosen by test (appendix G2): a volume cell (Principled Volume, 64 spp) costs 10.1 s at 960x540 for one 800 m cell, reads brown and banded without multiple scattering, and a deck is 20-60 cells at 4x the pixels: rejected. Mesh build kept (heads placed by rule -> SDF union -> mesh) with a new painted material. Measured: the SDF mean and fillet filters open holes in the mesh (boundary edges 1,220-35,484 per cell; 0 with both off): they were the bright 'chips'. Both off; every cloud mesh now reports boundary_edges (0 = closed).
- R2-3 Cloud material rebuilt: light value from the big form (no ball gradient per head), a smooth softmin over heads for every attribute (the nearest-owner switch drew stripes and flakes), heads lifted so the flat base is narrower than the cloud, pouches in the foot band, base colour by the big form and height only (it was by each small head's normal: dark crescents under every bubble), honey pools larger and softer, silver lining on the outer silhouette only.
- R2-4 Deck from the street: rows at 28 deg to the streets with sky lanes (a continuous ceiling read as overcast), 4 distance bands (voxel 3.2/6/12/26 m), heads culled under 2.6 voxels; dabs fade with distance before they alias.
- R2-5 Render rule made real: bbake.py (Cycles SHADOW, AO and EMIT bakes to UV lightmaps, one paint map per asset); corner.py (lamps off her line, far bank as soft planes with window clusters, ochre plaster 25 % less saturated, LOOK_DUSK2 lighter key); mt_test.py (the moving test) started 60 frames at 1080p.
- R2-6 Moving test done: 60 frames at 1080p, mean 19.2 s a frame (median 18.9, max 22.4), 23.2 h for 4,362 frames, under the 25 s budget; two faults found by ablation (words layer rendering the whole scene; Alpha Over black) and fixed.
- R2-7 People v2 (bpeople2.py, char_sheet2.py): hair masses, hands with fingers, cloth folds, proportions, skin, four expressions, the phone call, the window room. City v2 (city_sheet2.py): skyline panel first, her block, landmarks, the parallel.
- R2-8 Hero frame rebuilt on the moving test's bake: mean L* 48.4, contact shadow 24.5 %, word 5.12:1 at em 66.6 px, lamp off her head. Colour script: four acts, every pair ΔE above 10. Reference board: 8 links, our targets, palette on a true L* strip.
- R2-9 Bible text (Round 2 section, appendices G2, H, I) written; all six sheets composed and checked at full size and 480 px. DONE for this round.

---

# Round 2: what changed (supersedes the round-1 text below wherever they differ)

Fix order from review-bible-v1 §5, except the paint-over keys (the layout team is recomposing the keys in
05-keyframes; paint-overs come next round, so the reference board's targets are our own best frames for now).

## R2.1 Render rule made real (review §3 a-c)

**Decision: unchanged in kind ("painted light, baked"), now built the way it is described.** Every static asset is
baked once per act with Cycles' own texture baking (scripts/bbake.py):

1. static meshes are joined per asset (a building, the street, the quay, the trees, the lamps, the far bank), each
   with its own material copies, and get a lightmap UV ('lm', Smart UV Project, deterministic for the same geometry);
2. **SHADOW**: the act's key as a sun lamp of its real angular size (10 deg), 16 samples, so the shadow edge is a
   soft penumbra that widens with distance from the caster (it was per-vertex mottling: the "mould" misread);
3. **AO**: contact occlusion, 1.4 m, 12 samples;
4. **EMIT**: the full painted shading (albedo with dabs, coursing and grain; the key ramp on brushed normals; the baked
   shadow and AO wired in; the sky fill) with the view-dependent parts off, into one paint map per asset at about
   1.7 cm a texel (4096 px for a building; 12 cm for the far bank);
5. at render each baked asset is **one image lookup + the rim + the haze**.

Moving things are never re-baked: the cloud shades from attributes stored on its vertices (they move with the churn);
people get the live AO node (4 samples), a **shadow probe** (the baked set ray-cast from the chest toward the key, 9
rays in the 10 deg cone, keyframed per frame on an object property the materials read) and **contact-shadow decals**
under each shoe (24 % darker at the centre) and under the body (14 %), a Transparent BSDF that multiplies the ground.

Bake cost for the corner, one act: 299 s wall, 1,041 CPU-s for the corner's nine asset groups (renders/v2/mt/run2/bake_stats.json); the SHADOW bakes are the bulk (the ochre building, 8192 px: 69 s); paint maps 4096-8192 px at 1.0-1.9 cm a texel near and 9 cm on the far bank; 152 MB of maps for one act. A one-time cost per asset and act, never per frame.

**The moving test (mt_test.py)**: 60 frames (2 s at 30 fps), 1920x1080, 16 spp; the camera pushes in and pans; the
deck drifts 3 m/s and churns (a displacement of its near band whose pattern drifts); she walks toward the camera (12
walk phases as shape keys, so motion blur sees the deformation); the word rises from her phone on its own view layer
at 64 spp; motion blur (shutter 0.5); the words composited over the picture with the paper grain (1.5 %). Each
frame rendered on its own and timed, including the per-frame scene update. **Result: 60 frames, wall mean **19.2 s a frame** (median 18.9, 95th percentile 21.0, max 22.4 on the first frame), CPU 69.3 s a frame (17.3 s on 4 cores; mean machine load 3.6, so the wall time is what we got on the shared machine). The whole film at that mean: **23.2 h for 4,362 frames, 23 % under the 25 s budget.** Clip: renders/v2/mt/run2/moving_test.mp4; per frame: frame_times.json. (The same shot before the two fixes below cost 45-57 s a frame: renders/v2/mt/run1.).**

Two faults were found and fixed by measuring (ablation on frame 30, renders/v2/mt/abl/ablation.json): (a) objects
linked to the scene's master collection cannot be excluded from a view layer, so the words layer was rendering the
whole scene at 64 spp (+37 s a frame) - the set now lives in its own collection; (b) Alpha Over read the sky-less
words layer as opaque black (black holes in the sky) - the words are composited with Lighten, exact for cream text on
darker ground, which is the only place must-read text may sit. Cost split (frame 30): the baked set and her about
5.5 s, the deck about 11.5 s, motion blur about 6 s, the words layer about 1-2 s once isolated.

**Texture kept after baking** (shaded plaster, the ochre corner building in the west row's shadow, frame 20: **mid relief 6.9 %, fine grain 3.1 %**; in the hero frame 12.0 % / 4.0 %. Review-bible-v1 measured 3.46 % as authored and 0.37 % for the image stand-in; the rule is mid relief 3 % or more and fine grain 4 % or less. **Cobbles still fail fine grain: 8.0-11.9 % against 4 %**: their joints are a high-frequency pattern at street distance (and before baking too). Fix next round in alb_cobble (wider, softer joints, joint value closer to the stone), then re-bake the street group only).

**Budget**: holds at 19.2 s with 23 % headroom on this shot. Measured costs (frame 30): the deck about 11.5 s, motion blur about 6 s, the baked set and her about 5.5 s, the words layer 1-2 s. If a heavier shot (more people, the region-scale deck) breaks 25 s, the order of cuts, cheapest to the picture first: (1) motion blur off on the deck only (it drifts 3 m/s at 600 m or more: well under a pixel of blur; not yet measured); (2) the deck's two far bands merged into one at voxel 26 m; (3) the words layer at 32 spp; (4) a 720p master as the last resort. Previews stay at 960x540.

## R2.2 The token cloud (review §4.3)

**Build chosen by test (appendix G2): heads placed by rule, one SDF union, a mesh, a painted material whose every
input is an attribute computed analytically from the heads.** A volume was tested and rejected (10.1 s at 960x540 for
one cell at 64 spp, brown and banded without multiple scattering; the deck is dozens of cells at four times the
pixels). What makes it read as cumulus now:
- **shape**: masses lifted (centres 0.56-0.66 r above the condensation level) so the flat base is narrower than the
  cloud and the round sides bulge out above it; children over a wide cap (13 / 9 / 7 per parent at 108 / 92 / 80 deg)
  so they cover their parent (no smooth parent dome shows: the "potato with warts" read); pouches hang in the foot band;
- **closed meshes**: the SDF mean and fillet filters opened 1,220-35,484 boundary edges a cell (the bright "chips");
  both are off, every build reports its boundary edges, and every one this round reports 0;
- **one material** (cloud2.mat_cloud2): the light value from the big form only (no ball gradient per head; dough and
  clay came from that), the small heads only modulating it with a soft painted cleft; three value groups through one
  ramp (lit #F2D3BE-#F8EADF, mid #C9A9B8, base #4E4058-#6A5670); no specular; no ray-traced occlusion in creases (a
  smooth crease term between the big masses only); the base colour by the big form and height only (by each small
  head's normal it drew dark crescents under every bubble); a silver lining on the outer silhouette only; honey only in
  soft glow pools in the base and from within for the seed; dabs fade with distance before they alias;
- **smooth attributes**: every attribute is a smooth function of position (a softmin over the nearest heads, the big
  heads always included); the nearest-owner switch drew stripes and flakes.
- **the deck from the street**: rows of overlapping cells at 28 deg to the streets with narrow sky lanes, four
  distance bands (voxel 3.2 / 6 / 12 / 26 m, heads under 2.6 voxels culled), 2.9 M vertices. A fully closed ceiling
  was tested and read as an overcast lid with shards; see doubts.

## R2.3 People (review §4.4; scripts/bpeople2.py)
Hair: one smooth cap and 3-5 oriented locks hugging the head, a painted sheen band, no grooves. Hands: a palm, four
fingers (two joints each) and a thumb, curled per pose (relaxed 0.52, the phone held, pointing with the index straight).
Cloth: flat-dyed (cloth2: broad fold values, dabs 3.5 %, no weave, no bump) with geometric folds at the elbow (two
rings) and waist, a ribbed hem and cuff as the only knit cue. Body: shoulders 1.2x the waist, the sleeve starts
inside the torso (no ball), neck 0.46 of the head width, a curve of action (spine 0.06 sideways, the head rolled
back). Skin: the key desaturated 30 % on skin; no bump, dabs 2 %. Expressions: smile 2x the old curve (3x read as a
scar), curious, talk (an open D with a dark inside), surprised (brows +40 %, eyes 1.44x, an o), all moved onto the
jaw surface (round 1's mouths sank into the jaw: the "smirk"). The phone call: elbow forward, the phone a clear dark
slab from ear to mouth with a lit edge, the free hand open at the chest, mouth open. The window room: the open
casement 3.2 m with no mullion, her on its centre line, a side wall, a shelf with books, a framed picture, a desk lamp
(base, arm, cone shade, bulb) whose pool lights the desk and room, faint sky in the side panes.

## R2.4 City (review §4.5; scripts/city_sheet2.py)
The skyline panel first: the old town's riverfront from the far quay under the deck; widths, floors, styles and roofs
from designed 12-step sequences (mansards on brick, gables on plaster, flat with cornice on stone), rows stepping back
and rising toward the mid city, the clock tower with a belfry stage, the market dome with 8 ribs and a lantern, the
far third as soft hazed planes (haze 30 % at 3 km), warm windows only as clusters in the nearest row (2-4 bays over
1-3 floors, about 45 % of the buildings, one dark window inside each cluster), trees along the quay. Her block in its
street (one stone tone, one window type per floor, no slits), the landmarks in context (the bridge lands on its banks
over the river), and the parallel in one frame (the plant: stacks 1.6x thicker and 0.7x as tall, the hall 2x longer
with lit tall windows; the feeder beside the street with soft elongated electron pulses; the cloud above right with one
thread per roof; the same block between them). Roof tiles 20 % less saturated (#9E6A5A) for a quieter stage.

## R2.5 The hero frame (review §4.1)
Rebuilt on the moving test's bake (the timed build is the shown build): the moving test's set, bake and deck, her (bpeople2) on the east pavement looking up from her phone, rendered in 20-24 s (a still: no motion blur; shared CPU). Measured (renders/v2/hero/):
- **value key**: frame mean L* 48.4 (target 45-50; v1 35). The shade colour is now #B8A8C4 (was #6B5A78), the fill 0.40; the brick is lighter (#A86C5A). The shaded west brick between window rows is L* 35.8: still under the 40-48 target, because the brick's own value is low (see doubts);
- **her contact shadow**: 24.5 % darker next to her shoes (decal on/off difference, renders/v2/hero/hero_v2_nodecal.png; rule 15-30 %; v1 0 %); she stands in the west row's shadow (the probe), lit by the sky fill;
- **the word**: "is it open?" in front of the shaded west wall, between its first- and second-floor windows, turned part-way to the wall so its baseline runs with the window rows; em 66.6 px at 14.2 m; ring contrast 5.12:1 (ring 95th percentile 0.136); ring median 0.087 against the band beyond 0.088 (no halo or patch); ink x 276-627, rows 597-685 (inside title-safe); its source a trail of nine small cream motes on one arc back to her phone over the street;
- **the lamp**: the posts moved to y 17 (west) and 24 (east); the east post clears her head by about three head widths on screen;
- **the far bank**: soft planes, roofs and a few warm window clusters, no grid; the ochre plaster 25 % less saturated; the deck over the city fills the sky above the street.

## R2.6 Colour script (review §4.6; colour_script.py, acts.py)
One look and one sky per act (acts.py), keys rendered from our scenes in each act's light and smoothed the same
way (edge-preserving, into flat value shapes), each with a value strip (mean and focal L*) and three swatches:
- **the four acts** (colour-script.jpg; numbers in renders/v2/cs/colour_script_stats.json): act 1 lavender dusk,
  mean L* 50, Lab (50, 11, -2); act 2 rose dusk, L* 51, Lab (51, 21, -5); act 3 blue hour into night, L* 31,
  Lab (31, 5, -13); act 4 warm dusk, L* 59, Lab (59, 12, 4);
- **how far apart**: ΔE76 act 1 to 2 = 10.2, 1 to 3 = 23.4, 1 to 4 = 10.4 (act 4 is warmer: b* +5.3), 2 to 4 = 14.7.
  Every pair is above 10, so no two acts read as the same light (v1: all four keys within ΔE 4);
- **the value arc**: mid-light (50) for the arrival, the same value but rosier for the rain and the parallel, the one
  dark act (31) for the history and the window, the brightest act (59) for the grown cloud and the invitation;
- **the keys**: nine keys, two or three per act, each the real scene from this round's scripts in its act's light
  (her street, the skyline, the parallel, the night land with and without honey, the window, the seed, the grown deck);
  "painted over" here means an edge-preserving smoothing into value shapes only, with no drawn outlines. They are
  rendered keys, not hand-painted keys; the paint-over is next round's job, after layout recomposes the frames.
- **known weak keys**: the night land (k5/k6) reads as a node graph of lit towns joined by roads, and the honey push
  in k6 barely moves its mean (L* 22.5 both); k9 reuses the skyline camera of k2 in act 4 light.

## R2.7 Reference board (review §4.2; ref_board.py)
Eight outside references as links with the one quality we take from each (no images copied), our own target frames
from this round, and the working palette cut to 14 film colours and 4 meaning colours, each with its L* on a value
strip.

# The look, on one page (round 1; where round 2 above differs, round 2 holds)

**One sentence.** Quadrillion looks like a painted storybook made in 3D: soft, rounded, hand-made forms; painted light that always has a
direction, with cast and contact shadows in a warm mauve (never black); a painted dab on every large surface; no outlines; a quiet dusk
city as the stage, and one luminous character, the token cloud, whose honey light is the only warm accent outdoors.

**Render rule (decided by test, appendix A): "painted light, baked", in Cycles.** Every surface is shaded by the painted colour model in its
shader (emission output, so no light-sampling noise): an analytic key direction per act, a painted ramp from the shadow colour to the lit
colour, brushed normals that break the terminator into strokes, the sky fill from above, a rim on silhouettes, depth haze. The two things
an emission shader cannot see are baked once per asset and act: the key's **cast shadows** (`keyvis`, rays toward the key over its 10 deg
angular size) and **contact occlusion** (`aovis`, 1.4 m), both as vertex attributes (`scripts/bshadow.py`); the procedural albedo and
height are baked to image textures at the asset stage. Measured: **21.1 s a frame** at 1920x1080, 16 spp, worst case (box-projected
lookups); real lights cost 85-90 s (Cycles) and 63 s (EEVEE), so they are out. The look is the same as EEVEE's Shader-to-RGB look
(compare render-rule-test.jpg (c) and (g)), at a third of the cost and with no noise.

| Topic | Rule |
|---|---|
| **Shape** | Soft and hand-made. Buildings: rounded corners r 0.22-0.35 m, bands with soft profiles, roofs overhang 0.3 m, a fixed lean of at most 0.25 deg per building (from its id). Cloud: big masses, heads at three scales, flat base. People: rounded masses, 5 heads tall, large head and hands. Nothing sharp, nothing ruler-perfect, nothing random (every variation is a hash of an id). |
| **Edges** | No outlines anywhere. Form edges read by value (lit plane against shade plane), by the rim (warm on silhouettes against the key), by soft bevels catching light, and on the cloud by a painted, dab-broken alpha edge. |
| **Surface** | Every surface over 10 % of the frame carries painted dabs in object or world space (stable in motion) plus a fine material tooth: fine grain 1.5-4 %, mid relief 3-8 % (appendix C method). Brick shows its coursing at 28 % under the dabs, stone at 55 %; plaster is mottled and rain-washed; cobbles are stones with soft joints. One screen-space paper grain at 1.5 % (fixed seed) is added at the composite. |
| **Light** | Key per act (table in section 4), shadow colour warm mauve, contact occlusion tinted, rim from the key on silhouettes, the sky fill from above. Lit and shaded faces of one material differ by at least 1.6x in luminance. Cast shadows always (baked). |
| **Atmosphere** | Depth haze in the shader toward the act's haze colour: 30 % by the far side of every stage (about 250 m at street scale, 3 km at city scale, 60 km at region scale); far things lower in contrast and warmer-cooler toward the sky. No volumes. |
| **Colour** | Stage at about 0.4 of full saturation; the one meaning per colour of shot plan 2.2 kept (cream words, honey tokens, electric current, ink). Colour script: colour-script.jpg. |
| **Type** | Lora SemiBold, cream light #FCF3E0 (words) emissive, never graded, em >= 63 px, inside title-safe, ring contrast >= 4.5:1, no halo or patch; board in Nothing You Could Do. No on-screen text says the model "learns". |
| **The cloud** | One design (cloud-model-sheet.jpg). |
| **People** | Soft puppets with swept limbs (character-sheet.jpg). |
| **City** | Three districts, a landmark set, her block, the 2017 house, the power station (city-sheet.jpg). |

---

## 1. Render rule

See appendix A for the full test. Decision and reasons:

1. **Appeal.** The look needs light with a direction, cast and contact shadows and painted surfaces. The emission-only rule had none of
   them (render-rule-test.jpg (b)); the painted rule has all of them (g).
2. **Noise and flicker.** At 16 spp a real-light render is grainy without a denoiser (a), and OIDN on a moving shot smears and flickers
   (style guide v3 §9.2 measured this for glyphs). The painted rule samples no lights: its only noise is anti-aliasing, so the 16 spp
   frame is clean without a denoiser.
3. **Cost.** Measured floor (flat textures, 960x540 x 4): emit 9.0 s, painted 9.9 s, Cycles real lights 64.8 s, EEVEE 93.2 s. With the
   bible's textures as image lookups (box-projected, worst case) the painted rule measured **21.1 s**, under the 25 s budget. UV-mapped
   bakes take one lookup instead of three, so the asset stage should land nearer 13-15 s; the stage-5 test shot must confirm it with
   motion blur and re-sync before any shot is built.
4. **Control.** The key direction is an artistic choice per act (a painted cheat where the physical sun is below the horizon), the
   ramp is a palette, the shadow colour is a swatch: every value is named and seeded, so randomness stays under 1 %.
5. **Cost of the choice (honest).** Baking adds a step per asset and act: `keyvis` (about 15 s for 90k vertices in Python) and
   `aovis` (about 12 s for 33k). Moving objects (people, the cloud's churn) re-bake per frame or use the live AO node (people are small
   on screen; measured cost of the AO node at 4 samples: about 2.4 s a 960x540 frame over the whole frame, so on figures alone it is
   negligible). Kuwahara (f) is rejected: +20 s and it smears type and far windows.

## 2. Shape language and edges

- **Buildings**: soft solids. Corners are quarter-round columns (r 0.28 m; 0.5 m far), plinths, string courses and cornices are rounded
  prisms proud of the wall (0.05-0.30 m), roofs overhang 0.3 m and carry chimneys or plant boxes. Real window openings with 0.26 m
  reveals, frames and glazing bars, sills proud 0.09 m. The silhouette against the sky is a skyline of roof shapes (mansards, gables,
  set-backs), never a box edge.
- **The cloud**: masses wider than tall (ellipsoid heads 1.25:1:0.78), heads at three scales embedded in each other, one tower per bank,
  a flat base with soft pouches. Cauliflower relief on the tops only.
- **People**: round heads (head 1/5 of height), soft tapered torsos, limbs as one swept tube each, large mitten hands with a thumb,
  big rounded shoes. Every joint is inside a continuous sweep or an overlap.
- **Edges**: no line art. Grease Pencil is kept for the 2017 board's marker only (shot plan §5.1 #15).

## 3. Texture and surface rules (measurable)

| Surface | Recipe (scripts/blib.py) | Minimum |
|---|---|---|
| Brick (old town) | Brick texture 0.23 x 0.077 m at 28 % over the brick colour, painted dabs 0.3-1 m (+-11 %), mottling (+-8 %), height from courses and dabs | fine 1.5-4 %, mid 3-8 % on any wall > 10 % of frame |
| Plaster (mid city) | base colour, dabs 0.15-0.8 m (+-9 %), mottling (+-7 %), vertical rain-wash (+-6 %), fine tooth (+-2.8 %) | same |
| Stone (new town, her block) | coursing 0.9 x 0.42 m at 55 %, dabs (+-8 %), mottling, tooth | same |
| Roofs | slate or clay courses along the eaves, dabs (+-10 %), mottling (+-12 %) | same |
| Cobbles, paving | Voronoi stones with soft joints, dabs (+-10 %) | same |
| Cloth | 2-3 soft fold shapes (stretched noise, never stripes), fine weave (+-3 %), dabs | visible folds at 150 px |
| Hair | masses with soft strand grooves (+-7 %) | grooves read on close-ups only |
| Skin | smooth, faint dabs (+-4 %), cheeks warm | no texture noise on faces |
| Cloud | dabs scaled to distance (150 m at the deck), brushed normals 0.06, value groups from the ramp, cauliflower relief on up-facing parts | no fleece: fine grain under 4 % on the cloud |
| Water | the sky's colours by view angle, horizontal ripple dabs that break the reflection into strokes | never a flat fill |
| Screen | one fixed paper grain at 1.5 % in the composite | <= 2 % |

Every pattern lives in object or world space, so it stays on its surface in motion (no swimming); nothing is reseeded per frame.

## 4. Lighting design per act

The film's camera faces west, into the afterglow (shot plan §1). So in Act 1 and Act 4 most things are seen **against the key**: the faces
turned to the camera are in the warm mauve shade, the crests, roofs and silhouettes carry a warm rim, and the lit faces are the ones
turned south and west. That contre-jour structure is what makes the city read as a skyline (lit tops over a quiet shaded base) and keeps
the stage quiet behind the characters.

| Beat | Key (direction, colour x albedo) | Shadow colour | Fill (sky from above) | Rim | Haze |
|---|---|---|---|---|---|
| Act 1 dusk (0:00-0:38) | afterglow, west-south-west, painted at 20-25 deg up, #FFDCBC x 1.10 | #6B5A78 | #8E86B0 x 0.22 | #FFC79A | #A99CB4 |
| Act 2 rose dusk (0:39-0:58) | the same direction, #F6BFA0 x 1.0 | #5E4A6E | #8A76A8 | #FFB48C | #9C86AA |
| Act 2 blue hour, the power station (0:58-1:09) | #C8B8D8 x 0.85; electric #CFE0F2 on wires only | #47496E | #6670A0 | #C0C8F0 | #6E74A0 |
| Act 2 above the deck and from space (1:09-1:23) | the limb's band, raking, #F0B890 | #3E3E62 | #4E5888 | #FFC090 | #2E3456 (40 km) |
| Act 3 night outside (1:23-2:00) | moonlit sky, #8E9CC8 x 0.55 | #33354E | #465080 | #8EA4D0 | #3A3E5C |
| Act 3 the 2017 room | the brass lamp, front-left, #FFD49A x 1.1, contact occlusion 0.4 m | #5E4A52 | #6E6A8E x 0.18 | cool window rim #9FB2D6 | none |
| Act 4 return to dusk (2:00-2:25) | west, #FFD0AE x 1.05 (a touch warmer than Act 1) | #62527A | #8A80B4 | #FFC294 | #A294B6 |
| Rooms at dusk (lines 14-17, 38) | the room's lamp, #FFE0B8 x 1.05 | #6E5C74 | #8A92BC | cool window rim #C8D2F4 | none |

## 5. The token cloud: one design (cloud-model-sheet.jpg)

- **Form** (`bcloud.puffs_bank`, `puffs_cumulus`, `cumulus_mesh`): the deck's face is a bank of overlapping cumulus cells, each with base
  masses, mid heads and crest heads (three scales, unequal spacing), one cell towering. A flat base at 600 m with soft pouches (cells
  85 m, depth 24 m, size varying by a coarse hash). Metaball union, then displacement: one broad octave everywhere, two finer octaves
  on up-facing surfaces only (cauliflower tops, smooth sides).
- **Value groups** (`mat_cloud`): shadow #8E7C9E -> soft mid #C9A9B8 -> a crisp step to lit #F2D3BE -> top #F6E6DA; the sky lights the
  tops (so with the key behind, tops stay brightest: R83-2); the foot darkens toward #B8A4B4 x by height; the underside is dark
  mauve-grey #4E4058 with pouch bellies lit softly from the west (#5E4C62); a warm rim #FFE4C2 on crests and tops only.
- **Honey** only where light from within leaks through: **glow pockets** on the underside (soft round pools at about half of the
  points of a 380 m lattice, never a network: a network read as honeycomb), the newborn seed and the film (a uniform inner glow,
  glow 0.45-0.6). Never on lit tops.
- **Edges**: a painted silhouette (alpha from facing over 14 %, broken by the dab field).
- **Appearances**: face side-on (backlit), three-quarter below, underside from below, top from above, the seed (flat-based, wider than
  tall, motes rising in five lanes leaning 35 deg), the film (a thin translucent honey sheet with a continuous lobed roll at its
  front), the rain (one faint honey thread per roof, beads sliding down; never crossing, never over streets).

## 6. Characters (character-sheet.jpg)

- **Approach**: the shot plan's puppet approach is kept (procedural loops, exact poses), but the parts are no longer rigid: each limb is
  one tube swept through its IK chain every frame (`bpeople.sweep`), so no joint ever shows, and torsos are lathed clothing shapes. This
  replaces both the metaball sheet (v3) and plan §2.1's "rigid parts" (to be reconciled in the plan by the production lead).
- **Proportion**: adults 5 heads (the men 5.1-5.2), the son 4.2; head width 0.82 head; large mitten hands with a thumb; big shoes.
- **Faces**: dark oval eyes with a cream catch-light, curved brows, a soft nose, a mouth curve (or an open shape), warm cheeks;
  expressions by brow height and tilt, eye scale, mouth shape and gaze (neutral, smile, curious, talk, surprised, focused).
- **Cast** (colours on the reference board): her (green jumper, brown bob), the woman on the phone (coral blouse, plum skirt, bun), the
  lease reader (blue shirt, auburn quiff), the older man (camel cardigan, grey hair, beard, glasses), the father (rust shirt, beard),
  the son (yellow hoodie, curls), and the 2017 team: a woman with glasses and a ponytail (violet jumper), a man in a cream shirt, a man
  in a blue hoodie with glasses and beard. Each has one garment of mid-light value that separates from a darker room.
- **Read at window distance**: every key pose passes the silhouette test at 150 px (the sheet's strip).

## 7. City and buildings (city-sheet.jpg)

- **Old town**: brick #9A604E/#8E5848 (mortar #A88676), white sashes #E6DCC8 with glazing bars, stone lintels, slate mansards with dormers
  and chimney stacks. **Mid city**: plaster cream #D6C6A8, ochre #C4A682, sage #A9B298, rose #C8A39A, casements with shutters, clay
  tiles #A8604A, string courses. **New town**: pale stone #C8BCA8 coursed, dark slim frames, set-backs, flat roofs with plant boxes.
- **Landmarks**: the clock tower (stone, copper-green spire, cream clock face), the domed market hall (rotunda and copper dome), the
  three-arch stone bridge.
- **Her block**: pale stone #D7CDB9, six storeys, top-floor double casements 2.8 m on a 4.5 m pitch at 22 m, skylights.
- **The 2017 house**: narrow red brick #A0563E, a green timber ground floor #3F6A58 (a former shopfront), cream surrounds, two tall east
  casements on the second floor lit by the brass lamp: the one green-and-red house in a brown-and-cream old town.
- **Power station and grid**: a brick turbine hall with tall windows, four banded stacks, lattice pylons, catenary wires.
- **The two streams**: electrons are pale blue #CFE0F2 pulses along wires (plant -> pylon -> posts -> lamps), at a constant speed;
  tokens are honey #E8A94A beads down faint threads (cloud -> roof -> room). They share no path and never cross.

## 8. Type treatment

Kept from the style guide v3 (all measured there): Lora SemiBold cream light #FCF3E0 for words, emissive, never graded or hazed; em
>= 63 px at 1080p; title-safe; ring contrast >= 4.5:1 at the ring's 95th percentile; no halo or patch. The test frame's word "is it
open?" (em 67.5 px from the camera geometry): appendix C. The board's handwriting in Nothing You Could Do, marker ink with density
variation. No on-screen text says the model "learns" (the narration's "learn" stays in the voice only).

---

# Appendices

## A. The render-rule test (render-rule-test.jpg; scripts/rr_test.py, run_rr*.sh; renders/rr/log.txt)

Scene: an old-town street running north to the quay at dusk; brick and plaster blocks with real openings (91k vertices), cobbles,
lamps with halos, quay trees, the river, a far bank with a clock tower, one cumulus over it, her on the pavement, the word "is it
open?" rising from her phone. 1920x1080, 16 spp, 4 CPU cores, Persistent Data, the second (warm) render timed.

| Rule | Warm s/frame | Notes |
|---|---|---|
| (a) Cycles real lights (sun + sky dome, 2 bounces), no denoiser | 90.2 | grainy, dull |
| (a2) the same + OIDN | 85.4 | clean; 3.4x budget |
| (b) Cycles emission-only, pre-lit (v3 rule) | 17.3 | flat, no shadows |
| (c) EEVEE Diffuse -> Shader to RGB -> ramp, real shadows | 63.0 (cold 148.5) | software OpenGL on this CPU |
| (d) Cycles painted light, AO node 8 samples | 37.7 | no cast shadows |
| (d) + baked key shadows, AO node 4 | 42.8 (machine shared) | |
| (e) Cycles Toon BSDF + real key + painted shade | 109.4 | real cast shadows |
| (e2) the same + OIDN | 151.6 | |
| (f) (d) + anisotropic Kuwahara | 57.2 | smears type and far windows |
| (g) **painted, baked shadows + baked AO, procedural textures** | 29.0 (CPU time / 4) | the look as authored |
| (g) **painted, baked shadows + baked AO, image textures (timing stand-in)** | **21.1** (wall 21.4, load 3.7) | the chosen rule |

Floors (flat textures, no AO, 960x540, CPU time / 4, x4 for 1080p): emit 2.25 (9.0), painted 2.48 (9.9), real 16.2 (64.8), EEVEE 23.3 (93.2).
Profile of (d) at 960x540: procedural textures about 43 % of the frame cost, the AO node about 24 %, the cloud's transparency under 2 %.

**Caveat.** Another team's renders shared the CPU during part of the batch (load average up to 5.7). From run (d)+keyvis on, every
time is also logged as CPU time / 4 (the quiet-machine equivalent); runs (a)-(f) were wall time and may be inflated by up to about
a third. The ranking does not change: every real-light rule stays above twice the budget even at its flat-texture floor.

## B. References (links and what we take; no image copied)

- **Wing It! (Blender Studio, 2023)**, shading and rendering blog: https://studio.blender.org/blog/shading-and-rendering-of-wing-it/ .
  EEVEE for NPR control; a subtle paper texture applied in the shader so it stays on moving objects; uniform colours with a pattern that
  varies chroma more than value; shadows kept only for key shapes; a Kuwahara-like softening (native since Blender 4.0). We take: the
  paper grain anchored in object space, chroma-led patterns, simplified shadows; we reject the outline strips (our look has no lines).
- **Project Gold (Blender Studio)**, painting clouds with brushstrokes: https://studio.blender.org/blog/painting-clouds-with-brushstrokes .
  Painted clouds that sit in 3D, catch light and parallax; the underside sculpted to recede; strokes following the form only loosely.
  We take: depth-led cloud forms and form-loose painted breakup (our dab field and painted alpha edge), not the stroke geometry.
- **Sprite Fright (Blender Studio, 2021)**, lighting and rendering master class: https://studio.blender.org/blog/Sprite-Fright-Master-Class-Lighting-Rendering/ .
  Cycles at 200 spp with OIDN, procedural materials for every object, the environment lighting hidden from camera so the background
  stays stylised. We take: procedural material authoring and a stylised camera-only sky; their sample count is out of our budget.
- **Spring (Blender Studio, 2019)**: https://studio.blender.org/films/spring . Painted skies, clouds and mountain landscapes in 3D, a
  storybook palette. We take: the painted-sky ambition (our wisped dusk sky, cloud value groups); no design is borrowed.
- **Charge (Blender Studio, 2022)** production logs: https://studio.blender.org/films/charge/production-logs/ . A counter-example: a
  graded, near-photoreal Cycles look; we take only the discipline of production logs.
- **Blender manual, Kuwahara node**: https://docs.blender.org/manual/en/dev/compositing/types/creative/kuwahara.html (tested, rejected).
- **Brushed Shading (sharktacos)**: https://sharktacos.github.io/BrushedShading/index_blender.html . Brush maps perturbing shading normals
  to turn smooth shading into painted strokes, in Cycles and EEVEE. We take the idea of brushed normals (our `brush_field` -> Bump).
- **EEVEE toon shading with Shader to RGB** (community workflow): https://github.com/TehMerow/Tutorials/wiki/Toon-Shading-with-Eevee (tested as rule c).

## C. Measurements

(see the block below, written by scripts/measure_skin.py and scripts/measure_text.py on renders/rr/h_chosen_paint_baked.png)

Measured on the chosen-rule frame `renders/rr/h_chosen_paint_baked.png` (1920x1080), method of review v3 §2.2 / §6.5
(`scripts/measure_skin.py`: fine = std(L - blur 1.5 px)/mean; mid = std(blur 1.5 - blur 10)/mean; L = relative luminance).

| Region | Mean L | Fine grain | Mid relief | Against the rule (fine 1.5-4 %, mid 3-8 %) |
|---|---|---|---|---|
| East facade, ochre plaster in the cast shadow (about 30 % of frame) | 0.060 | 2.03 % | 3.36 % | pass |
| West facade, brick in shade, between windows | 0.026 | 5.56 % | 5.06 % | **fine grain over** (coursing too crisp at this distance) |
| Cobbled roadway (about 20 % of frame) | 0.031 | 7.41 % | 5.97 % | **fine grain over** (stone joints) |
| The cumulus | 0.405 | 1.53 % | 7.67 % | pass (no fleece) |
| Sky (wisped) | 0.302 | 0.58 % | 0.77 % | not a surface; quiet by design, but it reads as a gradient |

- **Lit against shaded, same material** (ochre plaster on the east facade above and below the cast-shadow line): 0.342 against 0.061
  median, **5.6x** (rule: 1.6x or more).
- **Must-read text** ("is it open?", Lora SemiBold #FCF3E0, em 66.7 px from the camera geometry: 0.50 m at 9.6 m depth, 24 mm; ink rows
  560-630, inside title-safe): ring 2-6 px at its 95th percentile L 0.033 against the core 0.902: **11.5:1**; ring median 0.027 against
  the 6-14 px band 0.026, so **no halo or patch** (`scripts/measure_text.py`).
- **Finding on type placement**: the first placement of the same word against the mid dusk sky (L 0.27) measured **3.0:1 and failed**.
  Cream words need a background of L 0.16 or less: the deck's underside, a shaded facade, the night. The dusk sky between 5 and 30 deg
  is never a background for must-read text.
- **Render time** of this frame as authored (procedural textures, baked shadows and occlusion): 26.2 s CPU time / 4 (wall 31-49 s with
  the machine shared); the image-texture stand-in measured 21.1 s (appendix A).

## D. Files and how to reproduce

All scripts in `bible/scripts/` (run with `MESA_SHADER_CACHE_DISABLE=true python3.13 ...`):
`blib.py` (painted material system and render rules), `bgeo.py` (city kit), `bpeople.py` (people), `bcloud.py` (the cloud),
`bshadow.py` (baked key shadows and contact occlusion), `rr_test.py` + `run_rr.sh`, `run_rr2.sh`, `run_rr3.sh` (render-rule test),
`cloud_sheet.py` + `run_cloud.sh`, `char_sheet.py`, `city_sheet.py`, `ckey.py` (colour keys), `run_sheets.sh`, `run_sheets2.sh`,
`make_sheets.py` + `compose.py` (sheets), `measure_skin.py`, `measure_text.py`. Renders in `bible/renders/`; sheets:
`render-rule-test.jpg`, `reference-board.jpg`, `cloud-model-sheet.jpg`, `character-sheet.jpg`, `city-sheet.jpg`, `colour-script.jpg`.
Scene files: `renders/rr/rr_paint.blend`, `renders/rr/rr_chosen.blend` (each under 90 MB, no .blend1).

## E. What changes for the plan (for the production lead; nothing outside bible/ was edited)

1. Shot plan §5.0 rule 3 and 4: the stage renders in the painted-light rule (Cycles, emission output, no denoiser, 16 spp), with baked
   key shadows and contact occlusion per asset and act, and procedural materials baked to UV image textures at the asset stage.
2. §2.1 People: "rigid-part puppets" becomes "puppets with swept limbs" (one tube per limb through its IK chain each frame).
3. §2.1 Token deck: the honey "seams" become glow pockets (soft pools, never a network); the face is a bank of cumulus cells.
4. §5.1 asset list: every asset ships `keyvis`/`aovis` per act and its baked albedo/height images.
5. The stage-5 test shot must re-measure the painted rule with UV-baked textures, motion blur and re-sync.

## F. Honest doubts

1. **The cloud's form is still the weakest thing on the sheets.** The underside (pouches with honey pockets) and the three-quarter view
   read as cloud; the face side-on reads as a soft lavender bank but has no crisp cauliflower silhouette, the top from above reads as a
   lump, and the hero frame's cumulus reads as a soft mass with dark holes. Metaball union plus noise smooths the heads away. A cloud
   TD pass is needed before `token_deck.blend`: hand-placed head layouts (three scales, stated sizes) or a Geometry Nodes points ->
   volume -> mesh build with per-head displacement, judged at 390 px. I would not lock the cloud from these sheets.
2. **The film (Act 4) and the seed** are designs on paper more than pictures: the film panel reads as a lobed edge over a flat honey
   ceiling; the seed reads as a small honey cumulus. Both need their real shots (key frames stage) to be judged.
3. **Fine grain is over the limit on brick and cobbles** (5.6 % and 7.4 %; rule 4 %). I lowered the brick coursing to 28 % and softened
   the joints; the hero frame was re-rendered after the brick change but the joints of near cobbles are still crisp. The asset stage
   must tune both against the meter.
4. **The characters are appealing in close-up but plain**: mitten hands, simple clothes, no cloth simulation, hair that can read as a
   knitted cap in close-up. At window distance they read (silhouette test), which is what the film needs; the phone pose reads in
   silhouette as a hand at the head, so the phone needs a lit screen edge facing the camera in its shot.
5. **Render times were partly measured on a shared CPU.** Runs (a)-(f) are wall times while another team's renders were running, so
   they may be inflated; the later runs are logged as CPU time / 4 as well. The chosen rule's 21.1 s uses box-projected image lookups
   as a stand-in for baked textures; the real UV bake, motion blur (+13 % measured in v3) and per-frame re-sync (+45 % in v3's words
   test) could push a busy shot past 25 s. The stage-5 test shot must measure it; the fallbacks are fewer lookups (normal maps) and
   the 720p master.
6. **Baked key shadows are per vertex** (about 1 m on facades, 1 m on the ground), so shadow edges are soft and can crawl if a mesh is
   coarse; moving objects need per-frame re-bakes. Fine for this soft look; wrong for a hard sunlit look.
7. **The key's elevation is a painted cheat** (20-25 deg where the shot plan has the sun 3-5 deg below the horizon). It is what gives
   the facades a lit side and the streets cast shadows; a reviewer may call it physically wrong. I judged the picture first.
8. **The colour-script keys are rough** (simple stand-in compositions at 480x270). They show the value and colour arc, not frames;
   several (the film, the planet, the seed) are weak as pictures.
9. **The sky is a quiet gradient with faint wisps** (fine grain 0.6 %): right for a quiet stage, but the v3 reviewer called a plain
   sky gradient "a flat fill". If the cold review agrees, the next step is painted cloud cards at the horizon.
10. **The screen-space paper grain (1.5 %, fixed seed) is specified but not built**: it belongs to the composite stage, and none of
   these renders carries it.
11. **No cold review has seen any of this.** Everything here is my own read at full size and reduced; review v3 found misreads I did
   not see three times in a row. A fresh art reviewer should score the sheets before key frames start.

## G2. Round 2: the cloud build test (renders/v2/cloud/)

| build | what it is | one cell, 960x540 | read |
|---|---|---|---|
| volume (vol/vol_face.json) | the same heads as an SDF grid, Principled Volume, 64 spp | 11.6 s wall, 10.1 CPU-s/4 | brown and banded without multiple scattering; soft everywhere, no crisp cauliflower top; rejected |
| mesh, round-2 material (final/v2_stats.json) | 733 heads, SDF union, mesh 0.70 M vertices, 0 boundary edges | build 8.0 s once; render 3.1-3.6 s (face, below, contre, top, under) | reads as cumulus from the side, three-quarter and below; chosen |
| seed (final/v2_seed.png) | 513 heads, 0.38 M vertices | 2.1 s | a small honey cumulus; the honey from within is weak |
| deck from the street (deck_v2.log) | 4 bands, 25,696 heads, 2.93 M vertices, 0 boundary edges | build 89 s once; street view 11.8 s, straight up 9.9 s at 1080p | rows of cumulus with sky lanes near; far rows compress into a grey striped band |

Why the mesh: it is 3x cheaper a cell than the volume and it has the crisp silhouette the design needs; its softness
comes from the material (big-form value, soft clefts, a silver lining) rather than from scattering. The fault that
made round 1 read as dough and chips was not the mesh itself but (1) the per-head shading and (2) holes opened by the
SDF mean and fillet filters (1,220-35,484 boundary edges a cell); both are fixed and every build reports its holes.

## H. Round 2: files and how to reproduce (all under bible/; MESA_SHADER_CACHE_DISABLE=true for every run)

- Library: scripts/blib.py (painted materials, LOOK_DUSK2), bbake.py (Cycles UV bakes), cloud2.py (cloud build,
  deck, material), bpeople2.py (people v2), corner.py (the moving-test set), acts.py (look, sky, cloud colour per act).
- Sheets: make_sheets2.py composes render-rule-test.jpg, cloud-model-sheet.jpg, character-sheet.jpg, city-sheet.jpg
  from renders/v2; colour_script.py renders and composes colour-script.jpg; ref_board.py composes reference-board.jpg.
- Tests: mt_test.py (the moving test; `--ablate` for the cost split), cloud_test2.py (cell views), deck_test.py (the deck
  from the street), hero.py (the hero frame; `--no-decal` for the contact-shadow measure), measure_skin.py (texture
  grain and relief), measure_text.py (em, ring contrast, halo, title-safe).
- Chains: run_round2.sh, run_round2b.sh, run_cs.sh. Renders: renders/v2/ (792 MB including the 152 MB bake of one act).
  Round-1 sheets are kept in bible/v1/. No .blend is saved this round (every scene is built by script); no .blend1.

## I. Round 2: honest doubts

1. **No painted key yet.** The reference board's targets are our own best frames; a hand paint-over of the hero frame
   (next round, after layout recomposes) is still the real definition of "finished".
2. **The deck is rows of cells with sky lanes**, not the plan's continuous deck: the continuous ceiling read as an
   overcast lid. From the street, the far rows compress into a grey striped band; a painted far-deck card or merged far
   bands is the next try. Straight up, the underside is still a flat base with glow pools; the seed's honey is weak; the
   cliff view is only a distant strip; the film panel is not rebuilt.
3. **Two measures still fail**: cobbles fine grain 8.0-11.9 % (rule 4 %), and the shaded west brick in the hero frame is
   L* 35.8 (target 40-48) while the frame mean passes (48.4).
4. **The moving test used the round-1 walking puppet**: bpeople2 has a walk pose but the new figure (fingers, folds, locks) is not yet timed or checked in motion, and the test's word crosses the lit
   facade early in its rise; the 19.2 s timing is for this shot on a shared machine (load 3.6). The words are composited
   with Lighten, which is exact only for light text on darker ground.
5. **People**: hands, cloth folds and expressions now read, but the hair still reads as a bowl or helmet at sheet size
   and the skirt as a bell; the new rig has not been seen walking.
6. **City**: the skyline is a riverfront with designed variation and window clusters (no sea of windows), but the
   facades are toy-like up close, the deck over them is heavy, and the landmarks and parallel panels read as diagrams.
7. **Colour script**: the four acts now differ (every pair ΔE above 10), but the keys are smoothed renders, the night
   land reads as a node graph, and the honey push in k6 hardly moves its value.
8. **No cold review has seen round 2.** All judgments here are mine, at full size and 480 px.
