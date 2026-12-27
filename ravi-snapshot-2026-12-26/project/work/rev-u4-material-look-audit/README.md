# REV-U4-MATERIAL-LOOK-AUDIT — verdict: right way

No must-fix. Evidence: census.py/census.log, known-bad-rerun.log,
run-rerun.log beside this file.

## Critical list covered

- Known-bad re-run diff-empty; live re-run log (bar the csv path line)
  and materials.csv byte-identical: census keys 1516 = judged 1168 +
  near-miss 188 + never-drawn 160; verdicts PASS 1084,
  PASS-ANIMATED-DECLARED 80, GREY-DIFFUSE-NAMED 4.
- Census re-derived: keys unique 1516; types only
  MESH/CURVE/FONT/EMPTY/CAMERA/LIGHT, so drawn rigs are the near-miss
  set; slots 1349, none 0, missing 0, unreferenced materials 0,
  empty slots only on rigs.
- Animated-look completeness: the dump's `--look auto` discovers every
  animated node-tree property of every material/group/world; live look
  channels 537 all match the audit regex (channel count_outside 0),
  node-anim materials 81 in exactly boat-map 54 / grid-glow 26 /
  b048-mix 1, material-level anim null on all 224. Animated 47
  (20/26/1) re-derived; object colour worst drawn step/range 0.0.
- Synonym census count_outside 1 (`CRT | Deep teal`, static, no look
  channel); Map materials 54 all boat-pattern, Speed grid 26.
  Grey-diffuse census at tolerance 0.05 still only the 2 phosphor
  materials. Grid copies 18 agree on diffuse/lib/blend/users/node
  types, not only diffuse+nodes.
- Decisions (1)–(4) verified in U4-GEN-INPUTS task text; its
  depends_on includes the audit.
- Named limits accepted on builder evidence (emission inputs beyond
  look channels unstored, FONT role colour out of scope, static slots;
  reference scope is object-colour nonfinite, stated in README).

## Archive

4 rows in review-archive.jsonl, lesson folded into worker_research
same hour: (1) declared-family prefix over-accepts (`Map | workshop
wall` animated PASS-ANIMATED-DECLARED plant; live Map 54 all
boat-pattern); (2) look-channel regex silently drops
inputs[1]/group/world/obj-prop channel forms (live 537/537 match);
(3) declared-family jump exemption (worst step while drawn 0.880 at
f1060 glow C6) vs consumer decision (1) wording "zero jump"
unqualified — families owned by boat-colour/origin-grid audits;
(4) None/missing slot crashes the live loader with KeyError, judge()
plant preset (live slots none 0, missing 0).
