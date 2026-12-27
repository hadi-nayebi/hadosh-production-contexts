# REV-U4-COMPOSITOR-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix.

Critical list covered:
- Known-bad and live re-runs from a scratch copy diff-empty, nodes.csv
  byte-identical: muted/mute-string/unknown+lowercase+plural type/
  known-undeclared/missing+empty layer/wrong scene/NaN+bool Fac/Fac
  over range/unconnected Mix+Composite image/lowercase blend/use_alpha
  string/duplicate/orphan/no-Composite/bad link endpoint+index+type/
  dup link/ghost+NaN Fac fcurve path all refused by name through
  classify()+judge() and the graph judge. Reference Unit 3 source same
  declared types, Crossfade Fac span [126, 146] vmin 0.0 vmax 1.0; GEN
  spec compositor False, one view layer.
- Census re-derived independently from dump-v3.json (census.log): nodes
  4, links 3, types list agrees, PASS 4, links PASS 3, composite_outputs
  1, orphans [], anim fcurves 0, images 0, groups 0. Mix blend MIX,
  use_alpha False, Fac 0.0 static, w_second 0.0, second_input_dead
  True: Under the prints contributes nothing on any frame; Dissolve
  surfaces never reach output. Decisions (1)-(4) verified in
  U4-GEN-INPUTS task text; its depends_on includes the audit.
- Unseen-spelling census: dump node types outside claimed KNOWN set
  count_outside 0, outside DECLARED 0. Reviewer plants the builder did
  not contain: singular CompositorNodeRLayer, trailing-space
  CompositorNodeMixRGB and joined CompositorNodeMixRGB2 all
  UNKNOWN-TYPE-NEAR-MISS; Mix image input retyped VALUE caught as
  FAIL-LINK-TYPE/FAIL-ORPHAN in the graph judge.

Archive: 3 rows, lesson folded into worker_research same hour —
(1) unhashable type/blend_type (list) raises TypeError instead of
refusing by name (live strings, crash fail-closed);
(2) Mix weight formula assumes blend MIX + use_alpha False: ADD or
use_alpha True at Fac 0.0 PASSes with w_second 0.0/second_input_dead
printed, and Composite Alpha default range unjudged (-5 PASS; live
MIX/False, Alpha 1.0, consumer states both);
(3) Fac-anim reader accepts a non-Mix node path silently, duplicate
Fac fcurves overwrite, vmin/vmax outside [0,1] accepted (live fcurves
0; GEN decision re-proves weights from Fac default + fcurve).
Named limits accepted on builder evidence (node settings beyond detail
fields not in dump, groups/images 0; numeric-only socket defaults;
Unit 3 reference mute/wiring unjudged, no detail there).
