# ESC-RENDER-U12-A-2210 producer report (row 30512, 2026-12-13 23:42 EST)
STATS: new_items=6 sourced_items=6 gaps_closed=0 json_writes=0
CLAIMS:
1. Chunk A rendered on Ravi VM one panel per Blender call through tools/render_slot.sh, order P13/P2/P4/P11/P12/P17 (P13 and P11/P12 re-rendered once after visual check). Raw 1280x720 PNGs + proj.json in plans/context/units/unit-12/v3work/render/, sha256 list in v3work/RENDER_A.md. Source v3work/scene_u12_v3.py + shots_u12_v3.json (v2 + defect fixes only).
2. Fixes visually checked on renders: P13 amber vault door (disc/rim/spokes/hub/pediment) with one amber arc per earlier word terminating at spread rim points, arcs nested uncrossed, no gold/blue; P2 She/paid uncrossed; P4 underline clear below tips; P11/P12 sentence row inside window box; P17 threads/cone heads fully in frame.
3. Not done here: labels/balloons assembly, fresh-check 17/17, visual_gate, v3 PDF — row 21888 noema-forward on this land. P13 door reads wheel-like at raw size; panel-size fresh-check is the acceptance.
consumer-check: sha256sum plans/context/units/unit-12/v3work/render/p{13,02,04,11,12,17}.png
  p13 8941f80c5560b13e0f670fbff85bc6829d13319b7bcd0a2bb76d17b83951914d
  p02 70fd4135639cad83518b16a6f6936ea83a3b0352ad7e398d233845e3be8015b6
  p04 757be6dfab0aba4777f8adf9b10be00f08548b49df52897a866490148ccbbb5a
  p11 a71ed26d630de4fce5dda52715f26c84e5a5fe47cdd2f59fbcd3eca3f8faba42
  p12 189f319b404ebfd2a241f79fb14e7712f733ccf8140c158e01e186efea2c3aa9
  p17 4d015ecdbbe6d840c44762790311a2a1669a96f83e9a54fdcd73224d9ed7ec08
