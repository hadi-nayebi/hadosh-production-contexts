# FAMILY_LAYERS — open job families by North Star layer (row 22910 NS-FAMILY-LAYER, 2026-12-13 17:52 EST)

Source: plans/hq/NORTH_STAR.md (Hadi 2026-12-13 17:09) + plans/context/reports/NORTHSTAR-GAP.md.
Open = status in pending, claimed, running, parked, waiting, waiting-context, done-unreviewed (parked held rows included, named apart from claimable).
Coverage: 64/64 open families, 752 open rows (38 families at mint 17:17 counted a narrower set; recount at write governs, L-588).
Mapping code: plans/context/lane_queue.py FAMILY_LAYER + layer_of() fallback; `lane_queue.py --stats` prints per-layer counts; `--test` plants pdf/json-background/process/json-animation.

| Family | Layer | Open rows |
|---|---|---:|
| LAYER-pulses | json-animation | 66 |
| LAYER-camera | json-animation | 65 |
| LAYER-assets | json-elements | 61 |
| LAYER-pace | json-animation | 44 |
| HAND | context | 37 |
| ATOM | json-elements | 36 |
| L | context | 34 |
| LAYER-space | json-background | 26 |
| AUD | json-audio | 23 |
| CLK | json-audio | 23 |
| GAPCLOSE | context | 20 |
| PLAN-ATOM-space | json-elements | 20 |
| FIX | process | 18 |
| GAP | context | 17 |
| ASSET | json-elements | 16 |
| P | context | 16 |
| UPDF-VERIFY | pdf | 15 |
| AUDIO | json-audio | 14 |
| LAYER | json-elements | 14 |
| W | context | 14 |
| UPDF | pdf | 13 |
| TOOLS | engine | 12 |
| H | context | 11 |
| LAYER-BG | json-background | 11 |
| PLAN-ATOM-camera | json-animation | 9 |
| PLAN-ATOM-text | json-elements | 9 |
| TX | transcript | 9 |
| C | context | 8 |
| EXEC-ATOM | json-elements | 8 |
| RECIPE-style | context | 7 |
| STYLE | context | 7 |
| UPDF-APPLY | json-elements | 7 |
| OBSERVE | scrutiny | 6 |
| RES | context | 6 |
| REVIEW | scrutiny | 5 |
| UALT | pdf | 4 |
| CONVERGE | conversation | 3 |
| SKEL | json-audio | 3 |
| UPDF-MATCH | pdf | 3 |
| (none) | json-elements | 2 |
| BUILD | json-elements | 2 |
| CPT | context | 2 |
| CTXREV | context | 2 |
| MANIFESTO | process | 2 |
| UPDF-COMIC | pdf | 2 |
| VERIFY | scrutiny | 2 |
| AUD-STEM | json-audio | 1 |
| CODE | engine | 1 |
| CTX | context | 1 |
| DASH | process | 1 |
| DATA | context | 1 |
| DOC | context | 1 |
| EXEC | json-elements | 1 |
| GATE | process | 1 |
| JSON | engine | 1 |
| JSONC | engine | 1 |
| PLAN-ATOM-pulse | json-animation | 1 |
| REF | context | 1 |
| TEAMWORK | process | 1 |
| TLDR | process | 1 |
| UPDF-DESC | pdf | 1 |
| UPDF-FRAMES | pdf | 1 |
| UPDF-PANELS | pdf | 1 |
| VERIFY-ATOM | scrutiny | 1 |

## Per-layer open rows

- layer: conversation 3
- layer: context 185
- layer: transcript 9
- layer: pdf 40
- layer: json-audio 64
- layer: json-background 37
- layer: json-elements 176
- layer: json-animation 185
- layer: render 0
- layer: engine 15
- layer: scrutiny 14
- layer: process 24

## Retire candidates (process-only: no film layer artifact)

- DASH (1 open): dashboard reporting; engine work belongs in TOOLS
- FIX (18 open): generic fix bucket; re-mint under the layer it fixes, then retire
- GATE (1 open): gate rows are process; keep the row, retire the family into the gated layer
- MANIFESTO (2 open): reporting cadence, not a film artifact; keep only as cron, not job family
- TEAMWORK (1 open): handoff/process lane; rows should name the layer they unblock
- TLDR (1 open): reporting cadence; same

Legacy single-letter context families (W/C/P/H/L/RES/CPT/HAND) map to context but should not be minted again: new context rows use GAP/REF/CTXREV so the layer is readable from the family.
