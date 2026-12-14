# Unit 12 v3 render chunk A — row 30512 ESC-RENDER-U12-A-2210

Rendered 2026-12-13 23:29–23:42 EST on Ravi VM, one panel per Blender call through
`tools/render_slot.sh` (order P13, P2, P4, P11, P12, P17; P13 and P11/P12 re-rendered
once after visual check). Source: `v3work/scene_u12_v3.py` + `shots_u12_v3.json`
(from v2work, defect fixes only). Raw renders 1280x720, no labels/balloons yet —
panel assembly, fresh-check 17/17, visual_gate and v3 PDF are row 21888
(noema-forward) on this land.

## PNGs (sha256)

- `render/p13.png` 974797B sha256 8941f80c5560b13e0f670fbff85bc6829d13319b7bcd0a2bb76d17b83951914d
- `render/p02.png` 911636B sha256 70fd4135639cad83518b16a6f6936ea83a3b0352ad7e398d233845e3be8015b6
- `render/p04.png` 903419B sha256 757be6dfab0aba4777f8adf9b10be00f08548b49df52897a866490148ccbbb5a
- `render/p11.png` 946224B sha256 a71ed26d630de4fce5dda52715f26c84e5a5fe47cdd2f59fbcd3eca3f8faba42
- `render/p12.png` 1101543B sha256 189f319b404ebfd2a241f79fb14e7712f733ccf8140c158e01e186efea2c3aa9
- `render/p17.png` 932178B sha256 4d015ecdbbe6d840c44762790311a2a1669a96f83e9a54fdcd73224d9ed7ec08

Each PNG has its `render/pNN.proj.json` beside it (label projection points;
P13 also carries `vault` + `vault_rim0..4`).

## Defect fixes in this chunk (vs v2, visually checked on the renders)

- P13 B101.2: gold dashed bundle replaced by one oversized amber vault door
  (real 3D disc + rim torus + spokes + hub, pediment columns/beam) behind/right
  of bank; one amber arc per earlier word, thickness = amount lent, each arc
  terminates at its own point spread up the door's left rim, arcs nest without
  crossing. No blue high arcs, no gold. Honest note: at raw-render size the door
  reads wheel-like; fresh-check at panel size (21888) is the acceptance.
- P2 B099.1: She/paid arrows uncrossed (turn overrides toward vertical, separate
  lanes; same fix applied to P4's dim second sentence).
- P4 B099.3: context underline lowered (0.16k → 0.215k below the label row);
  clear visible gap below every arrow tip.
- P11/P12 B101.1: river sentence row raised inside the context window
  (v 0.22 → 0.33); labels and arrow tips now inside the box, P12 reach threads
  converge inside the bottom edge. Balloon placement remains assembly (21888).
- P17 B102.3: to-blank threads pulled in frame (end ring 0.075 → 0.042,
  sagging mids below the row instead of pushed out right); all cone heads and
  thread segments inside the frame.

## Reproduce

`v3work/run_render_v3.sh [13 2 4 11 12 17]` — one render_slot call per panel.
Check: `sha256sum v3work/render/p{13,02,04,11,12,17}.png` matches the list above.
