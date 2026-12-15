# GATE-PROSE-GEOMETRY-1827 (row 57702) producer report — 2026-12-14 19:18 EST

STATS: validate_visual_compartments.py --test exit 0, 63/63 planted refused (was 62), good geometry-field case PASSED; real plans/context/compartments/unit-*.json 0 geometry-claim errors; json_writes 0.

CLAIMS:
- Numeric geometry claim in why prose (box [x,y,w,h] / (NNN,NNN) / named edge+number) with no geometry/box/rect/position/pos/coords/xy/frame field is now an ERROR (37917 bracket case planted, refused).
- Same why + geometry {"box":[196,546,354,46]} passes; narrow pattern does not fire on existing whys (keeper box, left edge outside tray, readout [6, 2]).
