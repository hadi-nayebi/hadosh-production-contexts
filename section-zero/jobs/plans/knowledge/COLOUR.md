# COLOUR — palette size, accent use, highlight vs dim
Knowledge doc · OBS `plans/knowledge/obs/OBS_colour_2026-12-11.md` (topic 12, 2026-12-11). LEGIBILITY.md owns text contrast/size; CLUTTER.md owns element counts. This doc owns *how many colours mean something* and emphasis ratios.
## Rules (numbers first)
| # | Rule | Band |
|---|---|---|
| 1 | **Categorical colours per frame** (colours the viewer must tell apart / match to a label): target **≤6**, hard **≤8**; >8 = group, label directly, or sequence — never add hues | ≤6 / ≤8 |
| 2 | **Accent colours**: **1** accent hue per unit (the thing being taught); a 2nd only for a named contrast pair. Accent = most saturated/lightest element in frame | 1 (+1 pair) |
| 3 | **Colour never alone**: every colour-coded distinction also differs by label, shape, position or lightness **≥3:1** (WCAG 1.4.1); red-vs-green alone = BREACH (~8% of men CVD) | ≥3:1 or 2nd cue |
| 4 | **Meaningful graphics vs adjacent bg ≥3:1** (WCAG 1.4.11): arrows, leaders, highlighted tokens on their actual background | ≥3:1 |
| 5 | **Highlight vs dim**: highlighted at opacity 1.0, dimmed context **0.25–0.45** (ratio ≥2.2:1 in opacity); dimmed labels still ≥3:1 or removed; **1** highlighted group at a time (signaling) | 0.25–0.45 |
| 6 | **Palette in JSON**: categorical + accent + dim values are JSON decisions (hex/opacity), not player defaults; asset-baked colour exempt | 100% in JSON |
| 7 | **Consistency**: same concept = same hue film-wide (boatness family one hue); hue change = meaning change, named in narration | 0 silent changes |
## Film status (2026-12-11, colour_census.py b001–b040)
13 distinct hex in fragments, ≤6/fragment, ≤4 hue families — rule 1 OK where measurable. B036–040 teal #27535b CR 2.42 vs near-black = rule 4 BREACH if on dark bg (verify actual adjacency at PLAN); #2a6378 3.08 OK; cream 16.83 OK. Rules 5–6 UNMEASURED: most beats have 0 hex in JSON (colour in assets/defaults), dim opacities not yet censused per beat.
## How to measure
`python3 plans/knowledge/obs/colour_census.py` (distinct hex + hue families + CR per fragment); per beat count categorical hues in frame, accent count, dim opacity values in JSON. STD writes std.colour.* (categorical_count, accent_count, colour_alone, graphic_contrast, dim_opacity, palette_in_json).
## Sources
Healey/Ware via https://colorpick.app/blog/color-data-visualization-guide · https://hci.top/en/handbook/U4.01.1 · WCAG 1.4.1 https://w3c.github.io/wcag/understanding/use-of-color.html · WCAG 1.4.11 https://w3c.github.io/wcag21/understanding/21/non-text-contrast.html · Mayer signaling (ATTENTION.md)
## Loaded by
STANDARDS.md §14 · STD.md · CTX.md · WORKER_BRIEF.md · OBSERVE.md · REVIEW.md · PLAN.md
