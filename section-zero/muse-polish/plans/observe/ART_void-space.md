# ART_void-space — art direction for the void (sphere → token-space tree of origins)

- job: P022 (RES→OBSERVE, art) · agent ec44cec9 · 2026-12-10 23:58 – 2026-12-11 EST
- upstream: Hadi 23:57 (infographic ≠ poster; research a style, pick a specific colour theme; sphere explodes into token space) + Hadi 00:03 refinement (not a lattice: a **3D tree of decentralized origins**, dimensions inside dimensions, boatness borrows from many parents, directions multiply with depth, a camera travels through it, local spaces of what we talk about light up, not too busy). Story: OBS_story-arc-after-concepts.md (P016/P023) §5/§5b; language step: OBS_language-transition.md.
- **Everything here is a concept reference, not an asset.** Frames were painted by the image model (Muse Image), then ≤3 words were placed in the picture by `art/compose_frames*.py`. No measured positions.

## What was wrong before
`concept_ladder.png`, `story_arc.png`, `lattice_glimpse.png` = stacked text boxes with coloured borders and a wire globe: posters. The rule now (AGENTS.md): the picture carries the idea; words few and placed inside the image; one named style; one palette.

## The frames (each style = a pair: the burst, then inside the tree)
Frame 1 "burst" = the sphere breaking open into branches (establishing shot, 23:57 brief). Frame 2 "inside" = the camera already travelling inside the tree of origins (00:03 brief): depth of field, near origins big and soft, far ones small and sharp; two lit parents (**boat** amber, **-ness** violet) from different origins feed one node, **boatness**, whose local space glows; the rest is faint. A single frame trying to show both the whole burst and the inside read worse (the burst becomes a tiny speck), so the pair is the honest storyboard: burst → push in.

| Style | burst | inside |
|---|---|---|
| A cosmic web | `your_files/section-zero/art/frame_A_cosmic-web_burst_1080x1920.png` | `…/frame_A_cosmic-web_inside_1080x1920.png` |
| B fluorescent neurons | `…/frame_B_brainbow_burst_1080x1920.png` | `…/frame_B_brainbow_inside_1080x1920.png` |
| C datamatics hairline | `…/frame_C_datamatics_burst_1080x1920.png` | `…/frame_C_datamatics_inside_1080x1920.png` |
| D bioluminescent glass | `…/frame_D_bioluminescent-glass_burst_1080x1920.png` | `…/frame_D_bioluminescent-glass_inside_1080x1920.png` |
16:9 crops sit beside each (`*_16x9.jpg`). Palette strip: `…/palettes_swatch_strip.png`.

Checked by eye at phone size (540×960 contact sheets): all eight are pictures, not diagrams; no boxes, panels or titles; labels legible (54–58 px on 1080 wide). Weak spots: B-inside's boatness node is fed mostly by amber (violet parent link is faint); A-inside and D-inside don't show the sphere (that's the burst frame's job); D-inside "boat"/"-ness" labels sit on the glass and would need a plaque shadow in the real build.

## The four styles, sources, palettes
**A — Cosmic web (Millennium Simulation, Springel et al., Nature 2005, Max Planck Institute for Astrophysics / Virgo Consortium).** Dark-matter filaments meeting at bright halo nodes across empty voids; density shown as colour, typically violet→gold. Sources: MPA press release (https://phys.org/news/2005-06-world-largest-supercomputer-simulation-growth.amp), MPA Millennium page (https://wwwmpa.mpa-garching.mpg.de/galform/virgo/millennium/), data-vis page (https://wwwmpa.mpa-garching.mpg.de/galform/data_vis/).
Palette: void `#0B0718`, haze `#1E1440`, dim filament `#6B4FB3`, lit gold `#FFC46B`, node core `#FFF1D0`, ness violet `#B79CFF`. Rules: everything unlit stays ≤ `#6B4FB3`; lit = gold with additive glow; nodes = small white-hot cores.
Fit: strongest "universe of meaning" feeling and matches "satellite/sphere" language; risk: reads as astronomy, not language.

**B — Fluorescent neurons (Brainbow, Livet, Weissman, Sanes, Lichtman, Nature 2007).** Neurons tagged with ~90 hues from combined fluorescent proteins, confocal images on black. Sources: Harvard Gazette (https://news.harvard.edu/gazette/story/2007/10/researchers-create-colorful-brainbow-images-of-the-nervous-system/), American Scientist "Sightings" with Lichtman/Livet (https://www.americanscientist.org/sites/americanscientist.org/files/2008429106496454-2008-01Frankel.pdf).
Palette: void `#000000`, cyan `#3FE0D0`, magenta `#E040A0`, yellow `#FFE45C`, amber lit `#FFB347`, ness violet `#C77DFF`. Rules: each island a fluorescent hue; dim = 25 % saturation; lit = full hue + bloom.
Fit: tree/tube/dendrite form is exactly Hadi's "tubes that get smaller"; risk: "brain" metaphor implies the model is a brain (not our claim), many hues get busy.

**C — Datamatics hairline (Ryoji Ikeda, datamatics 2006–, data.tron 2007, test pattern 2008).** Absolute black, white hairlines, point clouds and rotating wireframe projections, one striking colour accent. Sources: ryojiikeda.com concerts archive (https://www.ryojiikeda.com/archive/concerts/), ISEA 2006 artist statement (https://www.isea-archives.org/symposia/isea2006/isea2006-artist_statement_ikeda/).
Palette: void `#000000`, hairline `#8A8A8A`, mark `#E8E8E8`, white `#FFFFFF`, single accent amber `#FFB000`, second accent ness violet `#A98BFF`. Rules: no gradients; 1–1.5 px lines; colour only on the lit lineage; origins drawn as three tiny perpendicular axis ticks (literally "local spaces").
Fit: matches material progression's "lines / wireframe inside the computer" and is the most structurally honest (each origin visibly a frame); risk: austere, less "artistic" warmth.

**D — Bioluminescent glass (deep-sea siphonophores filmed by MBARI ROVs; Haddock lab).** Colonial animals made of specialised glassy units in chains, glowing in the black midwater with marine-snow specks. Sources: MBARI, Haddock 2005 Science (https://www.mbari.org/news/deep-sea-jelly-uses-glowing-red-lures-to-catch-fish/), Martini & Haddock 2017 Sci. Rep. (https://www.mbari.org/news/new-study-shows-that-three-quarters-of-deep-sea-animals-make-their-own-light/).
Palette: abyss `#02101A`, midwater `#0A2A3D`, glass `#7FD6E8`, glow cyan `#2EE6FF`, amber lit `#FFB86B`, ness violet `#B48CFF`. Rules: unlit = translucent cyan glass with rim light; lit lineage = warm glow inside the glass; dust specks for depth/parallax.
Fit: a siphonophore is literally one organism made of many specialised units (a tree of origins); glass = the material step after the 3D objects; depth of field reads as "a camera travels through"; warm-in-cool makes the lit lineage pop with almost no text.

## Keep our island colours?
Yes for meaning, mapped onto the chosen base. In D: things people make amber `#FFB86B`, qualities violet `#B48CFF`, nature green `#7CF5A0`, things people do coral `#FF7F6B`, time & places sand `#E8D3A0`; **people** sky blue collides with D's cyan glass → move to ice-white `#EAF6FF`. (In C every island colour works as an accent on black/grey.)

## Build cost in our system (JSON-driven generic layers; TOOL-3DLINE is Canvas2D, CPU, no WebGL)
Note: OBS_story-arc's R24–R27 (nested frames, zoomInto, instanced lattice, highlight+expand) **collide with TOOL-3DLINE's own R24–R30** (q-drive, sequence mask, stagger, leaders…; the plans already go to R42). Renumber them when they're folded in (suggest R43 nested frames, R44 zoomInto, R45 instanced tree, R46 lineage highlight).
- **C** — cheapest and fully JSON: an instanced tree spec (seeded branching, per-depth width/opacity, origins as axis ticks) expands into ≤ ~3k segments; perspective via the existing projection; lit lineage = colour track (R21) + stagger (R26) + leaders (R27); labels stay IMG-T plaques. No new rendering technique. Estimate: tree-instancing + highlight ≈ the size of one TOOL-3DLINE row (T-row) plus verification.
- **A / B / D** — the look needs bloom and depth of field. Two honest routes: (1) generic canvas: draw the tree into 3–4 depth bins and blur each bin once (`ctx.filter = blur()`, already used for R22 glow, deterministic on CPU) + additive glow pass on the lit path — cost ≈ C plus a depth-bin/bloom feature, render time ~3–4× C per frame on 1.5 CPU; (2) the glass/tube body as a Blender-rendered image sequence (BL-SEQ asset, scripts off, our own script) whose frame index is driven by q (R24), with the lit lineage, local-space axes, labels and leaders as JSON canvas overlays locked to the same camera — best look, but the camera path is then baked into the asset (a path change = re-render, ~minutes per second of footage on this VM).
- Material progression: D or C keep the rule (stickers → 3D → refined/glass → lines/wireframe inside the computer); A and B introduce a new material family.

## Recommendation
**D, bioluminescent glass**, as the token-space look: it reads as one living structure of many origins, gives the lit lineage maximum contrast with ≤3 words, sells the camera travelling through, and is the glass step of our material progression. Deeper zoom levels (the ness dive, §5) can thin out into **C's hairline axes**, which is where the "lines/wireframe inside the computer" stage lives anyway — so D and C are one family, not two. Build route: generic canvas with depth bins + bloom first (keeps every decision in JSON); fall back to the Blender sequence only for the hero push-in if the canvas glass looks cheap at phone size. Hadi picks the look; nothing gets built until he does.
