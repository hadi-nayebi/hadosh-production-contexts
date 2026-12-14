# UPDF-FIX-U09-KEEPOUT (row 11642) — Unit 9 keepout 0/15 -> 15/15, v2 honest 03:47 score

- Keepout: `plans/context/units/unit-09/desc_v1.json` every panel now carries
  non-empty `keepout` content boxes + `balloon_boxes`, measured by new
  `plans/context/units/unit-09/keepouts_v1.py` from lettered `panels_v1`
  images (same content mask as panels_u09.py), balloon_boxes from
  `panels_v1.json` masked out. Boxes/panel [5,5,9,3,7,5,5,5,3,3,3,8,4,3,4];
  verified keepout 15/15, 0 keepout/balloon overlaps, balloons <=2/panel,
  15/15 distinct images. `make_desc_v1.py` reapplies keepouts on regen.
- PDF rebuilt from existing panels only (no render, no render_slot needed):
  `plans/context/units/unit-09/unit-09-storyboard-v2.pdf`, 11 pages,
  sha256 6e0da8b72fba4c5826078a7b0608b20214af89cdd1074d2ee246bf01a42b55fa.
  Cover page viewed: Consolidated 61%, gate FAIL line present, no truncation.
- Builder-check (NOT independent fresh check): `fresh_check_v2.md` — content/
  balloons unchanged from v1 independent 15/15 CONFIRMED; under Hadi
  2026-12-13 03:47 real-3D rules 0/15 CONFIRMED, 15 OFF (flat fans, thin
  neon lines, shaded cones P5/P7, local clusters not 13 lit tubes+cone
  heads). visual_gate with fresh_check_v2 therefore FAILS, cap 79.
- Honest score: `consolidation_v2.json` raw = shown 61.0 (derived from
  weighted items; v1 78.0 was content-only, pre-03:47). Remainder, exact:
  real-3D panel rebuild + independent fresh check + TX-U09-LOCK (11236)
  audio re-time + Noema cross-check. Row measurable "fresh 15/15 / gate
  PASS / times match live audio" is NOT met under 03:47 — not claimed.
- Citegate defects: B083.md 8 bare invented-prefix cites canonicalized to
  real paths (plans/jobs/ctx/6443.md, 6580.md, 6707.md, plans/context/
  CLOCK.md, plans/context/HADI_ARC_20261211-1635.md, plans/context/B*.md
  globs); sibling-only stamps in B083 (13-arrow, code) and B086 (concepts,
  3 copies) given outside sources (HADI_ARC:48, CLOCK:134, HADI_ARC:35).
  Bare-prefix grep on B083/B086 now 0 hits; first jobcommit citegate
  refused B083:312 (r6545.md, arc.md nonexistent) — canonicalized to
  plans/jobs/ctx/6545.md + HADI_ARC file; citegate re-run exit 0.

## STATS
STATS new_items=15 sourced_items=15 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. keepout non-empty 15/15 panels, 0 overlaps with balloon_boxes: src plans/context/units/unit-09/desc_v1.json, plans/context/units/unit-09/panels_v1.json
2. PDF v2 rebuilt 11 pages, gate FAIL capped 79, score raw/shown 61.0, sha256 6e0da8b72fba4c5826078a7b0608b20214af89cdd1074d2ee246bf01a42b55fa: src plans/context/units/unit-09/unit-09-storyboard-v2.pdf, plans/context/units/unit-09/consolidation_v2.json
3. Builder-check not independent, 03:47 0/15 CONFIRMED 15 OFF; v1 content 15/15: src plans/context/units/unit-09/fresh_check_v2.md, plans/context/units/unit-09/fresh_check_v1.md
4. B083/B086 citegate bare-prefix grep 0 hits after canonicalization: src plans/context/B083.md, plans/context/B086.md

## Remainder closed 2026-12-13 19:58 EST (row 11642, dispatcher overflow claim 19:17)
- Real-3D rebuild: `plans/context/units/unit-09/panels_v3.py` code-renders all 15
  panels to Hadi 03:47 rules (lit shaded tubes + cone heads, perspective/depth,
  local arrows bend near origin by seeded equation, 13 arrowheads per local
  space, language directions = thick tube arrows from one shared origin, bead
  strings/threads, calculator = 3D box, paper = bent slab with side faces).
  Engine adapted from unit-08/panels_v2.py. Rendered via tools/render_slot.sh
  (fast lane, chunked). `panels_v3/` + `panels_v3.json`; balloons exact locked
  text, <=2/panel, code-placed clear; tags <=6.
- Independent fresh check `fresh_check_v3.md` rounds 1-5 (different workers,
  artifacts only): 6/15 -> 5/15 -> 13/15 -> P7 CONFIRMED -> P5 CONFIRMED
  (13+13 heads). Final 15/15 CONFIRMED under 03:47.
- Live-audio re-time: `make_desc_v3.py` derives beat windows from the
  compartment mirror (v99) via scene_sequence: unit-09 film 676.003-755.000 s;
  `desc_v3.json` t0/t1 = speech onset/end unit clock + film_t0/film_t1,
  narration asserted byte-exact vs TRANSCRIPT_LOCKED.md. Keepout re-measured
  on panels_v3: 15/15 non-empty, 0 overlaps.
- PDF `unit-09-storyboard-v3.pdf` 11 pages, score raw=shown 91.0
  (consolidation_v3.json), visual_gate PASS (fresh=fresh_check_v3.md),
  sha256 ef30fc147710f4d771e68543d17dcff719e0f6fe7b03a0a76a924ccb0a75d770.
  Cover + all pages viewed (pdftoppm sheet). Left: Noema cross-check, Hadi
  80% stamp then 99%, film layers after stamp, TX-U09-LOCK 11236 identity/ear
  proof on its own row.
- B083/B086 citegate re-run exit 0 (defects already fixed in the 17:25 pass).

## STATS v3
STATS new_items=15 sourced_items=15 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS v3
1. Fresh 15/15 CONFIRMED under 03:47, rounds 1-5 independent: src plans/context/units/unit-09/fresh_check_v3.md
2. PDF v3 11pp score 91.0 visual_gate PASS sha256 ef30fc147710f4d771e68543d17dcff719e0f6fe7b03a0a76a924ccb0a75d770: src plans/context/units/unit-09/unit-09-storyboard-v3.pdf, plans/context/units/unit-09/consolidation_v3.json
3. desc_v3 times = live audio film 676.003-755.000, keepout 15/15 0 overlaps: src plans/context/units/unit-09/desc_v3.json, plans/context/units/unit-09/make_desc_v3.py
4. B083/B086 citegate exit 0: src plans/context/B083.md, plans/context/B086.md
