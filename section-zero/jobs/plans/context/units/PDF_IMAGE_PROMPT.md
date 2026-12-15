# PDF_IMAGE_PROMPT.md — the one stable generated-image prompt for unit PDFs

Set by Hadi 2026-12-14 23:35: unit PDFs are made fast with generated
comic/collage images from **one stable prompt**; Blender/asset polish never
gates a PDF, and asset lines open only per approved PDF. This file is that
prompt. Every unit (U6–U14 first) uses it unchanged; only the bracketed
slots change, filled from the unit's `desc_v<N>.json` panel entry
(`moves`, `balloons`, `view`, `keepout`). If a panel needs wording outside
the slots, the spec is wrong — fix this file in its own row, do not fork
the prompt per panel.

Companion standards, not restated here: `LETTERING_STANDARD.md` (balloons),
`VISUAL_GRAMMAR_STANDARD.md` (grammar, per-view arrow rule, palette/grid),
`VISUAL_NARRATION_STANDARD.md` (written narration beside the panels).

## Inputs per panel (from desc_v<N>.json, nothing invented)

| Slot | Source |
|---|---|
| `{VIEW}` | panel `view` (`local` default, `global` only ARC-6) |
| `{SCENE}` | panel `moves`, rewritten as visible objects only (no camera verbs, no timings, no row ids) |
| `{LABELS}` | exact on-screen words named in `moves` (axis words, tags) — quoted verbatim |
| `{KEEP_CLEAR}` | empty area OUTSIDE the panel `keepout` boxes (props/labels balloons must never cover), in words ("top-left", …) |
| base image | the panel's own frame / code-composed NEW VISUAL base, when one exists; none for a from-text panel |

Balloon text (`balloons`) is **never** given to the generator. Balloons are
placed by code afterwards per `LETTERING_STANDARD.md` (max 2, ≤20 words,
≤20% of panel, never over a keep-out box, exact transcript words).

## THE STABLE PROMPT (verbatim; fill slots only)

> Comic-book panel for a science explainer, modern graphic-novel look:
> clean ink outlines, flat cel shading with two or three tone steps,
> collage clarity — every object readable at phone size. 16:9.
> Scene: {SCENE}.
> Setting: inside a computer — a near-black deep-navy empty void, flat
> dark tones, only a faint haze; no room, no horizon, no texture, no
> bands, no extra objects.
> Arrows: concept arrows are saturated colours, straight, each starting
> exactly at the shared origin point, small cone heads, thin shafts;
> {VIEW_RULE}. The three chosen-property axes are thin cool white-grey
> lines, clearly thinner and duller than the concept arrows; a faint
> neutral-grey ground grid centred on the origin fades out softly with
> distance, no sharp edge.
> Labels: only these words, spelled exactly, small and flat where they
> belong: {LABELS}. No other text, letters, numbers, captions, speech
> balloons or sound effects anywhere.
> Composition: {KEEP_CLEAR} stays empty dark void for caption balloons
> added later. Nothing cropped at the edges; wide dark margins.
> Not newspaper style: no halftone dots, no stippled vignette, no
> hatching, no stars, no sparkles, no extra glow, no lens flare.

`{VIEW_RULE}` is one of exactly two fixed strings:

- `view: local` → "every arrow is a straight line from the local origin,
  no bend, no offset start"
- `view: global` (ARC-6 fan + fourth dimension only) → "arrows may look
  gently bent as they continue together, with thin dashed lines joining
  origin to origin"

With a base image, prepend one fixed sentence and change nothing else:

> Restyle this exact frame as the panel below: keep everything in the
> same place, same camera angle, same composition and sizes; do not add,
> remove, move, zoom or crop any object.

## Hard rules around the prompt

1. **No AI lettering.** Any word the generator renders is suspect: after
   generation, label/tag boxes are restored pixel-exact from the panel's
   own frame when one exists (Unit 6 v1 recipe, `unit-06/PROMPTS.md`);
   for from-text panels, labels are placed by code and the generator is
   told `{LABELS}` = "none" if it cannot spell them. A misspelled or
   invented word = reject, never patch over.
2. **Continuity locks** (from VISUAL_GRAMMAR_STANDARD): 13 arrows in a
   local map unless `moves` says otherwise; same origin marker, average
   arrow and tags carried panel to panel with no fade-in reset; material
   progression stickers → 3D → glass → wireframe inside the computer;
   a device (slot machine) sits in space the camera opened, right third,
   never over the arrows, never a flat strip on top.
3. **One image, one use.** Each generated image appears once in the PDF;
   neighbouring panels that share a base are graded to their own frame so
   no two panel files are identical.
4. **Reject list** (regenerate or fall back, ≤2 tries then fallback):
   curved/offset arrows in a local view; arrow count ≠ `moves`; invented
   objects, text or glow; labels moved/misspelled; keep-clear zone
   filled; device covering arrows; halftone/hatching. Fallback = the
   deterministic soft cel pass of the panel's own frame (faithful by
   construction), labelled as such — never a Blender render to save a PDF.
5. **Speed**: one generation call per panel, prompt written into the
   unit's `PROMPTS.md` before the call; a segment's images are one atomic
   job (≤10 min own work, split if generation runs long). Score and
   critique belong to the RAISE10 review-edit job, not here.

## Worked example — Unit 6, Panel 8 (B059.1) from `unit-06/desc_v5.json`

Panel entry: `beat B059.1`, `view local`, balloon "So let's choose a
different three." (code-placed, not prompted), `moves`: camera shifts
slightly opening the right third; a classic grey reel slot machine facing
the camera sits there, never over the arrows, never a strip on top; lever
at its side; three reels spinning with blurred property words; the
13-arrow boat map (straight arrows, faded XY grid, palette_v5) holds left
of it. Slot filling: `{SCENE}` = that, minus camera verbs and row ids;
`{LABELS}` = axis words still showing `size`, `age`, `speed` plus the
cream `houseboat` and `cutter` tags; `keepout` [[0.69,0.12,0.99,0.76]]
is the slot machine itself, so `{KEEP_CLEAR}` = top-left (balloon).

Filled prompt, ready to send as-is:

> Comic-book panel for a science explainer, modern graphic-novel look:
> clean ink outlines, flat cel shading with two or three tone steps,
> collage clarity — every object readable at phone size. 16:9.
> Scene: on the left two-thirds, thirteen thin saturated-colour arrows
> radiate from one shared origin point over a faint fading grey ground
> grid, small cream name tags at two arrow tips, a warm-white average
> arrow among them; on the right third, a classic grey three-reel slot
> machine facing the camera, lever with a round knob at its side, its
> three reels spinning so the property words on them are motion-blurred
> and unreadable; the machine never overlaps the arrows.
> Setting: inside a computer — a near-black deep-navy empty void, flat
> dark tones, only a faint haze; no room, no horizon, no texture, no
> bands, no extra objects.
> Arrows: concept arrows are saturated colours, straight, each starting
> exactly at the shared origin point, small cone heads, thin shafts;
> every arrow is a straight line from the local origin, no bend, no
> offset start. The three chosen-property axes are thin cool white-grey
> lines, clearly thinner and duller than the concept arrows; a faint
> neutral-grey ground grid centred on the origin fades out softly with
> distance, no sharp edge.
> Labels: only these words, spelled exactly, small and flat where they
> belong: 'size', 'age', 'speed' at the three axes, 'houseboat' and
> 'cutter' on the two cream tags. No other text, letters, numbers,
> captions, speech balloons or sound effects anywhere.
> Composition: the top-left stays empty dark void for caption balloons
> added later. Nothing cropped at the edges; wide dark margins.
> Not newspaper style: no halftone dots, no stippled vignette, no
> hatching, no stars, no sparkles, no extra glow, no lens flare.

Check against desc_v5: 13 straight local arrows + faded grid + average
arrow carried (P1–P7 state), slot machine right third facing camera with
spinning blurred reels (never 'purpose', reels land only in P9), axis
words still size/age/speed, balloon text absent from the prompt. No
Blender, no asset polish: if the machine looks rough, that is an asset
row after PDF approval, not a reason to hold the PDF.
