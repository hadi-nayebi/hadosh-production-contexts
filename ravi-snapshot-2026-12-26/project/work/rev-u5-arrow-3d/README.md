# REV-U5-ARROW-3D: review of U5-ARROW-3D (tip arrows with hub spans)

Reviewer d65d9221, Dec 26, 2026, about 16:28 to 16:34 EST. All evidence was rerun by me. None of it is copied from the builder's logs.

**Verdict: shortcut. Two must-fixes, both about where the arrow tails sit over time.** The mechanics are right: tail on its hub, tip on the declared track, absence by hiding, 3D direction, refusals by name. The *tail timeline* is wrong and the viewer would see it.

## MUST-FIX 1: tails jump 1.023 u in one frame while drawn (a: viewer sees it; b: grid grammar)
- My real-Blender check, `work/rev-u5-arrow-3d/bl_review.py` → `bl_review.log`, built cutter, longship and houseboat from the live plan and evaluated every frame at 920–940, 1808–1821, 2150–2161, 2288–2304 and 3108–3124.
- At f930, f2296 and f3116 all three tails step **1.023 u** in a single frame while drawn (drawn runs [731,1813] and [2156,3380]). The arrow length goes 0.0275 → 1.0160 at f930 for cutter, and 1.0144 → 0.0273 at f3116. All 13 arrows would snap from about 3 cm to about 1 m, and back again.
- The builder's own `blender_proof.log` shows the same thing: canoe length 0.0377 at f929, then 1.0293 at f930. It PASSed because no line measures frame-to-frame continuity.
- In the reference Hadi watched (v7, accepted dump), all 13 tails **slide together** from local O to FAR over GEN 896–1042. That is 0.746 u + 0.298 u, with the largest single-frame step while drawn 0.0108 u (`v7_slides.py` → `v7_slides.log`).
- Hadi's grid grammar says shared/local transitions slide, with no jump at landing. The reference slides too. A CONSTANT one-frame switch on a drawn arrow breaks both.

## MUST-FIX 2: tails return to Hub | local where v7 kept them at FAR (a: wrong picture; c: wrong data to the build)
- The spec's hub_spans put the tails back on Hub | local at 1815–2295 and 3116–3380. Drawn frames in those spans are 2156–2295 and 3116–3380.
- v7 keeps every tail at FAR (1.0194 u from O) from GEN 1042 to 3380 (`v7_slides.log`, samples at 1500, 2156, 2295, 2296, 2700, 3115, 3116, 3300 and 3380).
- Cause: `unit5-build/extract_spec_u5.py` line 426 builds `HUB_SPANS` from `F4_WIN`, which are the **grid windows**, not the tail positions. Per the grid grammar, the local view's meaning is carried by the curved arcs (owner U5-ARCS-DASHES). The straight lines from the shared origin stay where they are.
- This is not declared in intended-differences.json. F3 only says "shaft tails on hub_spans".

## Redo scope (U5-ARROW-3D-2), exactly these two items
1. Derive the tail track from the v7 tail itself (Shaft origin, F1 rotation, FAR per F3): local 1–895, slide 896–1042, distant 1043–3380. Sparse-refit it like `tip_keys`, so the tail is on the declared track on every frame and the steps match v7 (≤ about 0.011 u/frame).
2. Kit `arrow_layer`: support a declared tail transition, either `tail_keys` or a span edge carrying a slide `[first, last]`. Refuse by name any hub change inside a drawn run that has no declared slide. That makes the jump state impossible instead of detecting it (Hadi 18:32, change 3).
3. Proof: a real-Blender every-frame continuity check on at least 3 boats across the slide. Tail on its declared track, max step ≤ v7 max step + 10%, no length ratio jump. Known-bad: the current CONSTANT switch at 930 must FAIL.

## Covered, right (no finding)
- Unit 5 dry run rerun under cpulock: every layer ok including L2c_arrows (`u5-dryrun.log`).
- Blender: tail on its span hub ≤ 2.3e-7 on every judged frame. Built tip vs declared tip ≤ 4e-5 while drawn. Shaft and head hide_render exactly opposite to drawn_runs on every judged frame (0 hide faults). Distant-span direction is true 3D (lengths about 1.02 u from FAR to tips near O).
- Own unseen plants on a temp copy (live spec untouched; `plant.py` → `plant.log`): hub with a trailing space, hub as an int, span frame 929.5, shaft_d as a string, and an inf tip key. Each is refused by name. The baseline copy is accepted (positive control).
- Census: the hub names used in hub_spans are 65 entries over 2 distinct names. Count outside sets.hubs is 0 (`census.log`).
- Frozen Units 1–4: the builder's `compare.log` contains 0 lines mentioning tip. The remaining diff lines are the sibling's U6 axis_dashes, arrow-material count and fades.
- `unit5-build/spec/camera.json` is byte-equal to the builder's pre-extractor backup `work/u5-arrow-3d/spec-before/camera.json` (the reviewed U5-CAM-RIG fit, no TODO).

## Named limits
- Head and shaft on-screen floors (heads ≥ 14×11 px, shaft ≥ 1.6 px) are judged by the screen-floors gate on the built Unit 5 chunk, beside the draft. They are not judged here. The head is the kit standard off shaft_d (2× the v7 radius), capped by the builder probe.
- Arcs, dashes, glow runs and the mean arrow are not built (owner U5-ARCS-DASHES, named by the builder).

## Birthplace and lesson
The brief and the kit rule "switch at the span edge, never blended through space" assumed the switch happens while hidden. The extractor reused the grid windows as tail spans. Lesson added to `section_zero_unit_upgrade` under "Arrow / grid / leader layer": every-frame continuity of moving rigs while drawn, judged against the reference's motion.

ARCHIVE: none.
