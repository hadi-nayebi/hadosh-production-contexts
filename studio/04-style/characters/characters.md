# Characters v3: rigged quad-mesh cast (character team)

## Progress log (newest last; read this first after a cut)
- 2027-01-01 07:30 Read review-lookdev-v1 (people 2/10: one body for all nine, tube limbs, small dead eyes, plastic skin, mitten hands, SDF re-mesh per pose cannot animate), concepts KF01/KF12/KF26/KF36 and concepts.md, shot-plan cast rows (her bob R84-2; family of room 2: mother, father, son; neighbour on the balcony KF12; 2017 team of three, the writer at the board KF26; grandfather reading), script v8, old kit lcast.py (nine designs kept as the cast list). Machine quiet (load 0.1). Plan: design sheet first; then one Python kit (ckit.py) building quad meshes (head by quad-sphere projected on a designed SDF and relaxed, lofted garments with modelled folds and hems, five-finger hands, clumped hair lofts, separate eyes/lids/brows/mouth), one armature with IK controls, per-part bone-distance weights, painted Cycles materials; each character saved to blend/.
- 2027-01-01 08:20 Kit written and working (scripts/ccore.py, chead.py, cbody.py, chair.py, crig.py, cmat.py, cdesigns.py, cbuild.py, cposes.py, crender.py). All nine characters build in 2-4 s each to blend/<name>.blend (1.2-1.4 MB, 29-36k base faces before subdivision). Fixed on the way: new shape keys default to value 1 in Blender 5.3 (the smile+open keys were both on: set to 0); V-neck mask drawn from a signed-distance attribute in the shader (crisp edge); sleeve caps sank below the shoulder line (no shoulder knobs); head sinks 0.1 h into the collar (no stalk neck); trouser tops inside the pelvis (no hem notch). Typing pose by IK proven (five fingers on the keys). Next: sheets (lineup/turnaround, faces, hands, poses, size test, moving test), timing, designs.md.
- 2027-01-01 08:33 Sheets staged and checked at full size; fixes from looking at them: typing hands pulled back onto the keys (fingertips went through the lid), laptop hinge on the far side, board staged as in KF26 (board on her right, the line running ahead of her, face 3/4), under-collar points no longer cut through the knit, sleeve cap starts at the joint (shoulder knobs gone), torso top capped (no dark gap at the collar when the head turns). Final chain running: faces, turnaround, lineup, poses, size test (32 spp + OIDN, and 16 spp raw), moving test.
- 2027-01-01 08:58 Done: all sheets, nine .blend files, moving test, timing (Cycles chosen, EEVEE rejected), designs.md, this file.

## What was built (method)

1. **Design sheet first**: `designs.md` and `designs.jpg` (heights, head ratios, builds, garments, hair, palettes, with the reason for each choice) from KF01, KF12, KF26, KF36 and the shot plan. Numbers live in `scripts/cdesigns.py`.
2. **Geometry, all Python, all quads** (`scripts/`):
   - `chead.py` head: a quad sphere (26 x 26 per cube face) projected onto a designed SDF (cranium, cheek and jaw masses, soft chin, nose and bridge, eye sockets, neck) and relaxed on it, so the topology is even and animatable; painted skin in vertex colours (blush, nose tip, soft lips, socket and under-chin warmth, age lines for the grandfather, freckles for the writer, beard shadow for the coder). Separate eyeballs (lat-long around the look axis, so iris rings are exact), two fixed catchlights, arched upper and lower lid shells with a lash band, brows, ears, and a mouth mesh. Shape keys: head `open`/`smile`, mouth `open`/`smile`.
   - `cbody.py` garments as lofted quad shells on the skeleton: torso shell (40 around) with rib hem and blousing, neckline ring, V-neck and button band for cardigans (the V drawn from a signed-distance attribute, so the edge is crisp under subdivision), shirt placket, collar sheets, hood roll and drawstrings; sleeves with shoulder caps, elbow wedge folds and rib cuffs (or rolled sleeves over bare forearms); trousers (pelvis and legs with knee and hem-break folds) or an A-line pleated skirt over bare shins; shoes. Hands: palm projected on a small SDF, four fingers and an opposed thumb as lofts with knuckle bulges, nails and knuckle tint.
   - `chair.py` hair: dark under-cap on the scalp region, then clumps as lens-section tapered tubes on designed paths (bob, top knot/messy bun, ponytail, short side-parted, curls, silver horseshoe), two layers, fixed flyaways.
   - `crig.py` armature (about 70 bones), IK arms and legs with calibrated poles, per-part distance weights (see designs.md), Armature then Subdivision (render level 2) on every part.
   - `cmat.py` materials (Cycles, no subsurface): skin with a warm translucent terminator lobe and sheen; fabric with brush dabs built in the material along each garment's UV flow plus knit courses and rib bump; hair streaks with an anisotropic highlight along the clump UV; eyes with iris/limbal/pupil rings and a coat.
3. **Saved**: `blend/<name>.blend`, one collection `CH_<name>` with the armature `<name>_rig` and all parts, 1.2-1.4 MB each, compressed, no .blend1. Shots append or link the collection; every pose in the sheets was made on the collection appended from these files.
4. **Poses and tests**: `scripts/cposes.py` (idle, typing, phone call, reading, writing, seated, passing a dish, expressions), `csheets.py` (panels), `t_size.py` (size test and timing), `t_moving.py` (3 s moving test), `ccompose.py` (sheets). Build everything: `MESA_SHADER_CACHE_DISABLE=true python3.13 scripts/cbuild.py` (about 30 s for all nine).

## Outputs

- `designs.jpg`, `designs.md`: the design sheet.
- `lineup.jpg`: the nine in a relaxed idle set by the armature, and her turnaround (front, 3/4, side, back) beside KF01.
- `faces.jpg`: her six expressions (neutral, smile, talking, surprised, reading, blink) and the other eight, head about 190 px; a strip at about 120 px.
- `hands.jpg`: typing, phone grip, holding a page, marker grip, passing the dish.
- `poses.jpg`: typing, phone call at the ear with a hand on the railing, reading a page held up into lamp light, writing on the board (KF26 staging), passing a dish (mother, father, son).
- `sizetest.jpg`: her in the warm window at 1920x1080, 35 mm from 4.5 m, with the 1:1 crop, phone size, KF01, the characters-only layer and times.
- `renders/moving_test.mp4`: 3 s, 24 fps, 960x540: typing fingers and hands, the head turning from the screen toward the window and back, a blink, the smile rising (frames in `frames/moving/`).

## Render times (Cycles CPU, 4 threads, this machine; load noted, about 4 = this render alone)

| Test | Settings | Time |
|---|---|---|
| Size test, characters' own layer (environment held out) | 1920x1080, 32 spp adaptive + OIDN, subdivision render level 2 | **9.1 s** (load 3.8) |
| same | 16 spp, no denoiser | 7.9 s (grainy on skin) |
| Size test, beauty with the placeholder set | 32 spp + OIDN | 31.9 s (the set is not mine; its time is for scale only) |
| Size test in EEVEE (software GL) | 32 TAA samples | 85.1 s beauty, 84.5 s characters layer: rejected (3.4x over the whole 25 s budget, and less warm) |
| Moving test | 960x540, 16 spp + OIDN | 9.3 s a frame (72 frames) |
| Pose panels | 1280x720, 24 spp + OIDN | 12.7-18.0 s each (placeholder rooms included) |
| Lineup (nine characters) | 1920x760, 24 spp + OIDN | 38.9 s |
| Build all nine .blend files | | about 30 s |

Decision: **Cycles, 32 spp adaptive + OIDN on the characters' layer**, 9.1 s at 1080p: inside the 10 s share. Character geometry is 29-36k quads per character before subdivision.

## Self-check against the paintings (full size and 25 %)

Fixed first, as asked: mannequin read (five builds plus a child, garment silhouettes, idle stance by the rig), dead eyes (big irises, catchlights, arched lids, lash band), mitten hands (five jointed fingers, grips). Seen at 25 % the faces, the hands on the keys and the garments still read; the size test reads as a girl typing at a lit window.

Honest remaining faults, worst first:
1. **The look is clean CG, not yet the paintings' brushwork.** The stroke dabs in the fabric and skin are present at 1:1 but nearly vanish at film distance; nothing here applies the environment team's painted finish. Next: feed the brush scale per shot distance and run the characters' layer through the shared finish.
2. **Size test scale**: at the brief's 35 mm from 4.5 m her head is about 130 px crown to chin (head-top-to-sill 36 %); KF01's head is about 170 px, which needs about 46 mm at 4.5 m (or 3.5 m at 35 mm).
3. **Hair from behind**: the grandfather's horseshoe reads as stacked rolls, the short cuts as scales, the mother's ponytail is thin; the bob, buns and curls hold up.
4. **Lower bodies** are plain tapered trousers for seven of nine; stretched arm poses (mother passing the dish) show long thin forearms; the adult men's faces read young.
5. Weights are per-part distance weights (not heat weighting); they deform cleanly in the moving test and the five poses, but arms raised over the head, deep squats and a seated skirt are untested.

## Notes for the coordinator
- `bake/` and `frames/` are intermediates (rebuilt by script): add them to .gitignore. The repo's global `renders/` rule also ignores `renders/moving_test.mp4` (100 KB); it needs a negation line or `git add -f` if it should be committed.
- Shots reuse a character by appending or linking collection `CH_<name>` from `blend/<name>.blend`; pose with `scripts/cposes.py` helpers or directly on `<name>_rig` (bone names in designs.md).
