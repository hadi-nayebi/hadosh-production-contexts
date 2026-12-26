# C2 — Readout third slot + digits 3/4 (U4-05, U4-14, U4-18)

## What was actually on screen (measured, not assumed)
The F8–9 swap is B035 `[6,2]` → B036, and B036 at F9 is identical geometry
(`]` at x=0.20, narrow ink, comma/"0" hidden), so the swap itself is invisible.
The visible fault was timing: bracket widen F17–37, comma F27–36, "0" F31–40 —
all landing *after* "number," (F29). Digits "3"/"4" popped in 1f then swelled
to 115%/117%.

## Changes (apply.py, original Unit 4 frames, kit motion.grow_profile)
- **Bracket/third slot widen**: `Coordinates | ink.001` (scale+location) and
  `Ink | ]` (location) keys shifted −8f, handles/shape preserved: widen
  F9–29, finishing exactly on "number," F29 (`]` x 0.20→0.43, ink scaleX
  1.0→1.414, ink locX 0→0.115). Swap at F9 kept (invisible handoff).
- **Comma + "0"**: hidden 1e-5 F19 → 3% dot F20 → quadratic grow in place →
  exactly 100% F29. Hold anchor F36 (comma) / F40 ("0") = 1.0 retained.
  "0"'s later F71–92 pulse to 1.25 untouched; exit F234–235 kept.
- **"3"**: hidden F233 → dot F234 → 100% on "above" F239. 115% swell removed
  (old F241=1.15 deleted; F247=1.0 kept as hold). Exit F361–362 kept.
- **"4"**: hidden F360 → dot F361 → 100% at top of rise F368. 117% swell
  removed (old F368=1.17 replaced by landing 1.0; F375=1.0 hold).
  Emphasis pulse F435–456 (1.25 at F445) untouched.
- Outgoing digit exits in 1f while incoming is still a dot/small
  (F234: "0" full + "3" 3% dot inside it; F235: "0" gone, "3" 38%; same
  pattern F361–362) — no two full glyphs overlap.

## Verify (code only, no render; blender -t 1)
- Before/after F-curve diff over all 1655 object+material channels:
  exactly 21 channels changed, all listed in touches.json. Nothing else.
- Evaluated-curve scans 19/19 PASS: landings exactly 1.0 at F29/F239/F368;
  dots exactly 0.03 at F20/F234/F361; no overshoot (max 1.00000) across
  F19–71 ("0"), F19–60 (comma), F233–361 ("3"), F360–435 ("4") — i.e. past
  each new end to the next intended pulse; no pop (max 1f rise 0.20/0.35/0.26);
  widen endpoints + hold past F29; pulses/exits intact.
- Stale-key audit: every replaced channel's full key list dumped (see
  apply.py output); no leftover swell/pop keys; hold anchors prevent drift.
- Idempotent: apply.py run twice on the C2 copy, second run clean.
  Tested on fresh copy `work/project/opening/Picture-04-C2.blend`;
  source Picture-04.blend never saved over.

## Render ranges for coordinator
F5–35, F230–250, F358–378.

## Notes / flags
- Parent B036 whole-readout scale drifts 1.0 (F20) → 1.1 (F58) pre-existing;
  "0" lands at 100% relative scale on F29 (parent ≈1.01 then). Untouched —
  outside C2 rows.
- Grow keys are per-frame LINEAR samples of kit grow_profile (exact at
  frames, guarantees no bezier overshoot between keys).
