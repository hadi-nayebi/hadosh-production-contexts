producer: dispatcher-worker-58906
reviewer: reviewer-axis-labels-9a9b96b8
score: 7/10

# Axis labels only — row 58906 SLOT-AXIS-LABELS-U06

Scope: the three axis labels, their colours, leaders and placement in the
pull-3 accumulated frame. Cabinet/chrome/glass not scored (row 60324).

## Full size (1920x1080 + crop_axes.png)

- `price` (red) sits immediately beyond the tip of the long horizontal red
  X axis. Association is unambiguous, colour matches the axis and the reel
  word, nothing occludes or clips it. This one is done.
- `time aboard` (blue) sits centred directly above the tip of the thin
  vertical blue Z axis. Association is unambiguous despite a thick blue
  concept arrow standing just to its left, because the axis tip points
  straight at the label. Colour matches axis and reel word.
- `carrying` (green) is the weak one. The label floats in the void at
  upper-left, but the thin green leader stops well short of it — there is a
  clear gap, and extending the leader's line up-left passes above the
  label's right end rather than into it. The leader's lower end is a small
  dot buried inside the arrow fan with no arrowhead, so at a glance the
  label reads as unattached, and the eye is pulled instead to the bright
  green and lime concept arrows in the fan, which are far more salient than
  the hairline leader. Colour itself matches the Y axis and reel word.
- Typography: all three labels have a mottled, embossed/extruded texture
  with a dark offset shadow. It reads slightly cheap (WordArt-like) against
  the clean void, and it costs contrast: the blue `time aboard` is notably
  darker and less crisp than the red and green, its letterforms speckled
  where the extrusion catches no light.
- Nothing is clipped by the frame edge and no label is occluded by the fan
  or the machine; placement of `price` and `time aboard` in open void is
  sensible.

## Phone width (390px)

- All three labels are still legible at 390px: `carrying`, `time aboard`
  and `price` can each be read without zooming, helped by the saturated
  colours on near-black.
- `time aboard` is the dimmest and smallest-feeling of the three; it
  survives, but with the least margin.
- The green leader is effectively invisible at 390px (sub-pixel hairline),
  so `carrying` looks completely disconnected from any axis at phone size,
  and the green concept arrows dominate the fan. The other two labels keep
  their association because their axis tips touch/point at them.

## Faults

1. `carrying` leader does not reach its label and vanishes at 390px;
   association with the Y/depth axis is confusable with the green/lime
   concept arrows.
2. Mottled embossed label material looks cheap and lowers contrast,
   worst on the blue `time aboard`.

## Named fix (score < 8)

Extend and thicken the green leader so it terminates at the `carrying`
label (right edge/baseline) with a visible arrowhead or ring at the Y tip
inside the fan, sized to survive 390px; flatten the label material (drop
the mottled extrusion/dark shadow) and raise the blue label's luminance so
all three read with equal weight. Re-render frame_3 + 390px and re-review.

## Independent review — 2026-12-14 ~22:56 EST — reviewer independent-reviewer-58906b

Scope: ONLY the three axis labels (price red / carrying green / time aboard blue), colour match to their X/Y/Z axes, placement/association, and legibility at phone width. Cabinet/chrome/glass/reel words not scored.
Images opened: `frame_3_landed.png` (960x540), `frame_3_landed_390.png` (390x219), `crop_axes.png`.

**Score: 8.5/10 — PASS (>=8)**

What I see in the pixels:
- **price (red):** Flat, uniform salmon-red label sitting immediately right of the horizontal red axis arrow tip, on the axis line's height. Colour clearly matches the red axis. Crisp and readable at 960 and still plainly readable at 390.
- **carrying (green):** Flat, uniform bright-green label at upper left. The claimed fix is real: a thick, bright-green diagonal leader runs continuously in front of the fan and its top end touches the lower right of the final "g" of "carrying" (clear in `crop_axes.png`). Crucially it no longer vanishes at 390 — the diagonal and the word both survive the downscale and the association reads instantly.
- **time aboard (blue):** Flat, uniform blue label centred above the vertical blue axis, arrow tip pointing up into the gap below the text. The blue is no longer dim — it holds against the near-black background at 960 and remains legible at 390, though it is still the lowest-contrast of the three.
- **Mottling/emboss:** Gone. All three labels read as flat emissive text with even fill in the crop; no speckled or embossed shading remains.
- **Phone width (390):** All three words are legible and each is unambiguously tied to its axis by colour plus line: red horizontal to "price", green diagonal to "carrying", blue vertical to "time aboard".

Remaining faults (minor, none blocking):
1. Line-weight inconsistency: the green carrying leader is noticeably thicker/heavier than the thin red and blue axes. It reads as a deliberate visibility fix and works, but the three axes do not quite look like one matched set.
2. "carrying" sits very close to the left frame edge (only a few px of margin at 390), so any future crop/safe-area shift risks clipping it first.
3. The lower third of the green leader and the lower blue axis are partly crossed/occluded by the fan arrows near the origin; association still reads from the clear upper segments, but the lines do not visually land cleanly on the origin dot the way the red axis does.
4. At 390 the labels are small (especially two-word "time aboard"); legible, but with no headroom if the frame is shown smaller than full phone width.

Verdict: prior 7/10 faults (carrying leader not reaching/vanishing at 390, mottled embossed labels, dim blue) are all verified fixed from the pixels. 8.5/10, PASS.
