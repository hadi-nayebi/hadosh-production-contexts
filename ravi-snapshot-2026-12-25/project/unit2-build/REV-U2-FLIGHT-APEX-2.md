# REV-U2-FLIGHT-APEX-2 — shortcut (narrow)

Review 06:31–06:38 EST, Dec 25, 2026. No Blender/full CI; probe under
flock cpu.lock nice 15, reads unflocked. Probe:
unit2-build/scratch/rev-u2-flight-apex-2/probe.py (own composition/projection
from live spec layout/anim; FIX1 keys dump for landing/bounce).

## What holds (independently recomputed)
- All 7 flights: rise 80.2–83.8 px, apex_i as recorded, element top
  (head_px × grow, depth-corrected from landing) min 8.1–12.2 px every
  flight frame, scale 0.03 at launch → 1.0 at apex.
- Landing + bounces: evaluated spec-vs-FIX1 max diff land..land+40 is
  4.5e-8..2.0e-6 across all movers incl. the plaque; landing spot/frame
  unchanged.
- Intended-differences entry equals flight_apex.FLIGHTS data; apply_anim
  idempotent on the live anim; extract_spec.py calls it.
- Known-bads in check I: old origin-only arc element top −0.9..−34.1 px
  (all < 6, asserted), dropped flight / perturbed g/head/origin-shift fail
  validate_spec (roundtrip proof PASS, 697 channels).

## The two flags, judged
- **Origins in front of the book: acceptable, Hadi judges in preview.**
  Tall galleons launch at px (85, 288) and (85, 298), world y −0.27/−0.31
  vs the dictionary front edge y≈0.04; the other five launch px y 219–240.
  In the f783 bench frame the dictionary is the sliver at x<90, y<~260
  (bookmark to ~275), so the tall dots appear just below the book's
  front-bottom corner, at the tray's top-left corner — adjacent to the
  book, in the same launch neighbourhood as the other cards, not from
  nowhere. The alternatives are worse: staying on the page block caps
  rise at ~14 px (element top) or clips the card; growing to full after
  the apex breaks the film's grow grammar for exactly the two biggest
  cards. Smallest dy per asset (0.005 u steps) is the objectively correct
  trade; whether it still reads as "out of the dictionary" is Hadi's call
  on the preview daily, as flagged.
- **U2-103 yacht overlap: acceptable overflight, not a collision.**
  Galleon origin inside the yacht proxy box (x 570–710, y 215–430) only
  f1571–1572, at z 0.265/0.246 vs yacht card z 0.084 — it passes ~0.17 u
  above the landed card, shadow showing the height. Clearing the box is
  proven impossible ballistically to the fixed landing (grid search best
  −13.6 px); a detour would break the arc grammar. Flag stands for the
  daily; no redo on this.

## Why shortcut — companion plaque is not rigid with its card
U2-12's plaque is a sibling object; v1 fly() moved the pair as ONE card:
plaque = centre + rest_offset × grow factor. U2-FLIGHT-APEX-2 instead
gives the plaque its own arc (same g/grow, own endpoints), so its offset
from the print lerps linearly in time while the grow reaches 1.0 at the
apex. Measured: rest offset y −0.181 u; at f115–117 (grow 0.92–1.0) the
offset is only −0.060..−0.082 u — the plaque sits **23–25 px** from its
rigid-card position, overlapping the galleon print at apex, then slides
out to place during descent f118–126. Check I measures neither companion
rigidity nor companion extent, so the proof passes a card whose label
plate visibly slides against its print.

## Right way (redo U2-FLIGHT-APEX-3)
Companion location = owner arc point + rest_offset × grow(t) on every
flight frame (the v1 fly() law), authored as sparse keys proven within
tolerance of that law (launch/apex/land keys minimum; add keys until max
error < 1 px), landing key and bounce keys byte-identical, scale
unchanged. Check I asserts companion rigidity (offset = rest × grow,
tol ~1 px) every flight frame; known-bad = the current independent-arc
spec (25 px error) must FAIL. Origins, gravity, grow, landing and the
other six flights unchanged.
