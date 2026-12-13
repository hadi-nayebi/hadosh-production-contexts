# UPDF-FIX-U08-KEEPOUT (row 11313) — Unit 8 desc keepout 0/17 -> 17/17

- `plans/context/units/unit-08/desc_v1.json`: every panel now carries
  non-empty `keepout` content boxes (boxes a balloon must not cover),
  measured by new `plans/context/units/unit-08/keepouts_v1.py` from the
  lettered `panels_v1` images using the same content mask
  `panels_u08.py` used for balloon placement, with `panels_v1.json`
  balloon_boxes masked out. Silent P13/P16 included. Boxes per panel:
  [5,5,5,6,5,7,3,3,3,5,6,4,5,5,4,2,4]. `make_desc_v1.py` reapplies
  keepouts so a regen cannot wipe them.
- Verified: keepout 17/17, moves 17/17, balloons <=2 per panel,
  0 keepout/balloon-box overlaps, 17/17 distinct panel images.
- PDF rebuilt from existing panels only (no render):
  `plans/context/units/unit-08/unit-08-storyboard-v1.pdf`, 10 pages,
  visual gate PASS, score recomputed raw 78.8 in
  `consolidation_v1.json` (description fraction held 0.8; times still
  estimated), sha256
  3b155a376f728399414819769f2797d2494b7fd6db8209d77e58399b692a182d.
- Fresh check still 17/17: panels unchanged;
  `plans/context/units/unit-08/fresh_check_v1.md` round-3 tally
  CONFIRMED 17 / OFF 0.

## STATS
STATS new_items=17 sourced_items=17 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. keepout non-empty 17/17 panels, 0 overlaps with balloon_boxes: src plans/context/units/unit-08/desc_v1.json, plans/context/units/unit-08/panels_v1.json
2. PDF rebuilt, gate PASS, score raw 78.8, sha256 3b155a376f728399414819769f2797d2494b7fd6db8209d77e58399b692a182d: src plans/context/units/unit-08/unit-08-storyboard-v1.pdf, plans/context/units/unit-08/consolidation_v1.json
3. Fresh check 17/17 CONFIRMED, panels unchanged: src plans/context/units/unit-08/fresh_check_v1.md
