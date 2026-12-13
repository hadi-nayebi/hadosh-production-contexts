# Unit 7 — image prompts v1 (Ravi subagent, 2026-12-13 ~01:20 EST, row 8554 UPDF-MATCH-U07)

Recipe = Unit 6 v1 recipe (../unit-06/PROMPTS.md ← Unit 5 ← … ← Unit 1 approved). Each prompt is written here BEFORE its call.
Film panels: the frame from OUR staging player (placeholder caption nodes removed, /tmp/u07/nocap scratch) is the only image input.
NEW VISUAL panels (Hadi 2026-12-13 00:23, UNIT.md § 80% GATE): the base is composed BY CODE (newvis_u07.py) from our own staging
frames, our film's assets (computer void, ceramic props, '?' chip, Unit 6 B064 frame) and the geometry of ChatGPT's intake
home_space.py / purpose_return.py; every word is placed by code and restored pixel-exact after grading (restore boxes), so the
generator never letters anything.

## A0 — prop: stone cottage ceramic (new asset proposal; the film only has timber-cabin + stone-manor ceramics)
Inputs: assets/computer/b066/stone-manor.png (style reference), assets/computer/b066/timber-cabin.png (style reference).
> "Make a small one-storey stone cottage as a glossy ceramic figurine in exactly the same style, glaze, lighting and colours as these two ceramic houses (pale cream stone blocks, dark teal glazed roof tiles and door, small square teal windows): same size as the timber cabin, a low cottage with one chimney, front door in the middle, one window each side. Single object, plain white background, three-quarter front view like the cabin, no text."

## TEMPLATE (T) for the comic restyle (same as Unit 6, verbatim)
"Restyle this exact video frame as a comic-book panel (modern graphic-novel look: clean ink outlines, flat cel shading with two or three tone steps). Keep EVERYTHING in the same place, same camera angle, same composition: {PROPS}. Do not add, remove or move any object. Do not add any new text, letters, numbers, captions, speech balloons or sound effects; any word label already in the frame stays exactly where it is, same size. Not newspaper style, no halftone dots, no stippled vignette, no hatching, no stars, no sparkles, no extra glow. Same 16:9 framing. Keep the frame's own dark lighting and colours exactly: the background stays a near-black deep-navy empty void with only the frame's own faint haze (flat dark tones, no added texture, bands or objects), every arrow keeps its own colour and thin width, arrowheads stay small, and the soft glow stays as small and dim as in the frame. Size lock: every arrow, label and boat keeps exactly the frame's size and position (do not zoom in, crop or enlarge; the empty dark margins stay as wide as in the frame)."

Per-panel PROPS strings are appended below before each call.
