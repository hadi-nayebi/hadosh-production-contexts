# U4-ORIGIN-GRID-PULSE-AUDIT

Read-only origin-grid audit over `unit4-build/dump` v3, prep the
first Unit 4 build consumes. Standard: a grid belongs to an origin
and shows only in that origin's space; shared look, per-grid
duration, pulses and their words, open/leave timing, size and
orientation; Z only once introduced; constant contrast while on;
stays while narration is about that space, leaves when it would
distract; never slanted.

Method: census first, from the parent tree in dump-v3.json, never a
keyword universe. Source 1516 keys = judged 116 (tray grid 62,
speed grid 54) + named unjudged 1400 (near-miss 24 register/corner
assembly members parented to the grid plane, synonym
count_outside 5, non-grid 1376 in the class count, which includes
the synonym 5). grids.csv 116 rows: per-member span, slant, alpha,
origin. An extra member matching a judged family refuses by name.
Pulse = radial-light expansion plus Passing-light glow peak.
Contrast = Speed-grid Glow channels plus object-colour alpha.

## Known-bad first (known-bad.log)

Plants through classify()+judge() together: outlives-space,
slanted, early, NaN, contrast-drift each flagged by name; clean
plant PASS; extra Parallel member refused by name; lowercase grid
synonym named by the census, never judged. Locked Unit 3 C1 origin
grid f1-842, origin 0.1, -0.58, 0.144 constant, slant 0.0000,
verdict PASS; its ring members drawn 0 frames, named. Object-colour
alpha there is 0.000 with shader-driven contrast, so alpha is
reported, never judged. KNOWN-BAD PASS.

## Tray size/history grid: PASS, handover squash to declare

Members 62, visible f1-93, slant_max 0.0000, no pulse. It leaves
during the B036 to B037 pause while the speed grid builds. The
leave is an anisotropic squash, not a dissolve: basis scale at f76
is 0.6468 / 0.3946 on two axes, at f88 0.19 / 0.05, and the
third axis collapses only f88-93. Decide before spec fill: declare
the handover squash, or leave by uniform shrink/dissolve like the
shared grid look.

## Speed-reference grid: EARLY-67f, CONTRAST-DRIFT-104f

Core 54, lines 36, visible plane f76-1801, slant_max 0.0000. The
plane builds f76-114 and rises z 0.120 to 1.384 over f128-207,
but B037 ("Let this grid mark a reference speed") starts f143:
the grid is drawn 67 frames before its words, and crosses the
words while rising. Decide: declare the build in the pause, or
delay the build to the words. The Z spindle f58-1325 is inside
B036, which introduces the third direction, so Z timing passes;
but the spindle leaves at f1325, at the B045 register, while the
plane stays to f1801. Decide: declare the Z exit, or keep Z with
its plane.

Pulses 2, both radial-light expansions to scale_max 2.050 with
glow_max 1.0000: f154-207, glow peak f161, inside B037; and
f463-515, glow peak f470, inside B038. No narration word names
either pulse. Decide per grid: declare both pulses as emphasis on
those beats, or drop/re-time the second, which lands after the
speed-change moment in B038.

Contrast is not constant while on. Grid glow (18 channels) changes
on 104 frames f130-540, max 0.2918@f191, settled 0.1170.
Principal-axes glow changes f130-1108, history-axis glow
f130-1122, spindle glow f58-1147. Decide: hold settled contrast
while the grid is on, pulses excepted, or declare the rise
emphasis and the long settle.

Size and leave: parallel line origins at f300 span x -2.969..3.169,
y -2.631..1.471, line lengths 6.720 and 4.700, so lines cross the
frame edge; shader line-end dissolve is not in the dump and cannot
be proven here. GEN must prove lines dissolve inside frame or
resize. The grid also shrinks while on: principal basis 0.36 by
f617, parallel basis 0.48 by f617, then holds to the exit shrink
f1788-1801. It stays through B040-B047 (photo, comparison, purpose,
register, trial direction) and leaves before B048. Decide: declare
the suspended plane as the space those beats happen in, shrink
included, or leave earlier when it would distract.

Re-run: grids.csv byte-identical, logs identical.

## Named limits

Shader reveal/dissolve and material alpha inside the grid mesh are
not in the dump matrix; contrast is judged from Glow channels and
object colour only. Beat onsets are inventory takes_v2; word-level
pulse timing inside a beat is not judged. EMPTY rigs span the whole
unit in grids.csv and are excluded from visible spans. Grid-arrow
geometry (hub, shared transform) is the grid-arrow audit's scope,
not re-judged here.
