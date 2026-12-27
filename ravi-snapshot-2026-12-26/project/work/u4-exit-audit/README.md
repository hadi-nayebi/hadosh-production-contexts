# Unit 4 exit audit (U4-EXIT-AUDIT, Dec 26 2026)

Read-only prep the first Unit 4 build consumes. Rule (standards
Exits): exits chosen per asset per unit, never one unit-wide rule;
the same asset type never exits differently in nearby scenes.

## Known-bad first (known-bad.log, PASS)
Plants through classify()+judge() together: shrink SHRINK, fade
FADE, pop POP-OUT, full-size slide SLIDE-OUT, NaN NONFINITE;
unseen-spelling names typed by anchored case-insensitive patterns
or named near-miss; same-type shrink+fade nearby flagged as one
mixed cluster; an exit beginning inside a beat and ending after it
flagged OVERRUN, finishing inside clear. Locked Unit 3 reference
through the same code: keys 1582, events 305, verdicts
PARTIAL-SHRINK 2 POP-OUT 46 SHORT 9 SHRINK 71 SHRINK-TRAVEL 119
SLIDE-OUT 58; mixed-nearby clusters 2 (boat-shape pop 6 shrink 4,
label pop 2 shrink 8) - locked precedent itself mixes assembly
exits, so Unit 4 clusters are decide-per-group, not automatic
defects. First judge draft missed the full-size slide (basis and
alpha stay full); exit start is now the last full-size, full-alpha,
still frame in the exit window.

## Census (run.log, rerun diff-empty)
Keys 1516 = judged-objects 500 + never-drawn 160 +
drawn-to-end-no-exit 856; named-unjudged 1016. Events 508:
PARTIAL-SHRINK 3 POP-OUT 194 SHRINK 159 SHRINK-TRAVEL 149
SLIDE-OUT 3, FADE 0 PARTIAL-FADE 0. Types: arrow 13 boat-shape 6
card 23 grid 173 label 78 leader 4 near-miss 4 other 205
register 2. Duration median 13.0, max 89, over-30 64.
Beat-overrun exits 0.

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
4. Arrow mixed f1325-1387: pop 1 (speed axis) against shrink 2
   (indicators): shrink the axis with its indicators or declare.
5. End-rush pop-outs (labels, indicators, CRT parts at the unit
   end): declare exit-by-camera or shrink before the rush.
6. Card 23, boat-shape 6 and leader 4 exits are all shrink
   family: keep.
7. Slow exit max 89 (partial-shrink slot digit, ratio 0.898):
   declare assembly pacing or retime.

## Named limits
Alpha is object colour only; shader/GN alpha fades are not in the
dump and not judged. Parent motion counts in basis/travel, so
assembly members share the parent exit. Type patterns are
name-anchored; other 205 events are named untyped, near-miss 4
named. Exit window is the last drawn span; re-entrances are
separate events.
