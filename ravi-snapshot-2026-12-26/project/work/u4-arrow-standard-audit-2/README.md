# Unit 4 arrow-standard audit, redo

Redo of the round-one audit after its review shortcut: pairs() hand-listed
the non-boat pairs and nothing asserted every classified head/shaft is
paired or named-unpaired, so the B045 history highlight rod was counted
judged while unpaired and undecided, and an extra Arrowhead.099 plant
classified head and dropped silently (known-bad-before.log: heads 19
paired 19, shafts 20 paired 19, unpaired B045 | Highlight.001; both
plants silently dropped; needle head base 0.01 PASS).

Fix: completeness assert over classified heads/shafts — paired exactly
once or named-unpaired with a verdict; extra, duplicate and swapped
members refuse by name through classify+pairs+judge (known-bad.log:
Arrowhead.099 and B045 | Highlight.003 refused by name, accepted only
when named-unpaired; duplicate pairing and swapped head/shaft refuse).
Judge also judges head base/len: needle plant FAIL-NARROW-BASE. Synonym
near-misses are named in the census: Indicator rods and pencil props.
Census judged count corrected to heads+shafts actually judged; rigs are
named unjudged.

Known-bad first (known-bad.log): planted old small head 0.077 on 0.018
FAIL-SMALL-HEAD, planted flat head/shaft FAIL-FLAT-IN-3D, NaN refused
by name, kit reference 0.154/0.124/0.018 PASS, classify plants refused
by name, completeness plants above. KNOWN-BAD PASS.

Census (run.log, census.csv): keys 1516, broad 90, rows 90,
difference 0; head 19, shaft 20, rig 39, near-miss 12 named
(Direction head flat never drawn, Major axis bars, Panel rails,
Speed heading label, Indicator rods, pencil props). Judged 39,
named_unjudged 51, judged+named 90.

Completeness (run.log): heads 19, shafts 20, paired 19,
named_unpaired 1, problems 0. The named-unpaired member is judged, not
skipped (unpaired.csv): B045 | Highlight.001, parent B045 | history,
rod_d 0.024, rod_len 1.903, drawn 34, span f1405-f1438,
FAIL-NO-HEAD. Its size and speed siblings each carry an arrowhead;
history carries none — the trio inconsistency, now named with a
decision for the consumer.

Pairs (pairs.csv, unchanged from round one): 19 pairs, PASS 15,
FAIL-SMALL-HEAD 4. Every pair ROUND/ROUND: no flat arrow in computer
space. Boat arrows PASS local head 0.154, base 0.124, shaft 0.018,
ratio 8.56. Register size/speed ratio 6.40 FAIL, history 8.27 PASS.
B045 size/speed highlight ratio 7.25 FAIL. Speed axis ratio 12.00 PASS.
Focus world ratio cutter med 3.30, houseboat med 3.91.

Decisions written into U4-GEN-INPUTS, superseding the round-one arrow
segment: rebuild register trio at kit proportion or declare; B045
size/speed head vs highlight rod, and history highlight headless —
give history a head like its siblings or declare the headless
highlight; focus emphasis keeps head proportion in world or declare;
speed axis normalise or leave; Direction head not carried.

Limits: local dims from geom dump, world ratio from basis norms on
grown frames; screen px size not judged (camera audit scope);
overlap shrink episodes not separated from focus thickening.
Re-run diff-empty (rerun.log).
