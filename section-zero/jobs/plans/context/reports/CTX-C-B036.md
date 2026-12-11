# CTX-C-B036 — fresh cut frames, grid fade-out vs lift (P146)
Start 12:29:39, end 12:33 EST, 2026-12-11. ~3.5 min, inside 5-min cap. OBSERVE only; json_writes=0.

## Question
B036.md open question (G2-CLOSE): the cut's flat grid fades out 244.1–244.6 but glaze lift starts scene t 6.88 → cut 244.88 — is the ~0.3 s gap anchor uncertainty or a master-edit crossfade?

## Method
Fresh ffmpeg frames from review-cut-2e35928.mp4 every 0.1 s over cut 243.6–245.5 (19 frames, plans/jobs/CTX-C-B036/f*.jpg) + contact sheet sheet.jpg. Tray-interior gradient-energy metric (green-channel gradient in crop x500–1100, y470–540; grid lines add high-frequency energy). Houseboat roof-top y tracked 244.8–245.2 (teal-roof mask, x700–1100). Compared against glaze/scene/scene.py:117-139.

## Findings
- Flat grid: FULL at 244.0 (metric 6.17), FADING at 244.2 (5.15), GONE by 244.6 (plateau ~5.15 = tray edge/labels residual; 244.4 already 5.15). So fade-out window 244.0–244.6, last full frame 244.0, first fully gone 244.6.
- Lift: boats on tray at 244.8; first unambiguous frame boats off tray + dashed speed axis = 245.0; motion from ~244.9. Roof-top-y series (519→483 px, 244.8–245.0) is contaminated by cyan lattice lines after ~244.9, so lift start is stated as a range 244.9–245.0, not a single frame.
- Bare-tray gap is REAL: grid gone 244.6 → lift starts 244.9–245.0 = 0.3–0.4 s of empty tray.
- NOT anchor uncertainty: an anchor shift would move fade-out and lift together; here they are separated, and the fade-out is gradual (~0.5 s) while scene.py has NO fade-out for the flat grid — it draws it at alpha 120·fade (fade=1 after scene t 2.1) until lift>.001, then swaps it instantly for the lifted lattice (scene.py:117-139). The cut's gradual fade-out must be a master-edit dissolve out of the glaze render. PLAN must reproduce the fade-out; copying the code's abrupt swap would be wrong.
- Live comparison: live never fades the flat grid (stays through B037) and its lift is in B038 (film 265.515) — both ⚠ gaps, already recorded in B036.md EVENTS.

## Changes
- B036.md: EVENTS +3 rows (fade-out measured, lift start, bare-tray gap); PROPOSED +1 bullet (cut.grid_fadeout_vs_lift); GAPS glaze-timing question ticked closed; PASSES line added.
- Job-list row 1481 → done; P146.md marked done.

STATS new_items=4 sourced_items=4 events_added=3 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. Flat grid is full at cut 244.0 and gone by 244.6; fading at 244.2. src: plans/jobs/CTX-C-B036/f244.0.jpg, f244.2.jpg, f244.6.jpg; tray-interior gradient 6.17→5.15
2. Lift first shows unambiguously at cut 245.0 (boats off tray + dashed speed axis); boats on tray at 244.8. src: plans/jobs/CTX-C-B036/f244.8.jpg, f245.0.jpg, sheet.jpg
3. Bare-tray gap 244.6→244.9–245.0 is 0.3–0.4 s. src: claims 1–2 above
4. glaze/scene.py draws the flat grid at full opacity until lift>.001 then swaps it instantly; no fade-out code exists. src: glaze/scene/scene.py:117-139 (lift=ease(t,6.88,10.48); `if lift>.001:` lattice branch `else:` flat-grid branch)
5. The fade-out is therefore a master-edit dissolve, not anchor uncertainty (an anchor shift moves fade-out and lift together). src: scene.py:117-139 + cut frames in claims 1–2
