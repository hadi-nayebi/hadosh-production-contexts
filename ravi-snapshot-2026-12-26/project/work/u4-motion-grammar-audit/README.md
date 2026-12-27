# Unit 4 motion-grammar audit (Dec 26, 2026)

Read-only prep the first Unit 4 build consumes. Rules: sensible
physical origin per asset; grow from a ~3% dot to full size at the
apex; true ballistic arcs (~16 frames); keep the bounces. Every
entrance in the Unit 4 dump measured (not-drawn -> drawn after
frame 1): start basis ratio vs settled, frames to full size, origin,
travel, arc deviation from the straight chord, size at apex, bounce
flags. Evidence: audit.py, known-bad.log, run.log, rerun.log
(diff-empty), entrances.csv 446 rows.

Known-bad first, PASS: planted full-size straight slide POP-SLIDE,
full-size pop POP-IN-PLACE, dot-grow straight GROW-SLIDE with
NO-BOUNCE flagged, dot-grow arc with bounce settle GROW-ARC
bounce-flagged, NaN basis NONFINITE — all through classify()+judge()
together, names never classify. Locked Unit 3 reference (chunk C1
dump): keys 1582, events 214, verdicts GROW-ARC 43, GROW-IN-PLACE
42, GROW-SLIDE 4, PARTIAL-GROW 12, POP-IN-PLACE 48, POP-SLIDE 56
(axis/notch assembly slide is locked precedent), SHORT 9; grow
entrances 89, bounce-flagged 31, frames-to-full median 15.0,
grow-arc apex-ratio median 0.844.

Unit 4 census: keys 1516 = judged-objects 438 + never-drawn 160 +
from-f1-no-entrance 918. Events 446: GROW-ARC 142, GROW-IN-PLACE
202, PARTIAL-GROW 47, POP-IN-PLACE 40, POP-SLIDE 15, GROW-SLIDE 0.
Grow entrances 344, bounce-flagged 161, no-bounce 183,
frames-to-full median 13.0, max 39; grow tf>30 18 (speed/history
assembly f76 tf 36, focus rings tf 38 and 39, third-slot ink f20 tf 31).
Grow-arc apex-ratio median 0.224 vs locked Unit 3 0.844: Unit 4
growth lags the flight and reaches full size at landing, not at the
apex. POP-SLIDE groups: f9 coordinates ink 11 (ratio 0.909, tf 42),
f58 spindle/arrowhead 2 (Z axis assembly, travel 1.097 and 2.186),
f696 shutter blades 2 (travel 2.210, the shutter sweep itself).
PARTIAL-GROW groups: f128 plumb/drop assembly 43 (ratio 0.803,
tf 59), f1453 speed highlight 3 (ratio 0.684, tf 1), f9
coordinates ink 1 (ratio 0.643). Nonfinite present frames total 588
(the unreadable late channels; no entrance judged on them).

Decisions written into U4-GEN-INPUTS: (1) growth curve — land
full-size-at-apex like locked Unit 3 (apex-ratio 0.844) or declare
landing-full growth; (2) f9 coordinates ink and f128 plumb/drop
partial-grow assemblies — grow from dot or declare assembly reveal;
(3) f58 Z spindle/arrowhead and f696 shutter full-size travel —
declare assembly/shutter motion (locked axis-slide precedent) or
grow them; (4) slow grows over tf 30 — declare assembly pacing or
retime toward ~16 frames; (5) bounce flags 161 of 344 — GEN keeps
source bounce where present, no blanket no-bounce settle.

Named limits: basis is max-axis world scale (parent growth counts,
shader/alpha reveals do not); origin recorded per entrance in
entrances.csv, semantic origin (book/CRT/tray) judged per group in
the decisions, not per member; bounce flags are basis/z measures,
assembly members share the parent motion; entrances after the
unreadable late frames are not judged.
