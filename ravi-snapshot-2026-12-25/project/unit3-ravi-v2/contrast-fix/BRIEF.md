# Unit 3 · Ravi v2 — contrast fix for three accents (Dec 23 2026, ~06:10 EST). One worker per accent, timed.

Why: the independent review (`unit3-ravi-v2/review/INDEPENDENT-REVIEW.md`, data `review/pic3.json`, method `review/pic3.py`) found the three approved accents LIGHTEN their object toward the cream table (cream ≈ sRGB 246,228,193, luminance 0.789), so at their peak the object nearly disappears:
- C1 galleon-arrow glow on "direction.": dark-brown arrow 70,50,28 (9.7:1) → 248,196,111 = 1.28:1.
- C2 canoe + hovercraft arrowheads honey on "both": teal 1,97,77 (5.9:1) → 209,150,57 = 2.0:1.
- C3 speedboat-arrow shimmer on "perpendicular": orange 190,74,35 (3.9:1) → cream band 252,229,167 = 0.99:1 (reads as a gap).

Principle (Hadi's standard: common-sense, objectively correct; not a blanket rule): keep the SAME mechanism, envelope and timing each accent already has (Units 1–2 precedent), change only the colour/strength so the object stands OUT on its real background: at the peak frame the accent pixels must be ≥ 3:1 against the cream (aim ~3.3–3.6 for margin; WCAG relative luminance, sRGB→linear), and the accent must still be clearly visible as a change. Hadi still confirms C2's colour.

## Frame numbering (reconciled)
Scenes use ORIGINAL Unit 3 frames (Cut 13 numbering). Delivered video = original with v1 pause map applied (PAUSES in `scripts/assemble_u3v2.py`). Output frame = original + offset: around C1 offset −10 (1518 → 1508), C2 −20 (2913 → 2893), C3 −44 (3976 → 3932). The review quotes output frames; the build log quotes scene frames. Always edit and render in scene frames.

## Files
- Project tree: `~/workspace/projects/section-zero-blender/unit3-ravi-v2/work/project/` (relative links resolve here).
- Current v2 scene: `work/project/opening/Picture-03-Ravi-v2.blend` — NEVER save over it. Copy it to `work/project/opening/Picture-03-<Cn>.blend` and edit only that copy.
- v1 reference video (output numbering): `~/workspace/projects/section-zero-blender/unit3-ravi-v1/deliver/Unit-03-Ravi-v1.mp4`; current v2: `unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4`.
- Renderer: Unit 3 renders through `opening/fast`, which reads per material ONLY the flat Body colour, Bounce colour and Bounce strength (emission = strength × Bounce colour, diffuse from Body). Extra nodes are invisible. Empirically, emission adds ~1:1 in linear light to the pixel (C1: +amber×1.0 strength took the pixel from lin (0.061,0.032,0.011) to (0.939,0.552,0.159), i.e. ≈ 0.95/1.0/1.18 × the added linear amber).
- Blender: `~/workspace/tools/blender-4.3.2/blender -b <blend> -P script.py` (headless).
- ONE-FRAME proof render (only the peak frame), from `work/project/`, with ONE thread because Unit 4's render is running:
  `PATH=~/workspace/tools/blender-4.3.2:$PATH ../../scripts/render_lock.sh <Cn> python3 render_t1.py 3 ../../contrast-fix/<Cn>/peak-try<k>.mp4 --start <F> --end <F> --scene $PWD/opening/Picture-03-<Cn>.blend`
  (output path must not exist; prints QUEUE_WAIT_S / RENDER_S; ~20–40 s). Wrap in `timeout 300`. Never write a wait loop.
- Measure: decode the frame (`ffmpeg -i peak.mp4 -frames:v 1 -f rawvideo -pix_fmt rgb24 -`), compare with the v1 video frame at output frame = scene frame + offset (1-based, `-ss (n-1)/30+0.001`). Use the review's pic3.py approach: accent mask, median accent colour, median cream ring around it, WCAG ratio. Report rest ratio, old v2 ratio, new ratio.

## Your deliverable (in `unit3-ravi-v2/contrast-fix/<Cn>/`)
- `apply.py`: re-runnable script that, run on a copy of Picture-03-Ravi-v2.blend, retunes ONLY your accent's materials/keys (list them in `touches.json`) and saves in place. It must leave every other F-curve and material identical (prove it: dump/compare before/after outside your keys) and keep your envelope keys' frames unchanged.
- `peak.png` (your proven peak frame) + `contrast.json` (rest / old v2 / new ratios, colours).
- `times.json`: start, edit_s, verify_s (code checks), render_s + queue_wait_s for each one-frame try, total_s. Hadi's speed target: edit + verify under 5 min each, render reported separately.
- `report.md`: what you changed, why that colour/strength, the numbers. 3–8 lines.
- Max two one-frame tries. Estimate 10 min; 2× rule (20 min): if past, stop and report what's done and what blocks.
- Never publish, upload, edit Docs, touch Picture-03-Ravi-v2.blend, other workers' files, or anything outside unit3-ravi-v2/.
