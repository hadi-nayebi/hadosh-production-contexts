# REV-U4-ANIMATION-CHANNEL-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence beside this file:
`census.log` (independent census + reviewer plants),
`known-bad.log`, `run.log` (scratch-copy re-runs), `audit.py`
copy, `channels.csv`, `evaluated.csv` (scratch outputs).

## Critical list covered

- Known-bad and live re-runs from a scratch copy diff-empty
  (logs identical, both CSVs byte-identical): 19 plants
  through classify()+judge() — NaN/inf/string/bool NONFINITE,
  orphan ORPHAN-NEVER-DRAWN, constant CONSTANT-KEYED, bezier
  alpha BEZIER-SCALE-ALPHA, span FAIL-SPAN, unknown/empty
  interp + bezier hide + modifier FAIL-INTERP, synonym paths
  near-miss named still judged, extra member PASS. Reference
  locked Unit 3 GEN evaluated 1238 finite 1045 nonfinite named
  193 unreadable 0; Unit 3 source fcurves 1869 hard failures 0.
- Census completeness re-derived independently: whole-JSON
  walk of dump-v3.json finds 427 anim dicts / 1659 fcurves,
  exactly the builder's anim_blocks census — no anim block
  nested outside the walked locations. Fcurves 1659 judged
  1659 named unjudged 0; verdicts PASS 554, BEZIER-SCALE-ALPHA
  426, CONSTANT-KEYED 546, ORPHAN-NEVER-DRAWN 133; flags equal
  verdicts. Evaluated 1016 judged 1006 unreadable named 10,
  kinds near-miss 0. Actions 427 referenced once, zero-fcurve 1.
- Findings spot-derived: keys total 47668, span 1..1962, no
  NONFINITE/FAIL-SPAN/FAIL-INTERP; constant-keyed 546 holding
  18812 keys, alpha component 134 all constant; orphan 133 on
  50 never-drawn owners named in run.log; bezier 426 all scale,
  none alpha; drawn negative-determinant frames 0; object
  alpha min/max 1.0, outside range 0; dof data rows PASS drawn
  1962. Decisions (1)–(6) verified in U4-GEN-INPUTS task text;
  its depends_on includes the audit.
- Unseen-spelling census: distinct live fcurve paths 14,
  count_outside PATH_OK 0; interp values BEZIER/LINEAR/CONSTANT
  only, outside INTERP_OK 0; mods none; alpha-word/color paths
  none. Reviewer plants the builder did not contain: capital
  `Scale`, trailing-space `location `, `delta_rotation_euler`
  near-miss named; single-quote node path near-miss +
  BEZIER-SCALE-ALPHA; inputs[1] alpha idx3 BEZIER-SCALE-ALPHA;
  lowercase `bezier` FAIL-INTERP; span bool FAIL-SPAN;
  material with no users ORPHAN-NEVER-DRAWN.

## Archive (2 rows, lesson folded into worker_research)

1. judge() intervals wrong-type raises TypeError/ValueError
   instead of refusing by name; nkeys bool PASS; inverted
   vmin>vmax PASS. Live dump shapes well-formed (census
   above), consumer is the GEN check on generated curves;
   a crash is fail-closed, never a silent pass.
2. Alpha/hide detection is path-vocabulary-bound: object
   `color` idx3 bezier and `hide_select` bezier land NEAR-MISS
   named (finite/span still judged) but not
   BEZIER-SCALE-ALPHA/FAIL-INTERP. Live count_outside 0, no
   such paths in Unit 4; GEN check vocabulary must name them
   before decision (1)/(4) wording is relied on.

Named limits accepted on builder evidence (fcurve summaries
not key handles, overshoot on evaluated data; motion shapes
are the motion-grammar audit's scope).
