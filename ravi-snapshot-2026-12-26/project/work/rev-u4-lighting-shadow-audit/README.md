# REV-U4-LIGHTING-SHADOW-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Evidence beside this file: `census.py`/`census.log`,
`spot.log`, known-bad/run re-run logs from a scratch copy of the
builder's audit.py (diff-empty vs builder logs and emissive.csv).

## Critical list covered

- Known-bad re-run diff-empty: second light FAIL-SECOND-LIGHT, no
  light, animated energy/colour/rotation, shadow off, point type,
  hidden, data anim, energy drift, NaN NONFINITE, all through
  classify()+judge() together; lowercase `window wash` near-miss
  named, `Glowworm` other named. Locked Unit 3 GEN reference
  through same code: keys 1582, lights 1, PASS, energy
  2.8700..2.8700, matrix_spread 0.
- Live re-run diff-empty (log + emissive.csv): census keys 1516 =
  judged 44 (light 1 + emissive 43) + near-miss 98 + other 1374,
  difference 0, named unjudged 1472; one sun Window wash SUN on
  contract constant every frame, shadow True, rot
  0.6879/0/-1.1325, matrix_spread 0, no anim/constraints/hide, lib
  local; emissive drawn>0 19, drawn0 24; inventory 1376 shadow_vis
  true 924 false 452; common names vs Unit 3 source 999, shadow
  diffs 77 (75 annotation off + Fleet Houseboat/Speedboat cast
  nothing; Leader thread carrack/houseboat cast); world Atelier
  black nodeless unanimated, exposure 0 gamma 1; materials 224
  emission-node 224.
- Spot re-derived from raw inventory (census.log): shadow true 924
  false 452; Fleet pair u3 True → u4 False; Leader thread pair
  u3 False → u4 True; common 999 diffs 77. Duplicate inventory
  names 0 in both units (dict-by-name collapse impossible live);
  inventory LIGHT objects exactly ['Window wash'] both units, so
  no LIGHT data hides outside the dump-key census.
- Decisions (1)–(4) verified in U4-GEN-INPUTS task text; its
  depends_on includes U4-LIGHTING-SHADOW-AUDIT.
- Unseen-spelling census (census.log): synonym tokens
  (bulb/lantern/candle/flame/torch/neon/filament/phosphor/…)
  count_outside 46 in other = Filament boat threads 26 + B048
  Phosphor pair 2 + Oiled floorboard 18 (`led` suffix false hit).
  Filament drawn annotation (shadow False, Map line material) and
  Phosphor CRT (drawn f1865–1949, shadow False) are covered by the
  shadow-grammar and material decisions, not missed light sources
  (spot.log). Plants `Lantern | porch`, `Bulb | glass`,
  `Candle | desk`, `Spot | key` classify other named-unjudged;
  `Floodlight` near-miss named; extra LIGHT keys `Sun.001`,
  `AREA | wash` classify light (set judge refuses >1).

## Archive (3 rows, lesson folded into worker_research)

1. judge_light nonfinite list omits matrix_spread: NaN spread
   plant PASS (inf flagged); string energy raises TypeError
   unnamed. Live spread 0.000000, channels float; no consumer
   reads a NaN-spread PASS.
2. Emissive synonym names (lantern/bulb/candle/spot) land other
   named-unjudged, not near-miss; live outside set is
   Filament/Phosphor annotation+CRT already decided elsewhere,
   and LIGHT-type census is authoritative for real lights.
3. Reference light_record defaults shadow/type/hide/anim clean
   when no inventory object is passed (Unit 3 GEN reference
   shadow/type assumed, energy/colour/rotation/matrix measured;
   spot check: Unit 3 source Window wash shadow True), and
   "animated-emission 81" counts emission-node materials with any
   node anim (paths Body/Bounce/Glow printed); consumer decisions
   unchanged.

Named limits accepted on builder evidence: sun angle not in dump
(proved via linked set), static emission strengths, light linking
beyond collection exclusion, rendered shadow pixels; shadow-diff
reference is Unit 3 source inventory.
