"""Taste calls: recommended option applied now, question for Hadi kept full-context."""
def ev(a): return "work/" + a + "/README.md"

TASTE = [
 dict(id="RS-1-DOF", chunk="C1", scope="unit-wide", taste=True,
  source="U4-RENDER-SETTINGS-AUDIT (1) + U4-CAMERA-DATA-AUDIT (3) + U4-01",
  finding="Camera depth of field on, aperture animated (5 keys f1-1893, f-stop 0.64-64), focus 4.0-6.1 m; locked Units 1-3 have it off.",
  decision="Recommended and applied: depth of field OFF, aperture/focus keys dropped (matches locked Units 1-3 and the render contract). Hadi may reverse after watching.",
  apply="camera.json data dof False; no dof.* channels in anim.json.",
  evidence=ev("u4-render-settings-audit")+" ; "+ev("u4-camera-data-audit"),
  question=("Unit 4, from the very start (0:00) to about 0:03, while I say \"We need a third number, pointing straight up from the tray.\" "
   "On screen the camera swings down from the top view of the tray to a low view across it. In the old Unit 4 the focus also pulled during this swing, "
   "so the far workshop and some boats went soft and then sharpened, and the focus kept shifting a little through the unit. "
   "Option A: no focus blur at all, everything sharp the whole time, exactly like Units 1 to 3. "
   "Option B: keep the focus pull, a soft background that sharpens as the camera settles. "
   "I recommend A: Units 1 to 3 are all sharp, so the film looks the same throughout, and blur would hide the small labels on a phone. The draft is built with A.")),
 dict(id="U4-02", chunk="C1", scope="unit-wide", taste=True, already_answered=True,
  source="U4-02 (old inventory) + U4-LABEL-STANDARD-AUDIT",
  finding="Old inventory asked label style (capital Oswald plaques vs lowercase Lora; 16 vs 24 px).",
  decision="Recommended and applied: the approved style B label standard (Hadi Dec 23, 16:30): axis names CAPITALS 16 px in the axis colour, boat names lowercase ~20 px dark ink, readouts >= 24 px. Already answered by Hadi; do not send unless he reopens it.",
  apply="Kit labels.py style B (LB-1..5).",
  evidence=ev("u4-label-standard-audit"),
  question=("Unit 4, whole unit. The boat name tags and axis names follow the label style you approved on December 23: axis names in capitals at 16 pixels in the axis colour, "
   "boat names in lowercase at about 20 pixels in dark ink, number readouts at 24 pixels or more. The old Unit 4 used capital Oswald plaques for boat names. "
   "Option A: the approved style, the same as Units 1 to 3. Option B: the old capital plaques for this unit only. I recommend A, one style for the whole film. The draft uses A.")),
 dict(id="U4-47", chunk="C3", taste=True,
  source="U4-PAUSE-RETIME-AUDIT-2 (B047 intra-take) + U4-47",
  finding="Inside the B047 take, after the rhetorical question, silence is 1.62 s (the retime split the take in its own silence, +28 frames; original 0.66 s).",
  decision="Recommended and applied: keep about 1.6 s (researched pause after a rhetorical question).",
  apply="No edit: this ~1.6 s pause (the +28 f split, numbered f1685 on the old 1908 basis) already exists in the 1962 basis (u4-v2-voice.wav and the v3 dump; gap starts f1673 on the 1962 basis). It is NOT in the GEN edit list, which holds only new 1962-basis edits [[119,-9],[1290,-3]] (PA-1, PA-3); after those it sits at ~f1661.",
  evidence="work/u4-pause-retime-audit-2/README.md + pauses.csv row 21",
  question=("Unit 4, about 55 seconds in. I say \"Where could its arrow go?\", then silence, then \"There's no direction left in this room that's perpendicular to all three.\" "
   "On screen the bracket SIZE, HISTORY, SPEED, question mark sits in the middle of the workshop. Both sentences come from one recorded take; originally the gap between them was two thirds of a second. "
   "Option A: a pause of about 1.6 seconds, the researched length after a rhetorical question, made by opening the gap in the take's own silence, no words cut. "
   "Option B: the original two-thirds of a second, one unbroken take. I recommend A: it gives the viewer a moment to try to answer, as the question asks. The draft uses A.")),
 dict(id="CC-3-B", chunk="C3", taste=True,
  source="U4-CARD-CLEARANCE-AUDIT (3) + U4-CAMERA-FRAMING-AUDIT (3) + U4-EXIT-AUDIT-2 (5) + U4-TEXT-CARD-ORIENTATION-AUDIT (1) + U4-G11-PUSH",
  finding="End camera rush f1843-1962: 36 card fly-overs (34 in f1881-1919), boat labels turn edge-on f1894-1919 then pass behind the camera, readouts/indicators pop out.",
  decision="Recommended and applied: name cards, readouts and indicators shrink away (the same shrink as nearby cards) before the rush starts, finishing in the B047->B048 pause; boat shapes and the workshop stay and the camera flies past them (exit by camera, declared).",
  apply="kit/exits.py shrink for card/readout/indicator families ending before the rush start; intended-differences.json 'exit by camera' for boat shapes and set.",
  evidence=ev("u4-card-clearance-audit")+" + pairs.csv",
  question=("Unit 4, the last few seconds, about 1:01 to 1:05, while I say \"Let's step inside the computer and look at our map another way.\" "
   "On screen the camera rushes forward across the tray toward the computer. In the old version the boat name cards stayed up, so for about one second the camera flew through them: "
   "cards slid over each other, turned edge-on and passed behind the lens. "
   "Option A: the name cards and number readouts shrink away just before the rush, the same way cards leave elsewhere, so the camera moves over clean boats and tray. "
   "Option B: keep the cards up and let the camera fly through them. I recommend A: nothing on screen is crossing or flipping, and the map is left behind as we go inside the computer. The draft uses A.")),
]
