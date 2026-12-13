# Unit 3 panels_v2b: fresh independent recheck (2026-12-12 ~23:30 EST)
Method: each panels_v2b/<id>.jpg compared with groundtruth/v1/<id>.jpg. Checks used: full-panel diff maps (all 33), frame|panel tray side-by-sides (all 33), zoom crops (leaf/key cards, slider, grid, galleon shadows, runabouts, tags, inset, rim, p31 cards), and numeric checks (blurred off-tray diff, luminance percentiles, dark-pixel share). 13 composites viewed. Scratch: ~/workspace/scratch/u03v2/recheck/. Comic ink and flat shading on objects were not counted as faults.

Fixed since fresh_check_v2: the book double edge and the ink strokes in the wood are gone everywhere. Off-tray pixels for p03–p31 match the frame (blurred diff max 4–6/255, except the p24/p25 inset at max 26, which looks the same, and the p31 cards). Also fixed: p02 key colour, p03 axis weight (line luminance 119 vs 113 in the frame), white sticker on the p05/p06 galleon, p17 rings, leaders and bottom dashed guide, p18 faded arrows, p22/p23 band colour (now light olive), p24/p25 inset border, p31 wood grain.

p01: OFF — the oak leaf on the left card is dark teal-green with white veins, while the frame's leaf is light sage green (off-tray card, should come from the frame); the slider's tick marks and slot frames are black ink (dark-pixel share in the slider band is 5.6% vs 1.6% in the frame) (look)
p02: OFF — the same dark teal leaf with white veins on the left card; slider ticks and slot frames are black ink (4.0% vs 1.6%). The key is now gold-brown and correct (look)
p03: CONFIRMED
p04: OFF — tray grid lines on the right half (around the galleon and "Size") are darker and crisper teal than the frame's faint grey-green lines (3rd-percentile luminance 110 vs 143 at x700–800, y300–380) (look)
p05: CONFIRMED
p06: OFF — the right quadrant's grid lines (x≈850–1180, y≈300–520, around the dashed drop line and "Size") are drawn darker and crisper teal than the frame's soft lines (112 vs 141) (look)
p07: CONFIRMED
p08: CONFIRMED
p09a: OFF — the runabout (centre-left, x≈620–760, y≈420–470) has heavy black outlines and an invented dark figure or seat inside the hull, where the frame shows a plain pale cream boat (dark pixels 5.5% vs 1.4%) (look)
p09: CONFIRMED
p10a: OFF — the galleon's shadow (top right, x≈910–1030, y≈300–335) is a hard-edged flat blue-grey oval, while the frame has a soft diffuse grey shadow; the runabout (left, x≈340–460, y≈475–520) has black outlines and an invented dark interior (look)
p10: OFF — the runabout (left, x≈340–460, y≈475–520) has black outlines and an invented dark interior (dark pixels 6.3% vs 1.7%) (look)
p11: OFF — the galleon's shadow (top right) is a flat, hard-edged grey oval instead of the frame's soft shadow (look)
p12: OFF — the runabout (left) has black outlines and an invented dark interior (7.6% vs 1.7%) (look)
p13: OFF — the runabout (left) has black outlines and an invented dark interior (5.2% vs 1.7%) (look)
p14: OFF — the galleon's shadow is a wide, hard-edged light oval with a visible rim instead of the frame's soft dark blur (top right, under the hull); the runabout (left) has black outlines and an invented dark interior (8.2% vs 1.7%) (look)
p15: OFF — the galleon's shadow is drawn as a hard oval ring outline (top right, under the hull); the runabout (left) has black outlines and an invented dark interior (7.8% vs 1.7%) (look)
p16: OFF — the runabout (left) has black outlines and an invented dark interior (7.5% vs 1.7%) (look)
p17: OFF — the galleon's shadow is patchy and lighter than the frame's soft shadow (top right); the runabout (left) has black outlines and an invented dark interior (5.1% vs 1.7%). Rings, dotted leaders and the bottom dashed guide are now present (look)
p18: CONFIRMED
p19: OFF — the galleon's shadow is a dark, hard-edged brownish oval instead of the frame's soft grey (top right); the runabout (left) has black outlines and an invented dark interior (6.6% vs 1.7%) (look)
p20: CONFIRMED
p21: OFF — the "kayak" tag (left, x≈350–460, y≈360–410) is greyed and faded in the panel (text 2nd-percentile luminance 64 vs 32), while the frame shows it at full strength like the other tags (content)
p22: OFF — the "houseboat" tag (bottom centre, x≈750–905, y≈570–615) is greyed: lighter text (64 vs 31) and a duller fill (203 vs 219), while the frame shows it at full strength. The canoe→hovercraft band is now the right light olive (content)
p23: OFF — the same greyed "houseboat" tag as p22 (text 64 vs 31, fill 203 vs 219) (content)
p24: CONFIRMED
p25: CONFIRMED
p26: CONFIRMED
p27: CONFIRMED
p28: CONFIRMED
p29: CONFIRMED
p30: CONFIRMED (the "speedboat" tag text reads a little lighter than in p28 (59 vs 14) under the intended warm shimmer, which was not flagged)
p31: OFF — the key card at the left edge (x≈60–190, y≈440–560) is redrawn as a thin line-art key with an invented black double vertical stroke at the card spine, while the frame shows the photographic gold key card; this area should come from the frame (look)

CONFIRMED 14 / OFF 19
(Fault groups: the runabout's invented dark interior in 10 panels (p09a, p10a, p10, p12–p17, p19); hard galleon shadows in p10a, p11, p14, p15, p17, p19; darker grid lines in p04 and p06; the leaf and slider in p01 and p02; greyed tags in p21, p22, p23; the p31 key card. No content faults remain from fresh_check_v2: p17 and p18 are fixed. The new content faults are the greyed tags in p21–p23.)
