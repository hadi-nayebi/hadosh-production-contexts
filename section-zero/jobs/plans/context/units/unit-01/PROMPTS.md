# Unit 1 — comic panel prompts / recipe (recorded 2026-12-12 ~19:15 EST, row UPDF-U02-V1)

Purpose: the exact image-edit recipe that made the APPROVED Unit 1 v9 panels (plans/context/units/unit-01/unit-01-APPROVED-v9.pdf, sha256 3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98), so every later unit reuses it.

## Honest gap
The per-panel prompt strings sent to the image tool were NOT saved to disk at the time. The `media-generation-*.json` records in `comic_test/`, `comic_test/v4h/`, `comic_test/v6/`, `comic_test/v9/` hold only the result (status, snapshot id, output handle), not the prompt. The tool-call log in the runtime DB has no media_generate_image rows either. What IS recorded verbatim is the template and the clauses in `comic_test/RETENTION.md`, quoted below. From Unit 2 on, every prompt is written to `PROMPTS.md` before the call (see unit-02/PROMPTS.md).

## Rules (RETENTION.md, unchanged)
- Tool: Muse image edit (`media_generate_image`). The frame from OUR player (`groundtruth/v1/pNN.jpg`) is the ONLY image input. Comic-on-comic input was rejected (v4, moved to `v4/comic_on_comic_rejected/`).
- List every prop and quote every on-screen text exactly; that kept spelling at 100%.
- The model never draws balloons or text; balloons are placed by code (`lettering.py`, LETTERING_STANDARD.md).
- After generation: colour-match to the frame (`grade_v7.py`), then fresh-worker check CONFIRMED/OFF/MISSING.

## Base template (verbatim, RETENTION.md "Recipe that kept most")
> Restyle this exact video frame as a comic-book panel (modern graphic-novel look: clean black ink outlines, flat cel shading with two or three tone steps, warm palette kept). Keep EVERYTHING in the same place, same camera angle, same composition: <list every prop with exact on-screen text in quotes>. Do not add, remove or move any object. Do not add any text, labels, captions, speech balloons or sound effects. Not newspaper style, no halftone dots. Same 16:9 framing.

## Universal light/asset clause (v4h, verbatim, appended to every panel from v4h on)
> Keep the frame's own warm, dim amber lighting and its dark brown wood tones exactly: same brightness, same shadows, walls stay as dark and warm as in the frame. The computer's shell is brown on top and back with a cream bezel; the framed sailboat drawings on the right wall remain sailboat drawings; the left wall is plaster, not stone.

## Effect clauses (verbatim where RETENTION.md quotes them)
- Screen flash (P5): "keep the screen flash as a soft glow on the screen only"
- Lamp (P10/P11, v3): "kept small with only a soft glow (not a cartoon light bulb, no rays)". v4 replaced this with a description of the frame's own bulb: small bare clear-glass Edison bulb on a brass screw base with a pale green ceramic foot, filament visible, soft glow inside the glass, no rays, no halo, no shade (P11: nearly unlit).

## Per-panel lines (as recorded in RETENTION.md; wording paraphrased there, not verbatim)
| Panel | Line added |
|---|---|
| P05 | LLM light-on-green with glare streak; v4i: a smooth diagonal glare band, not a crack |
| P06 | v4i: ivory numerals, no window rays |
| P07 | smooth graphite stroke |
| P08 | v4i: mixed jar colours, and the cream bezel, base and keyboard |
| P09 | ivory numerals with reflection |
| P10 | small clear bulb, soft glow; v4i golden tree view; v9: restyled whole from its own frame in the P9/P11 ink style, left pillar smooth shaded plaster (no board strokes) |
| P11 | dim bulb, tree view in windows |
| P12 | red book with two gold title lines (v4h refused by the image tool twice; v6a accepted first wording) |
| P13 | v4i: warm grey-cream tray interior, not mint |
| P14 | tray tone and crop fixed, title line |

## Layout sketch recipe (no frame available; Test C, 70%)
Sketch from the scene JSON evaluated at that time (flat silhouettes from each asset's alpha at its absolute box) as image 1 + two styled panels as style refs: "draw image 1's layout as a finished panel in the style and world of images 2–3, every object at exactly the sketch's position and size, listed with exact words." Use only where no player frame exists.
