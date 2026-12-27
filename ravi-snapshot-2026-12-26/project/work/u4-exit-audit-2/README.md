# Unit 4 exit audit redo (U4-EXIT-AUDIT-2, Dec 26 2026)

Redo of U4-EXIT-AUDIT after review shortcut: round 1 searched for
the exit start only in the last 90 drawn frames, capping every
duration and hiding beat-overruns, undisclosed. This redo measures
uncapped and states the definition.

## Exit-window definition (stated, no cap)
Exit start is the last full-size, full-alpha, still frame in the
whole drawn span; duration runs from there to the last drawn
frame. There is no search window: a long assembly shrink counts in
full, so duration and beat-overrun can exceed any beat. Whether
long assembly motion is an exit or pacing is a GEN decision below,
seen with the real numbers, not hidden by a window.

## Known-bad first (known-bad.log, PASS)
Round 1 plants still pass through classify()+judge() together:
shrink SHRINK, fade FADE, pop POP-OUT, full-size slide SLIDE-OUT,
NaN NONFINITE, mixed-nearby cluster, beat-overrun flagged/clear.
New long plants exceed 90 frames uncapped: long-shrink duration
119 and long-slide duration 121, each flagged beat-overrun.
Judge now refuses a NaN measured value by name (NONFINITE).
Locked Unit 3 reference through the same code: keys 1582, events
305, mixed-nearby clusters 2; verdicts unchanged from round 1.

## Census (run.log, rerun diff-empty)
Keys 1516 = judged-objects 500 + never-drawn 160 +
drawn-to-end-no-exit 856; named-unjudged 1016. Events 508:
PARTIAL-SHRINK 3 POP-OUT 194 SHRINK 159 SHRINK-TRAVEL 149
SLIDE-OUT 3, FADE 0 PARTIAL-FADE 0. Types: arrow 18 boat-shape 6
card 23 grid 173 label 78 leader 4 near-miss 4 other 200
register 2 (beat-prefixed highlight rods and bare axes now typed
arrow). Duration median 13.0, max 523, over-30 64, over-90 15.
Beat-overrun exits 15 under the uncapped definition.

## Findings, decisions in U4-GEN-INPUTS
1. No fade anywhere: object-colour alpha never drops; GEN exits
   are shrink/pop/slide, or declare a shader fade the dump cannot
   judge.
2. Grid mixed nearby, clusters 4 in all: grid shrink 43 against
   pop 46 across f527-617 (staggered grid pop-out), grid pop 36
   against shrink 2 at f1801: one grid exit mode per scene, or
   declare the staggered dissolve.
3. Label mixed f8-36: pop 10 against shrink 28 (coordinates ink
   pops while tray labels shrink): unify the tray-label exit or
   declare the difference.
4. Arrow mixed f1325-1387: pop 1 (speed axis) against shrink 3
   (indicators and highlight): shrink the axis with its
   indicators or declare.
5. End-rush pop-outs (labels, indicators, CRT parts at the unit
   end): declare exit-by-camera or shrink before the rush.
6. Card 23, boat-shape 6 and leader 4 exits are all shrink
   family: keep.
7. Long exits uncapped: houseboat assembly shrink duration 523
   (exit_start f1293, last f1816) and 519, slot digit
   partial-shrink duration 214 ratio 0.898 (exit_start f20, last
   f234); beat-overruns 15 are exactly these long assembly exits.
   Declare assembly pacing under the stated definition or retime;
   do not read them as ordinary beat exits.

## Named limits
Alpha is object colour only; shader/GN alpha fades are not in the
dump and not judged. Parent motion counts in basis/travel, so
assembly members share the parent exit and its long duration.
Type patterns are name-anchored; other 200 events are named
untyped, near-miss 4 named. Re-entrances are separate events.
