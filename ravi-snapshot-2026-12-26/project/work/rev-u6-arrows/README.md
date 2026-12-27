# REV-U6-ARROWS — right way (Dec 26, 2026)

Verdict: **right way**. No MUST-FIX. Critical list covered on the real spec/kit:
28 tip arrows (fleet 13 + house 12 + house mean + mean + step original),
shaft_d rationale, verify_looks grid-only fix, dryrun C1.

Evidence (rerun under `render-slot/cpulock --job REV-U6-ARROWS`, from PROJ):
- `python3 work/u6-arrows/probe.py` -> probe-rerun.log PROBE PASS (28 planned,
  house 13 earliest drawn 1892, anim_problems 0, colour owners complete,
  house alpha 0 before GEN 1892, known-bads refused by name).
- `python3 kit/test_arrow_layer.py` -> test-rerun.log PASS 178/178, incl.
  grid-only verify_looks pass and built-but-unplanned refused by name.
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` ->
  dryrun-rerun.log: L2c_arrows ok, L6c_grid ok; only failures
  L4_anim/L4b_hide/L6e_facing on Average glint / Common origin (props
  library 136 vs 243, owner U6-PROPS-LIB-2 running; not arrows).
- `python3 work/rev-u6-arrows/probe.py` -> probe.log (independent):
  tip tracks + drawn_runs verbatim vs pending (scalar -> one CONSTANT key is
  the only transform), axis_dashes verbatim vs u6-axis-dash-fill, hub_spans
  all [[1,2323,Hub | local]], material Glass • object emission both roles,
  224 colour rows = 56 owners x 4 (tip head mesh is Head | id, so colour
  binds), house max alpha pre-1892 = 0.0, fleet/mean/step alpha fades to
  ~0.011 at drawn end (no pop), house alpha 0.011 at 1892 rising (MF3).
  anim-before other-owner identity not re-assertable: sibling merges landed
  after it (channels non-arrow 665 -> 1406); builder script by construction
  filters only the 56 arrow owners before appending.

shaft_d judged: kit head_len = 8.5*shaft_d set to v5g evaluated head length
(median head z-column, alpha>0.5). v5g head is already the x2 upgrade with
stable overlap factor baked per arrow, so kit head = v5g head size and
overlap shrink is constant per arrow (no per-frame flicker, standards
overlap rule); round shaft thickened from sub-pixel v5g rod to standard
proportion. At f1 camera (35mm/36mm, W1280) fleet shaft 1.97-4.90 px and
head base 13.4-33.3 px (probe.log): floors met for fleet, two size classes
are the baked overlap shrink (canoe/galleon/longship ~13.4 px base).
World-constant shaft, no distance driver: named gap, owner U6-ARROW-EXTRAS
(shaft screen-floor driver in its task). Exits per asset as v5g alpha fades;
house-mean alpha 1.0 at drawn end 2250 = shrink exit not in kit tip rig,
named gap owner U6-ARROW-EXTRAS. Arcs/pins/caps/mean-edge named gaps with
live owners U6-ARCS / U6-ARROW-EXTRAS. GEN names Shaft | id / Head | id
match v5g names, so no intended-difference name entries are owed; geometry
compare is GEN/compare judgement as builder stated.

verify_looks fix judged: empty/empty (grid-only) passes, planned-with-empty
made fails empty-evidence, built-but-unplanned fails by name (kit tests +
probe). Unseen plant: case-variant built id 'Canoe' against empty plan ->
'Canoe: built but not planned' (probe.log). Census plan-vs-spec id
symmetric difference count_outside 0.

ARCHIVE (dispositions in ops/review-archive.jsonl):
- mean arrow below screen floors at f1 (shaft 1.25 px, head base 8.5 px)
  and 3 fleet head bases over the ~30 px ceiling (30.8-33.3 px): preserved
  v5g sizes by design; shaft floor already owned, head floor/ceiling
  judgement routed to U6-ARROW-EXTRAS.
- verify_looks plan['arrows']=None raises TypeError, not refused by name;
  sole consumer plan_layer always supplies a list, no live input. Dropped.
- builder probe head-cap assert is tautological (head_len == 8.5*shaft_d
  branch always true); kit standard_head caps at 35% in plan, so no film
  risk. Dropped.
