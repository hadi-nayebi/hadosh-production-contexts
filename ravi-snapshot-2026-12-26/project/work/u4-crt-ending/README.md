# U4-CRT-ENDING — Unit 4 ends flying into the CRT amber point

Fill: `unit4-build/spec-rows-crt-ending-fill.json` (prepared on a spec copy in
`work/u4-crt-ending/spec-copy/`; live `unit4-build/spec/` untouched).
Generator: from PROJ `python3 work/u4-crt-ending/make_fill.py`
Proof: from PROJ `python3 work/u4-crt-ending/check_crt_ending.py` (log: check.log)

## Census: current ending

- Rush runs to frame 1962 on the build basis, frame 1950 after the unchanged
  retime; last narration take starts at frame 1847.
- Camera already flies straight at the B048 Interior centre and ends
  centred on it: end position [3.5837, 1.2411, 1.1682], distance to
  that centre 1.0150. That centre is exactly where Unit 5 opens: its amber
  object sits there, centred at [640.0, 360.0], distance 0.9585.
- But Unit 4 has no amber point object: phosphor is drawn frames 1865 to
  1949, interior frames 1950 to 1962, and the centre of the final frame is
  empty deep teal. The phosphor projection scale shrinks 0.8666 to 0.3301
  (the glow spot forming on screen), then resets to 1.0 at frame 1950.
- Camera is still moving at the end: end step 0.0565, max step 0.1152,
  max rotation step 0.436 degrees.

## New ending

- Dolly tail re-eased from frame 1931 to frame 1962 (cubic Hermite, value and
  velocity matched at frame 1930, velocity zero at frame 1962). Rails, aim,
  end pose and DOF keys untouched; camera identical to frame 1930
  (max position difference 0.00e+00), end pose identical.
- New max step 0.1192 at frame 1935 (current max 0.1152), tail steps monotone
  decreasing after frame 1935, last steps 0.0364, 0.0289, 0.021, 0.0129,
  0.0044 — settles to rest on the point instead of cutting mid-rush.
- The same amber object Unit 5 opens with is added at the interior centre
  (parented to the CRT glass at the interior local location), drawn frames
  1950 to 1962 with the interior, growing from a dot to its Unit 5 opening
  scale. Final frame: projection [640.0, 360.0], diameter 25.7 px against
  Unit 5 opening 27.3 px, ratio 0.944 — the point continues across the join
  at near-identical size, then Unit 5 shrinks and fades it. The frame is
  filled by the dark interior with the point centred; a point literally
  filling the frame would jump back to 27.3 px at the Unit 5 opening.
- Diameter assumes the shared ball mesh is unit radius; the ratio across the
  join does not depend on that assumption. Stills at application verify
  centre, diameter and glow interaction.
- Census diff on the spec copy: 98 diff paths, undeclared none. DOF
  untouched, length and retime unchanged, rails and aim untouched.
- Known-bads caught: no-ease tail, amber missing, amber off-centre, unknown
  op refused by name, wrong dolly span refused by name.

## DOF flag (owned by another worker, not touched)

DOF settings in live camera: focus distance and f-stop keys end before
the ending segment (f-stop 64). Final amber distance is 1.0150, sharp at that f-stop, so
no DOF change is needed for this ending. If the DOF route switches focus to
the aim empty, note the aim target sits far beyond the amber point.

## Application requirement

Owner U4-GEN-C3: add the amber object to the Unit 4 props library reusing
the Unit 5 definition (same mesh, material and colour), apply this fill
before the C3 build, and verify stills at frames 1950 and 1962 against the
Unit 5 opening frame.

## Named limit: builder dry run

Dry run on the spec copy over the C3 range was refused before any layer ran:
the reference dump carries unreadable entries in that range (log:
dryrun.log, SCOPE REFUSED). That refusal is in the reference dump, not in
this fill; earlier chunk ranges dry-run clean. Owner U4-GEN-C3 confirms the
builder route at application, with stills. No must-fix is hidden by this:
the fill changes only declared paths (census above) and the camera maths is
judged per frame by the proof; what remains unverified without Blender is
the added library object, which is the named requirement above.
