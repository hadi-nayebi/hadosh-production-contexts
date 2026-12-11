# CTX-CODE-B044 — report (CODE pass, B044, row 2019)

Job: CTX-CODE-B044 · Beat: B044 · Pass: CODE · Row: 2019
Start 13:59 EST, end 14:00 EST (3-min cap, report first per task).

## Scripts read (assets-intake, all paths relative to it)
- pair/beat41.py (full, 115 lines) — B044 picture recipe (older ChatGPT beat 41)
- pair/checkpoint41.json — narration + purpose + frame_range 8078–8333 (255 frames)
- pair/visual41.json — window_light_seconds [2.37, 2.82], match_dissolve [4.72, 5.44], glass_camera_settles 7.02
- pair/notes.py — review-sheet builder only, no picture content
- workshop/ending.py (full, 145 lines) — endframe() home block, strip(), coords(), demonstrate(), corner()
- workshop/entry.py, workshop/void_scene.py — exist; NOT read in full (entry is B048 CRT entry, after B044; ending.py imports entry.frame only for t>=entry_start)
- computer/purpose_return.py (grep home/purpose) — purpose regrouping, later beats (B054+), not B044 picture
- computer/home_space.py (grep) — example homes, later beats (B059+), not B044 picture
- computer/notes.py — shot notes 52–55, 59–67a (purpose regrouping / homes), not B044 picture
- computer/concept_map.py (grep) — home offsets / boatness key, later beats, not B044 picture
- computer/reveal.py (full, 48 lines) — fleet stream + pose/glow in the void, B049+; fleet_order puts houseboat 5th
- computer/fleet.py (grep) — houseboat spec (3.5, 1.0, 'home'), B049+ fleet art
- computer/local_surface.py (grep, 37 lines) — no B044 content
- computer/render.py (grep) — purpose_scene dispatch, houseboat/cutter label offsets (-82,36)/(81,38), B049+
- flower/flower.py (grep) — 13-ray flower, houseboat (371,478), cutter (583,494), green pair selection
- glaze/scene/scene.py — camera(t) orbit rig + tray/room plates; B036 camera, not B044 (no glaze/scene.py file at top level)
- computer/Direction-section-transcript.txt — lines 19–21 (1:10, 1:16), 27–33, 51
- computer/Direction-from-boat-to-house.pdf — listed in task; NOT opened (PDF, no text extracted in cap; transcript.txt covers the same section)
- plans/context/HADI_WALKTHROUGH_20261211-1352.md — mandatory source, step 5 quoted below

## Hadi walkthrough (mandatory)
Step 5 (B041–B045): "find another two that are similar which we pick cutter and houseboat and then we start to argue with their similarities as based on the transcript" — src: hadi-chat 2026-12-11 13:52. B044 is the "argue" beat: the houseboat was designed to be a home, and the three numbers cannot show it.

## Picture claims (from code, every line cited file:line)
1. Ceramic houseboat image fades in over the tabletop plate: vis=smooth(t,.30,1.12), placed 174 px wide centred (356,399), leader line from the houseboat ray tip to the hull underside — pair/beat41.py:79-87.
2. Cabin window is a porthole at (cx,cy)=(162,59) inside the ceramic hull, radius ~14×13.5 px; warm light (BGR 75+49·lamp, 152+67·lamp, 212+38·lamp) mixed in with strength u·.94·(1−.76·bright) — pair/beat41.py:32-41.
3. Cabin glow timing: glow=smooth(t,2.37,2.82), anchored to the pair-beat clock; measured in the cut as window_light_seconds [2.37, 2.82] — pair/beat41.py:79; pair/visual41.json: window_light_seconds.
4. A brief reflected green trace picks the houseboat arrow: pulse=smooth(t,.21,.55)·(1−smooth(t,.92,1.58)), drawn from origin toward the houseboat tip — pair/beat41.py:88-93.
5. In the workshop build the same hull is re-used: endframe() calls tabletop(im, …) while T['home']['start']−.2 < t < T['moves']['start'], with the comment "The actual ceramic hull and its warm cabin light give the purpose question a referent" — workshop/ending.py:118-123.
6. Coordinate strip "[ size, history, speed ]" is a shared legible bracket at (132,562), 49 px tall, cream fill (238,231,209), highlight colour (149,70,32) on the named word — workshop/ending.py:36-52,54-57. Matches the cut's red/brown 'history' tint (B044.md visual[1]).
7. The pair package's own narration is "The houseboat. It's designed to be a home. Which of our three numbers tells you that?" with purpose "Distinguish a vessel's purpose from its measured size, history and speed" — pair/checkpoint41.json: narration, purpose.
8. The pair package dissolves tabletop→CRT glass at 4.72–5.44 s and settles the glass camera at 7.02 s — pair/beat41.py:97-101 (frame()); pair/visual41.json: match_dissolve_seconds, glass_camera_settles_seconds.
9. Camera: the pair/workshop picture is a STATIC tabletop plate (frame() composites over the last frame of 40-picture.mp4); the only camera move in the recipe is the later computer() zoom (z=2.02+.16·u, 4.52–7.02 s) — pair/beat41.py:70-71.
10. Flower positions behind the picture: houseboat ray tip (371,478), cutter (583,494); both drawn green while selected and focus>.6 — flower/flower.py:17,32.

## Gaps closed
- gaps[4] cabin-light onset: now CODE-sourced — glow smooth(2.37,2.82) in pair/beat41.py:79, measured window_light_seconds [2.37,2.82] in pair/visual41.json; anchored to measured cut start 280.74 → onset ~283.11, full ~283.56 (derivation unchanged, now with code + measured verification).
- gaps[3] C-pass frame confirmation: NOT closed by this pass (CODE is not C); still owed.
- New PROPOSED items added to B044.md: picture-from-code bullets (maturity raw).

## OPEN conflicts (logged, never resolved — per WORKER_BRIEF)
- OPEN-1: Direction transcript 1:16 says "One was designed to be a home. The other was built to patrol. Where could we put that difference on our three axes?" — the cut/final_script says "But the houseboat was designed to be a home. Where does that show up?" (B044.md narration[0]). The transcript wording matches the pair package's older wording family, not the cut. src: computer/Direction-section-transcript.txt:21; pair/checkpoint41.json: narration.
- OPEN-2: pair recipe dissolves to CRT glass at 4.72–5.44 s (pair/beat41.py:97-101) and the walkthrough step 6 puts the computer step at B046–B048, but the cut keeps the tabletop through B044–B047 and enters the CRT only at B048. Follow the cut (B044.md conflicts[0] already says so); pair/ is asset/recipe only. src: pair/beat41.py:97-101; HADI_WALKTHROUGH_20261211-1352.md step 6.
- OPEN-3: workshop/ending.py endframe() home block anchors the hull to word('home','houseboat') on the WORKSHOP clock, not the measured cut clock (280.74–284.02); re-anchor before PLAN uses the timings. src: workshop/ending.py:118-123; CLOCK.md B044.

## Not covered / limits
- Direction-from-boat-to-house.pdf not text-extracted in the 3-min cap; transcript.txt covers the same section.
- workshop/entry.py + void_scene.py not read in full (B048, after B044).
- glaze/scene.py as named in the task does not exist; the file is glaze/scene/scene.py (camera rig, B036).

STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Ceramic houseboat fades in vis=smooth(t,.30,1.12), 174 px wide at (356,399), leader tip→hull — src: pair/beat41.py:79-87
2. Cabin porthole at (162,59), warm light BGR (75+49·lamp,152+67·lamp,212+38·lamp) — src: pair/beat41.py:32-41
3. Cabin glow smooth(t,2.37,2.82), measured window_light_seconds [2.37,2.82] — src: pair/beat41.py:79; pair/visual41.json
4. Reflected green trace pulse .21–.55 rising, .92–1.58 falling, origin→houseboat tip — src: pair/beat41.py:88-93
5. Workshop re-uses the hull: "The actual ceramic hull and its warm cabin light give the purpose question a referent" — src: workshop/ending.py:118-123
