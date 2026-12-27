# REV-U4-SHAPEKEY-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: census.py/census.log
beside this file; builder evidence work/u4-shapekey-audit/.

Professional method (researched independently): a data audit judges
the real product from its primary source and re-derives every number
(reproducible-builds verification by rebuild-and-compare,
https://reproducible-builds.org/events/berlin2016/reproduciblebuildsdefinitionII/ ;
read every line, Google code review practice,
https://google.github.io/eng-practices/review/reviewer/looking-for.html ).
Blender shape keys: value is clamped by slider_min/slider_max unless
the range is widened, mute disables a block, relative keys evaluate
against their relative key, absolute keys against eval time
(Blender manual, Shape Keys). The audit's verdict vocabulary
(MUTED/FAIL-RANGE/NONFINITE/UNKNOWN-OWNER) matches those fields.

## Critical list covered

- Known-bad and live re-runs from a scratch copy diff-empty
  (known-bad.log, run.log, shapekeys.csv byte-identical): muted
  MUTED; NaN/inf/bool/string value, inverted/half/NaN range, empty
  name, duplicate name, reference/relative not a block, mute-string
  NONFINITE; out-of-range FAIL-RANGE; plural/lowercase kind, ghost
  and empty owner UNKNOWN-OWNER — all through classify()+judge().
- Census re-derived independently (census.py): owners 7, blocks 38,
  dump/sdna owner sets identical (symdiff 0), values zero 31, one 7,
  between 0, animated 0. Block records carry curval,name only, so
  mute/range/relative/use_relative recorded 0 is measured, not
  stubbed. Field synonym census claimed_shape_keys 2051,
  count_outside 0.
- Reference: locked Unit 3 source owners 7, blocks 38, same owners
  and block names (same_owners_names 1); no curval there, stated.
- Decisions (1)–(4) verified in U4-GEN-INPUTS task text; its
  depends_on includes U4-SHAPEKEY-AUDIT.
- Unseen plants the builder did not contain: field spellings
  morph_targets/key_blocks/shapekey/blendshape land outside-counted,
  sk_blocks outside the regex (live count_outside 0); owner_kind
  SURFACE UNKNOWN-OWNER (fail closed); whitespace-padded owner
  UNKNOWN-OWNER.

## Archive (2 rows, archive_report.py --check rc 0, lesson folded
into worker_research same hour)

1. Printed identity dimensions unjudged: index wrong/string, blank
   mesh/key, reference block value 1, relative-self PASS. Live index
   sequential, names present, reference values 0, relative
   unrecorded; consumer declares by owner+name and the GEN check
   reads the built scene. repeat_key "audit judge: printed
   dimension never judged" (SKILL GAP line still prints, owned
   elsewhere).
2. Claimed owner-kind set omits SURFACE, a Blender shape-key owner
   (fails closed UNKNOWN-OWNER; live SURFACE 0), and sk_blocks sits
   outside the field-synonym regex (live count_outside 0, extractor
   field shape_keys authoritative).

Named limits accepted on builder evidence: mute/range/relative/
use_relative/eval-time judged on plants only (dump records none;
decision 1 reads them from the built scene); curval is stored end
state, animated 0 from extractor lists; Unit 3 value agreement is
names/owners only.
