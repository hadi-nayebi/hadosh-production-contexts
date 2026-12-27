# U4-TEXT-CARD-ORIENTATION-AUDIT — Unit 4 text cards vs camera (Dec 26, 2026)

Read-only prep the first Unit 4 build consumes. Rules: every object
at its real world location, only the camera moves; text cards may face
the camera by rotation only, never pinned in front of the lens or
camera-derived in position/size. Evidence: audit.py, cards.csv,
known-bad.log, run.log, rerun.log (re-run diff-empty, cards.csv
unchanged). Class from the font audit's anchored classify(), same
code path.

Method: facing angle is the angle between the text normal (world
matrix column for the FONT plane) and the direction to the camera;
square to camera is the low end, edge-on and back-of-card the high
end. Readability tiers judge settled frames only (drawn frames at
at least half the card's maximum x-basis norm; entrance and exit
shrink frames are reported as all-drawn extremes, never judged —
the window is disclosed in audit.py and probed by a plant that is
edge-on only while tiny). Frames behind the camera plane (the
camera-framing audit rule) are counted apart, never tiered. Card
classes (axis/boat/readout) tier PASS / SKEW-25 / SKEW-45 /
EDGE-ON-60 / BACK-VISIBLE-90 on visible settled frames; the PASS
bound sits above the locked Unit 3 GEN c01 card maximum measured
below. Fixed lettering (prop/terminal/title/sign) is physical
print: facing reported, not tiered; it must stay world-fixed and
never track. Every class is also judged PINNED (camera-space
offset constant while camera and card both move in the world),
SIZE-CAMERA-DERIVED (world scale proportional to depth over a
large depth range), SQUASH and SHEAR (cards only; fixed lettering
may carry a designed non-uniform scale), NONFINITE, DEGENERATE.

Known-bad first, PASS: planted pinned card PINNED, edge-on card
EDGE-ON-60, back-facing visible card BACK-VISIBLE-90, size-derived
card SIZE-CAMERA-DERIVED, squash SQUASH, shear SHEAR, NaN
NONFINITE, rotating prop FIXED-LETTERING-ROTATES; reference fixed
card, tracking card (rotation only), skewed fixed prop, extra axis
member PASS/FIXED-PASS; synonym label near-miss named; back-facing
behind the camera counted behind, not BACK-VISIBLE. Locked Unit 3
GEN c01 reference: drawn FONT 116, verdicts FIXED-PASS 82, PASS 26,
NEAR-MISS 8 (readout-shaped names the anchored patterns do not
classify, named); card facing maximum 21.6 over 26 cards, axis
19.4, boat 21.6, readout 19.6; prop 73.5 and terminal 60.9 are
physical print, reported not tiered.

Census: keys 1516 = judged drawn FONT 160 + named unjudged 1356
(non-FONT 1323 + never-drawn FONT 33: sign 2, title 20, boat 11);
texty non-FONT near-miss named 32. Classes: prop 76, terminal 4,
axis 16, boat 26, readout 38. Verdicts: FIXED-PASS 78, PASS 34,
SKEW-25 6, SKEW-45 14, EDGE-ON-60 26, NONFINITE 2. No PINNED, no
SIZE-CAMERA-DERIVED, no SQUASH, no SHEAR, no BACK-VISIBLE-90:
cards 80, basis ratio range 1.000-1.000, shear_max 0.0000,
roll_vis_max 35.4; camera-space offset variation minimum 0.0029
belongs to a card the camera barely moves past (pinning also
requires camera and card world motion); depth-and-scale-range
rows 28, scale_depth_cv minimum 0.0459, above the derived-size
bound. Position and size are world-derived in the source; GEN
keeps them so and proves it with these metrics.

Findings:
- End camera rush is the only visible edge-on episode. Every boat
  label (26) is EDGE-ON-60: visible skew over the SKEW-45 bound
  inside f1894-1919, facing maximum 76.2, then behind the camera
  43-48 frames with back-of-card 40 frames. Axis SIZE.001 /
  HISTORY / SPEED.001 and readout punctuation are SKEW-45 inside
  f1894-1902 (axis maximum 58.9, readout maximum 57.6). Before the
  rush no card crosses the SKEW-45 bound.
- Early tray axis cards are sustained SKEW-25: SIZE 37.6, SMALLER
  34.2, EARLIER 42.4 (6 rows with duplicates), axis median maximum
  36.9, roll 35.4, against reference axis 19.4 with roll at the
  low end. They are fixed in the world (axis normal variation
  maximum 0.0); the skew is the opening camera path against a
  tray-plane aim.
- Modes: boat REAIMED-WHILE-ABSENT 20 (tray aim to map aim while
  not drawn), ROTATES-ON-SCREEN 4 (houseboat/speedboat, f10-89),
  FIXED 2; readout ROTATES-ON-SCREEN 14 (f10-89 and f21-89),
  FIXED 24; axis, prop and terminal all FIXED. Boat normal
  variation maximum 55.8 is the re-aim, not tracking.
- Fixed lettering passes: prop 76 and terminal 2 FIXED-PASS; prop
  facing maximum 84.5 and median maximum 80.1 is keyboard/cover
  print seen at a grazing angle, world-fixed (normal variation
  maximum 0.0), never tracking. Terminal NONFINITE 2 are the
  duplicate rows B001 | LLM#2 and B007 | Google#2, whose matrices
  go non-finite late in the unit (the known unreadable duplicate
  channels); the single rows pass at facing maximum 38.4.
- Sign and title rows are never drawn in the source (named
  unjudged above); their orientation is decided by the sign and
  font consumer decisions, not here.

Decisions written into U4-GEN-INPUTS:
(1) End rush: boat/axis/readout cards exit or hide before the
camera passes them, or the pass is declared exit-by-camera with
the exit audit's decision; never leave cards drawn edge-on then
behind the camera by default. GEN check proves facing tiers and
behind frames per card.
(2) Early tray axis cards: re-aim SIZE/SMALLER/EARLIER to the
reference facing range, or declare tray-plane lettering with the
sustained skew and roll; decide before spec fill, one treatment
for the three neighbours.
(3) No pinning, no camera-derived size, no squash/shear in the
source: GEN cards keep world-fixed position/size, facing by
rotation only, proved by the same metrics (camera-space offset
variation, scale-depth variation, basis ratio, shear).
(4) Orientation mode is declared per card: fixed, re-aimed only
while absent, or deliberate on-screen turn (houseboat/speedboat
and the rotating readouts); no silent tracking.
(5) Terminal words carry once: the NONFINITE duplicate rows are
never carried into GEN.
(6) Prop/terminal lettering stays world-fixed physical print,
never camera-tracking; grazing facing is scene design, declared
where a prop word must be read.

Named limits: the FONT plane normal comes from the world matrix;
glyph extent is not in the dump (camera-framing audit scope), so
readability is angle, not pixels. Settled window as disclosed
above. Reference is locked Unit 3 GEN c01 only. Body/class from
the font audit classify(); near-miss FONT rows in the reference
are named, and Unit 4 has none drawn. Depth uses the
camera-framing plane rule.
