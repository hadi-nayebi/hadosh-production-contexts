# CTX-L-B037 report  start=12:04:41 end=12:06:26  (L = live sync of ## STABLE in B037.md; no JSON/branch write)
Added: 14 STABLE items from live muse/section-zero-polish b036-040.json (blob d36ccde9): clock (node = film−2.1333), fixed camera pose, static set prims 0–26, gone-before items, flat grid 28–48, houseboat 63 on tray, speedboat 64 on tray, chip c620 [6,2,0], speed-axis growth 258.600→260.200, SPEED label 260.000→260.300, voice-b037, no pulses, grade, not-in-live list, open question on B035 word-map draw order.
playbook defects: 1) L pass has no rule for the node-vs-film clock — should say: derive offset from camera/voice keys and state it; 2) no instruction to compute screen-pixel positions (needs player frame) — L pass should either render 3 frames or list it as gap.
STATS new_items=14 sourced_items=14 duplicates=0 playbook_defects=2 json_writes=0
CLAIMS:
1. In live B037 the camera is fixed: last camera key at node 253.3697 (= film 255.503), eye [19.3118,−16.32233,4.28158]. src: live b036-040.json spaces.b036.camera.tracks.eye last key
2. Speed axis prim 61 fades in node 256.4667→256.7667 and its top axTop rises z0.13→2.76315 over node 256.4667→258.0667 (film 258.600→260.200). src: live b036-040.json nodes.film[0].prims[61], spaces.b036.points.axTop
3. SPEED label prim 62 (b036-lblSpeed) fades in node 257.8667→258.1667 (film 260.000→260.300). src: prims[62].tracks.opacity
4. Chip prim 67 chip-c620 ([6,2,0]) is visible node 253.7997–265.1819 (film 255.933–267.315), covering all of B037. src: prims[67].tracks.opacity
5. voice-b037 = ravi-b037, film 258.372425–264.005175, gain 0.891, hadi take null. src: live b036-040.json audio_runs.audio-8[voice-b037]
