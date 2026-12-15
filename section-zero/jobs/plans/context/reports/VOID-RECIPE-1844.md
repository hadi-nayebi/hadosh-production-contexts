# VOID RECIPE — computer void is a JSON decision, not an image asset (Ravi ruling 2026-12-14 18:44 EST)

Unblocks row 20595 LAYER-BG-U05 (blocked: stale cue recipe; `assets/computer/void.png` absent from live).
Ruling: the void is NOT an image asset. Assets are footage/objects; a background look is a
DECISION, and decisions live in the JSON (Hadi: "If it is not in the JSON, it doesn't exist").
No `void.png` is created, fetched, or waited on. This recipe supersedes the image-node recipe in
20595 and the `computer-void` asset row in `plans/context/LAYER1_BACKGROUND.md` for Unit 5;
other units adopt it when their LAYER-BG rows run.

## Where it sits
- Unit compartment level (COMPARTMENT_HIERARCHY: background = unit, beat overrides only on change):
  `system/scenes/section-zero/unit-05.json`, `unit.visual.background` (staging `sz-next` first,
  via stage_writer.py; never edit live directly).
- One background fact for the whole unit (B049–B056), not repeated per beat (checker C17 refuses repeats).
- Span: anchored to the unit compartment (unit open → unit close), resolved by the compiler from
  audio-derived timing. No stored seconds, no `unit-NN.start/.end` cues (audio_layout.py no longer
  writes cues — that is what made the old recipe stale). Fade in over the first 1.0 s of the unit
  (placeholder for the B048→B049 camera step-inside element job), fade out over the last 1.0 s.

## Parameters (all in JSON, tune there only)
```json
"background": {
  "kind": "void",
  "base": "#05070d",
  "gradient": { "top": "#0a0f1c", "bottom": "#030408", "angle_deg": 90 },
  "vignette": { "strength": 0.55, "radius": 0.85, "softness": 0.6 },
  "glow": { "colour": "#1b2a4a", "strength": 0.18, "centre": [0.5, 0.78], "radius": 0.55 },
  "fade_in_s": 1.0,
  "fade_out_s": 1.0,
  "src": "plans/context/reports/VOID-RECIPE-1844.md"
}
```
Look target: near-black navy field, faint floor glow (the approved Unit 5 PDF / ARC-5 "inside
computer"); low saturation so saturated concept arrows read over it (VISUAL_GRAMMAR_STANDARD).

## How the compiler renders it (generic)
- The HTML compiler gains/uses ONE video-agnostic background renderer: given `kind: "void"` +
  the parameters above, it paints a full-frame vertical gradient, a radial vignette, and an
  optional soft radial glow, behind every element layer, for the unit's resolved span, with the
  JSON fade values. No Section Zero names, colours, or timings in the compiler — every value
  comes from the JSON. If a generic gradient/vignette renderer already exists, reuse it; if not,
  adding it is part of the implementing row (generic code, reusable next episode).
- No image node, no asset file, no per-beat copies. Changing the look = editing these parameters.

## Done-check (implementing row)
1. B049 (and one mid-unit beat, e.g. B052) plays over the void on staging: one warm PNG frame
   each via `tools/render_slot.sh` (one at a time, no review clip/MP4), void visible, no
   workshop/tray bleed-through.
2. Validator clean: compartments validator 0 errors (same warnings as before) and
   `check_all.py` findings 0 for unit-05; background declared once at unit level (C17 pass).
3. No `assets/computer/void.png` added; diff touches only unit-05 JSON (+ generic compiler
   renderer if it had to be added) and is enqueued via stage_writer.py with spool ≠ base.
4. Evidence (frame paths + validator output) written into the implementing row; parent 20595
   closes only after a different-worker review flip.

## ADDENDUM 2026-12-14 18:58 EST — Hadi refinement (supersedes "void = one fixed gradient")
Hadi 18:56: "the most basic thing is you can have a background and it can have a visible and invisible state. So that acts as a void… the halo that you are creating, that is an image asset called void."
- Unit compartment holds ONE background slot: `background: {asset: <id or null>, state: visible|invisible, fade_in/fade_out anchors}`. A background is a full-screen image/clip ASSET (e.g. the workshop).
- VOID = the background slot invisible (or asset null). It's a decision, so no file.
- The halo/glow is a separate image ASSET (`assets/computer/void_halo.*`), placed as a normal layer whose timing is in JSON. It is optional, and other void looks are other assets.
- Entering the computer = background state visible→invisible (workshop fades out), optional halo layer fades in. All anchors resolve inside the unit.
- Row 58017: implement THIS shape (slot + state + optional halo layer). Drop the parametric gradient renderer unless it is needed as the generic fallback for "no asset".
