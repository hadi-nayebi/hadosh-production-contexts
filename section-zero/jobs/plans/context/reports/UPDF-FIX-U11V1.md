# UPDF-FIX-U11V1 (row 12219) — Unit 11 v1 keepout/artifacts fix

- `plans/context/units/unit-11/desc_v1.json`: keepout 0/17 -> 17/17, measured by new
  `keepouts_v1.py` from lettered `panels_v1` images using the same content mask
  `v1work/panels_u11.py` used for balloon placement (lum>60 or edge>50, blur>0.06),
  `panels_v1.json` balloon_boxes masked out. Boxes/panel [4,6,7,6,7,6,6,7,7,4,5,5,6,5,5,5,6];
  0 keepout/balloon overlaps. `v1work/make_desc_u11.py` reapplies keepouts on regen.
- `consolidation_v1.json`: internal version v1 added (was v0 != filename), raw/total 66.0
  stated (weights 100); visual/fresh done=1.0 now backed by landed artifacts (below).
- Verified 2026-12-13 14:17 EST: `consolidation_check.py plans/context/units/unit-11` exit 0, 0 defects;
  panels_v1 17/17 distinct md5; balloons <=2 17/17, area <=0.20 17/17 (max 0.156);
  moves 17/17; `fresh_check_v1.md` exists (round-1 4/17 table + row-12219 9-check
  worker-verification table appended, labelled not a fresh verdict; merged rounds 17/17
  in fresh_check_merged.md).
- PDF rebuilt from existing panels (no render): `unit-11-storyboard-v1.pdf`, 10 pages,
  visual gate PASS, raw/score 66.0, sha256 7bc23cbec8e6bcfcc185d742b08c21854748b80993f36f824c344efa193db29b.

## STATS
STATS new_items=17 sourced_items=17 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. keepout 17/17, 0 overlaps: src plans/context/units/unit-11/desc_v1.json, plans/context/units/unit-11/panels_v1.json
2. consolidation_check exit0, score 66.0: src plans/context/units/unit-11/consolidation_v1.json
3. PDF 10pp gate PASS sha256 7bc23cbec8e6bcfcc185d742b08c21854748b80993f36f824c344efa193db29b: src plans/context/units/unit-11/unit-11-storyboard-v1.pdf
4. panels 17/17 distinct, fresh 9-check table: src plans/context/units/unit-11/fresh_check_v1.md, plans/context/units/unit-11/fresh_check_merged.md
