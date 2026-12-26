# W25 / U6-25 — "both" accent on the stay-aboard pair (done)
- Glows the cruise-ship arrow and the houseboat arrow together on "both" (F1247): 0@1241, full 1247, hold to 1253, gone 1261. Same Units 1-5 mechanism (u6lib.add_glow, amber, peak 0.60).
- The liner has no arrow of its own: the "cruise ship" label's pointer lands on the runabout arrow, so that arrow is the cruise ship's. 8 objects: Shaft/Head/Pin/Nucleus for runabout and houseboat. The third teal arrow (yacht) stays as is.
- What the viewer sees: the two teal arrows pointing to "staying aboard" flash a pale warm yellow-green for half a second on "both", then return to teal.
- Contrast at peak 13.4:1 vs the dark background (rest 8.9:1); brighter than rest. Obvious at 640 px (proof_sheet_640.png).
- Amber kept: on teal it brightens cleanly. Warm-white brightening was tried and looked greyer, so rejected.
- RGB only: alpha, scale and motion untouched (runabout's existing alpha breathing rides underneath); every other object's curves identical. Render F1242-1260.
