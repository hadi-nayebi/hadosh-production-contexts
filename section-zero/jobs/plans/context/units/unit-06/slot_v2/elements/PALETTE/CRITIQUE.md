# SLOT-PALETTE-U06 — independent palette critique (row 57535)

producer: dispatcher-worker-57535
reviewer: independent-reviewer-57535
score: 7/10

Scope: palette only, against `refs/refs_sheet.jpg` and the stated goal — low-saturation grey cabinet, chrome long highlights, deep dark smoked glass (no flat blue screen), dark contact shadow, recessed reel bezel. Geometry, labels and composition not scored.

## What works

- Cabinet is genuinely low-saturation grey/silver, in the family of the aged silver cabinet (ref 2) and the chrome/black machine (ref 4), without copying their red/wood/cream colour. The red lever knob is the single saturated accent, as in ref 4, and it carries well.
- No flat blue screen anywhere: upper and lower glass panels are deep near-black smoked, closer to the Bally black glass (ref 1) than to a lit display.
- Chrome trim carries long horizontal highlights along the crown, reel frame and base, echoing ref 4's ribbed chrome bands.
- Contact shadow under the plinth is dark and grounds the machine; the reel window sits behind its frame with interior shadow at the top/left, so the bezel reads recessed rather than printed on.

## Full size (1920) — faults

- Chrome is mostly blown white-to-light-grey gradient with too few dark reflection bands. Real chrome in refs 1 and 4 alternates bright streaks with near-black reflections; here the front pillars, crown edge and reel frame read as white outline/foil rather than polished metal, and the flat light-grey top panel looks slightly plastic.
- The right side of the cabinet falls to near-black, so the "grey cabinet" reads grey only on the front; the side merges with the background and is separated mainly by its chrome edge.
- Glass gradient is a hard diagonal split (upper panel: grey wedge against black) — a CG gradient tell. The lower panel is an almost pure black void with no smoked depth or faint reflected edge, flatter than the Bally glass in ref 1.
- Reel drums are washed mid-grey; palette-wise they sit between the cream reels of ref 4 and the dark window, so they read a little matte/foggy behind the glass rather than deliberately dark.

## 390px — faults

- Silhouette, silver/black banding and the red knob survive clearly; chrome highlights remain as legible white lines and the two smoked panels read as dark blocks. Good.
- But the dark side, lower glass and contact shadow merge into one black mass against the background — the base edge is the only separation. The top panel becomes a blown white slab, and the reel window greys out so its recess is barely perceptible at phone size.

## Named fix (required, score < 8)

`PALETTE-FIX-chrome-dark-bands-side-lift`: (1) put dark reflection bands into the chrome — alternate near-black streaks between the long highlights on crown, pillars and reel frame, and pull the top panel down from near-white to mid light-grey; (2) lift the cabinet's right side one value step to a visible dark grey so it separates from the background at 390px; (3) replace the hard diagonal glass split with a softer vertical smoked gradient plus a faint edge reflection, keeping both panels deep dark and blue-free. Keep the red knob as the only saturated accent and the contact shadow dark.
