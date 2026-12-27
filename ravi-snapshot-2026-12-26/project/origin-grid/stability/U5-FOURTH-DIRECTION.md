# Unit 5 fourth direction — candidates for Hadi to choose

Read-only research, Dec 24, 2026. Nothing in the film was changed.

## The moment

Unit 5, joined film about 6:06: “What they share needs one more direction,
perpendicular to all three.” Later, about 6:36–6:40: “As straight lines from
the distant origin, or bend them at the local origin. Their fourth coordinate
is identical.”

Now the distant origin is placed from a camera axis
(`origin-grid/prep/u5geom.py:11,19`; `unit5-ravi-v2/project/direction.py:10–11`).
Measured in the audit, that makes the common run lie about 8° from the HISTORY
axis, so on screen it can read as “more history”, not as a fourth direction.

## Coordinate convention used here

One film frame:

- X = SIZE
- Y = HISTORY
- Z = SPEED = world up
- XY = the flat grid plane

That axis assignment is already in the Unit 5 builder
(`unit5-ravi-v2/project/memory.py:125`: size X, history Y, speed Z).

`d4` below is the direction of increasing fourth coordinate, drawn from the
distant origin toward the local origin. The distant origin is

`FAR = O − D·d4`

where O is the local hub. I keep the present distance `D = 33` plate units
`= 1.023` world units, so this choice changes only the direction, not the
amount of magnification. The absolute position of O is set by the film-frame
and hub jobs; the vectors below are the invariant part.

One honest limit: a direction perpendicular to SIZE, HISTORY and SPEED cannot
exist inside a 3D drawing, because those three already span the drawing. The
fourth direction is perpendicular in the 4D data; `d4` is its drawn image.
So the choice is which drawn image is most truthful and readable. It must not
be taken from a camera.

Boat data used: the 13 tip vectors in `plate4.json`, read exactly as
`direction.py:6` reads them. Their mean is
`(0.1269, 0.0272, 0.1392)` plate units.

## Candidate A — equal angle to all three axes, best sign octant (recommended)

Definition: `d4` makes the same angle with SIZE, HISTORY and SPEED. There are
eight sign choices `(±1, ±1, ±1)/√3`; choose the one whose line stays farthest
from every boat arrow line. From the 13 boat tips that is the `(-, -, +)`
octant.

- `d4 = (-0.57735, -0.57735, +0.57735)`
- `FAR − O = (+0.59063, +0.59063, -0.59063)` world units
- Angle to SIZE / HISTORY / SPEED: **54.74° / 54.74° / 54.74°**
- Crosses the XY grid plane at 35.26°
- At the bend, the 13 branches turn between 52.2° (speedboat) and 156.7°
  (trireme) from the incoming common run; median 93.8°
- Straight shafts from FAR spread only 0.69–2.46° around `d4`, so the distant
  view still reads as one tight bundle

What it looks like: at the bend the common run rises diagonally through the
flat grid, coming from below the grid on the positive-SIZE, positive-HISTORY
side, moving against SIZE and HISTORY and up SPEED in equal measure. No named
axis is favoured. At the landing, the dashed straight lines come up through
the local grid on that same diagonal while the grid stays flat and SPEED stays
vertical. The one cost: the trireme branch folds back the most (156.7°),
because its local arrow points most nearly opposite the common run.

Why this is the recommendation: it is the closest a 3D drawing can come to
“perpendicular to all three” without favouring one axis, it is a simple stable
definition, and the boat data still decides the sign octant. If the boat data
changes slightly, the direction does not drift.

## Candidate B — mean boat direction

Definition: `d4` is the average of the 13 boat tip vectors, normalised.

- Mean tip: `(0.1269, 0.0272, 0.1392)`, length 0.1903 plate units
- `d4 = (+0.66684, +0.14298, +0.73136)`
- `FAR − O = (-0.68218, -0.14627, -0.74818)` world units
- Angle to SIZE / HISTORY / SPEED: **48.18° / 81.78° / 43.00°**
- Crosses the XY grid plane at 47.00°
- At the bend, branches turn 25.8° (carrack) to 147.2° (runabout);
  median 85.7°
- Straight shafts spread 0.99–2.16° around `d4`

What it looks like: the common run is steep and lies mostly in the
SIZE–SPEED vertical plane, almost perpendicular to HISTORY. At the bend the
history differences splay sideways from a mostly size-and-speed diagonal. At
the landing the dashed bundle crosses the grid steeply from the negative-SIZE
side. The carrack branch turns only 25.8°, so it can read as continuing
straight rather than bending.

Why not recommended: the mean is an average of the first three coordinates,
not the fourth coordinate. It also favours SPEED and SIZE over HISTORY, and
the direction would move whenever the boat data moves.

## Candidate C — farthest from every axis and boat line (most legible)

Definition: choose the unit vector, with positive SPEED component, that
maximises the smallest angle to the three axis lines and to all 13 boat arrow
lines. Solved from the 13 tips; the binding constraints are SIZE, SPEED and
the trireme line, each at 46.29°.

- `d4 = (-0.69106, -0.21180, +0.69106)`
- `FAR − O = (+0.70696, +0.21667, -0.70696)` world units
- Angle to SIZE / HISTORY / SPEED: **46.29° / 77.77° / 46.29°**
- Crosses the XY grid plane at 43.71°
- At the bend, branches turn 50.2° (kayak) to 133.7° (trireme);
  median 98.8°. No branch continues straight and none folds back sharply.
- Straight shafts spread 1.26–2.33° around `d4`

What it looks like: the common run rises mainly against SIZE and up SPEED,
with only a slight HISTORY component. At the bend every branch visibly turns.
At the landing the dashed lines cross the grid on a clear size–speed diagonal
from below the positive-SIZE side. This is the easiest of the three to read.

Why it is second, not first: it is fitted to these exact boat tips and it
favours HISTORY by being nearly perpendicular to it (77.77°) while sitting
46.29° from SIZE and SPEED. It answers “most distinct on screen”, not
“equal to all three”.

## Comparison

| Candidate | d4 (SIZE, HISTORY, SPEED) | Angles to SIZE/HISTORY/SPEED | Bend turn range | Main strength | Main cost |
|---|---|---:|---:|---|---|
| A equal angle | (-0.577, -0.577, +0.577) | 54.7° / 54.7° / 54.7° | 52–157° | Truthful to “perpendicular to all three”; stable | Trireme folds back most |
| B mean boat | (+0.667, +0.143, +0.731) | 48.2° / 81.8° / 43.0° | 26–147° | Directly from boat average | Mixes fourth coordinate with average of first three |
| C farthest line | (-0.691, -0.212, +0.691) | 46.3° / 77.8° / 46.3° | 50–134° | Clearest bend; never masquerades as axis/boat | Fitted to current tips; favours HISTORY |

## Recommendation

Choose **A** if the priority is the meaning of the narration: one more
direction, equal to all three named axes, with the sign octant chosen from the
boat data so it stays as clear of the boat arrows as an equal-angle direction
can. Choose **C** only if, in the proof still, the trireme fold-back in A reads
as a mistake; C is the legibility-first version. I do not recommend B.

Proof before any render, once chosen: assert `|d4| = 1`; assert the three
axis angles match the table to 0.01°; assert `FAR = O − 1.023·d4` to 1e-4 world
units; assert no camera rotation is read in the definition; and assert every
straight shaft tail is at FAR and every bent branch starts at O, per frame.
