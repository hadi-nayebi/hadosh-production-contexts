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
