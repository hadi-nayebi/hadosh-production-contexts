# REV-U4-COLLECTION-VISIBILITY-AUDIT verdict: right way

No must-fix. Evidence beside this file: census.log, plants.log,
known-bad-rerun.log, run-rerun.log, scratch audit.py + CSVs.

Critical list covered:
- Known-bad and live re-runs from a scratch copy diff-empty (logs
  identical, collections.csv and objects.csv byte-identical):
  HIDDEN-DRAWN/HIDDEN/LAYER-SPLIT/EMPTY/NONFINITE/FAIL-COUNT/
  NEAR-MISS collection plants and NO-COLLECTION/MULTI/
  DUP-MEMBERSHIP/UNKNOWN-COLLECTION/HIDDEN-DRAWN/NONFINITE object
  plants through classify()+judge(), aggregate memberships 3 unique
  2; reference locked Unit 3 source collections 17 PASS 16
  PASS-ROOT 1, objects 1631 PASS 1631, root_only 4,
  hide_render_true 0, view_layers 0 (layer exclusion unjudged in
  reference, stated).
- Census re-derived from CSVs and the dump (census.log):
  collections 19 verdicts PASS 14 EMPTY 2 LAYER-SPLIT 2 PASS-ROOT 1,
  counted_sum 1376, declared=counted everywhere; objects 1376
  PASS 1376, memberships 1376, unique 1376, root_only 6,
  collection_hidden 0; per-collection member counts and drawn_any
  re-derived from objects.csv, mismatch none. Dump: collections 18
  fields children/hide_render/lib/name/objects (no collection
  hide_viewport, named limit), layers ViewLayer + Under the prints
  19 rows each, excluded exactly Dissolve | linked surfaces /
  Printed surfaces, vlc hide_true none, membership lib local 1376,
  hide_render bool 18.
- Decisions (1)-(6) verified in U4-GEN-INPUTS task text (segment at
  the COLLECTION-VISIBILITY requirement, depends_on includes the
  audit): named collections declared visibility, Dissolve/Printed
  layer-split reproduced or declared merge and Dissolve never
  dropped as never-drawn, empty 03.01/03.03, root_only 6,
  low-drawn 06/07/08 not carried whole, collection hide_viewport
  declared in GEN.
- Unseen-spelling census: dump collection names containing
  scene/collection synonyms outside the exact root count_outside 0
  (census.log). Reviewer plants the builder did not contain
  (plants.log): SCENE COLLECTION and trailing-space root NEAR-MISS,
  empty/None/int name NEAR-MISS, string/int membership NEAR-MISS,
  lowercase scene-collection membership UNKNOWN-COLLECTION,
  duplicate membership across lib values DUP-MEMBERSHIP, bool/
  negative drawn NONFINITE, declared None NONFINITE.

Archive (3 rows, lesson folded into worker_research same hour):
1. View-layer-collection hide_render is collected and counted
   (vlc_hide_render_true) but never judged: plant with vlc hide true
   in both layers verdicts collection PASS and object PASS. Live
   vlc hide_true 0 in both layers and the consumer prints that 0
   beside decision 1 zero hidden, so a/b/c absent live.
2. Nested collection paths parse split("/",1): an excluded
   Scene Collection/Parent/Child reads Child PASS with no excluded
   layers (slash-bearing flat names like 03.01 / ... parse right).
   Live tree flat, children total 0, limit named; GEN decision 1 is
   a flat named list.
3. Joined synonym SceneCollection classifies named PASS, and
   excluded_layers vocabulary is uncensused: duplicate
   [ViewLayer, ViewLayer] and unknown [Nope, AlsoNope] both read
   HIDDEN-DRAWN (false-alarm direction). Live synonym
   count_outside 0, live excluded exactly the two known layers.
Named limits accepted on builder evidence (drawn is main-ViewLayer
presence at visible scale, not second-layer picture; collection
hide_viewport absent from dump; reference has no view-layer tree or
drawn map; object hide snapshot vs hide_anim 107).
