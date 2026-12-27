W1 label test (Unit 3, original frames 300, 1100, 2700, 3730). Left = now (~16 px caps), right = all tags, vessel words, "smaller", [6, 2] scaled x1.5 (~24 px caps), same anchors.
- Single tags (GALLEON, RUNABOUT, YACHT, RECENT, SIZE): 24 px reads much better on a phone and fits.
- Crowded vessel map (2700, 3730): at 24 px labels collide - EARLIER hidden behind LONGSHIP/TRIREME, CARRACK clipped, HOUSEBOAT/SPEEDBOAT/HOVERCRAFT overlap, [6, 2] sits on RECENT.
- So 24 px needs a re-layout of the seven-word map (or ~20 px there); a plain scale-up is not shippable as is.
