---
id: JOB-chips-b031-035
row: ?
beat: B031-B035
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: ?
start: "?"
end: "?"
branch: ?
---

# JOB chips B031–B035 — re-typeset cap≥34 + re-spaced layout

Context: JOB-labels-b021-035.md (chips cap ~20, ×1.7 centre-scale overlaps + destroys size×history), JOB-CONTEXT-ChatGPT-established.md. Local integrated only; no GitHub/HQ. Standards: cap ≥34 @1280×720, contrast ≥4.5 (≥7 target), no overlaps, position=meaning (x=size→, y=history: top longer / bottom more-recent).

## OBSERVE
12 chips (+houseboat-teal, speedboat-amber), boxes h39–42, NotoSans 28px, cap ~20. Semantic point = original chip centre (ray endpoint). Axis-label obstacles: Longer-history [298,254–565,305], More-recent [222,568–620,618], Size right ~[1070,440].

## PLAN
Re-typeset at NotoSans-Regular 48px → cap = 0.708×48 = **34.0px**; chip h68, w=text+34. Re-space by constrained optimisation (min displacement, ≥10px gaps, axis obstacles, rank-preservation soft), then **dashed leader from every chip to its exact original semantic point** so size×history meaning is preserved exactly even where chip offset. Pulsed chips (kayak/canoe/houseboat/speedboat) checked at ×1.10 scale.

## EXECUTE (done, local integrated)
- 14 assets (12 + teal/amber) stoneware plaque, ink (34,24,13) on cream (248,239,216) ≈15:1; teal ink on (205,232,220), amber ink on (246,224,190), both >7:1 calc. 3× supersampled WebP lossless.
- `integrated/chips-b031-035/assets/opening/muse/final/chip-*.webp` (mirror of root src paths); root asset sha256+notes updated in integrated root.
- `integrated/section-zero/b031-035.json`: chip boxes replaced, word-leaders replaced with 12 leaders chip-edge→semantic point (times = chip times). JSON re-parsed OK.
- Proof: `integrated/chips-b031-035/layout-proof-1280x720.png` (red dot = semantic point, red box = axis label), `layout.json` (all 66 pair overlap values + sha256).

| chip | semantic point | new box [x,y,w,h] | centre offset |
|---|---|---|---|
| galleon | [967, 330] | [913.4, 294.8, 202, 68] | 47,-1 |
| yacht | [1000, 536] | [909.6, 490.4, 156, 68] | -12,-12 |
| runabout | [404, 538] | [271.2, 491.5, 246, 68] | -10,-13 |
| kayak | [397.5, 382] | [281.1, 341.7, 164, 68] | -34,-6 |
| canoe | [540, 376] | [475.0, 356.4, 170, 68] | 20,14 |
| coracle | [365.5, 332] | [243.3, 182.2, 195, 68] | -25,-116 |
| longship | [627.5, 311.5] | [577.2, 256.2, 230, 68] | 65,-21 |
| trireme | [770.5, 316] | [659.6, 328.2, 202, 68] | -10,46 |
| carrack | [854.5, 278] | [772.4, 180.7, 199, 68] | 17,-63 |
| houseboat | [827, 592.5] | [625.9, 571.2, 276, 68] | -63,13 |
| hovercraft | [1010, 582] | [930.0, 572.9, 265, 68] | 52,25 |
| speedboat | [638, 550] | [537.8, 491.9, 273, 68] | 36,-24 |

## VERIFY
- Cap 34.0 ≥34 PASS (font-metric; in-player measure still owed).
- Overlaps: **0/66 pairs**, including ×1.10 pulse scale and axis-label obstacles (layout.json). In-frame all.
- Meaning: leaders land on exact original centres; x/y rank largely preserved (small flips only where original points ≤40px apart, e.g. speedboat/longship x).
- NOT verified: in-player render (rays/capsules/guides vs new boxes, print-photo B033 overlay, phone portrait cap = 34×412/1280 = 10.9px borderline per JOB-labels), tray-background contrast in situ. No film PASS claimed.

## CONDENSE
Cap-34 chips ARE possible without destroying the map — but only with offset+leader design, never centre-scaling. Next: player verify B031–B035 (ray endpoints, capsule/guide collisions, B033 print), then package with ravi-zero.
