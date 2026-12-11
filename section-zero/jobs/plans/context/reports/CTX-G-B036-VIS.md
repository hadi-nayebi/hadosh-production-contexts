# CTX-G-B036-VIS — G pass, missing VISUAL bullets for B036

job: CTX-G-B036-VIS · row 2070 · start 14:19:04 EST · end 14:20 EST
cap: 3 min. Report written FIRST, then beat-file edit, then row flip.

## Background
CTX-S-B036 claimed a 6-bullet ## VISUAL section but only 5 CLAIMS were written; the closer pasted 2 VISUAL bullets into B036.md. The reveal-sequence and window-blur detail were never written out. This pass writes them from B036.md's own EVENTS/STABLE material — nothing invented. Existing ## VISUAL bullets (camera drop + window; parity-gaps summary) were grepped first and are NOT repeated.

## Bullets added (appended to ## VISUAL in B036.md)
- VISUAL map fade-out: old flat map (13 chips/rays/labels) full at cut 238.1, ~15% at 238.6, gone 239.1; live B035 frame plane prim27 fades film 251.033–252.783, +1.05 s late — src: B036.md EVENTS map row (cut-keys i1–i3; live STABLE prim27/49–60) — pass: CTX-G-B036-VIS — maturity: raw
- VISUAL grid and axes appear: grid + History/Size axes absent cut 238.6, present 239.1; live prims28–48 fade film 251.033→252.783, full at +2.05, +1.4–1.7 s late/slow; History label by cut 239.1 and Size label by 240.6, both missing live — src: B036.md EVENTS grid/axes/label rows (cut-keys i2–i3/i6; prims[28–48]) — pass: CTX-G-B036-VIS — maturity: raw
- VISUAL boats appear: speedboat + houseboat absent cut 238.6, present 239.1; live prims63/64 fade film 250.933–251.233, delta ~0; boat tags and short red/green origin→boat arrows at cut 239.1, both missing live — src: B036.md EVENTS boat/tag/arrow rows (cut-keys i2–i3; prims[63,64]) — pass: CTX-G-B036-VIS — maturity: raw
- VISUAL chip reveal: chip [6,2] appears cut 239.6, live prim65 film 251.033–251.233 (−0.6 s early); third slot opens cut 240.1–240.6, live prim65→66 crossfade 252.033–252.233 (−0.5 s early, crossfade not slot-open); [6,2,0] at cut 244.1, live prim66→67 255.733–255.933 (−0.3 s) — src: B036.md EVENTS chip rows (cut-keys i3–i6/i12–i13; prims[65,66,67]) — pass: CTX-G-B036-VIS — maturity: raw
- VISUAL grid fade-in recipe: flat grid fades in on fade=ease(t,.4,2.1), full at cut 240.1 (live +0.43 late); grid lines (38,95,82) 2 px, axes (37,87,69) 2 px, Size/History labels via chart() plaques — src: glaze/scene/scene.py:115,139-141,144-147 (file 188 lines, verified) — pass: CTX-G-B036-VIS — maturity: raw
- VISUAL window blur: window/shelf blurs from cut 241.1 and fills the top of frame by 242.1 as the camera settles; live window is not rendered (follows camera, no frames) — open gap — src: B036.md EVENTS window row (cut-keys i7/i9; live: no frames) — pass: CTX-G-B036-VIS — maturity: raw

## Gaps closed
- 1: ## VISUAL reveal sequence + window-blur detail now written (6 bullets) from EVENTS material; ## VISUAL now 8 bullets total (2 S + 6 G).

## STATS
STATS new_items=6 sourced_items=6 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. Old flat map fades out cut 238.1→239.1; live prim27 251.033–252.783, +1.05 late — src: B036.md EVENTS map row — pass: CTX-G-B036-VIS — maturity: raw
2. Grid + axes appear cut 239.1; live prims28–48 full +2.05, +1.4–1.7 late; History/Size labels missing live — src: B036.md EVENTS grid/axes/label rows — pass: CTX-G-B036-VIS — maturity: raw
3. Boats appear cut 239.1; live prims63/64 250.933–251.233, delta ~0; tags + origin arrows missing live — src: B036.md EVENTS boat/tag/arrow rows — pass: CTX-G-B036-VIS — maturity: raw
4. Chip [6,2] cut 239.6, [6,2,…] 240.1–240.6, [6,2,0] 244.1; live early on all three (−0.6/−0.5/−0.3) — src: B036.md EVENTS chip rows — pass: CTX-G-B036-VIS — maturity: raw
5. Grid fade-in recipe fade=ease(t,.4,2.1); lines (38,95,82), axes (37,87,69), chart() plaques — src: glaze/scene/scene.py:115,139-141,144-147 — pass: CTX-G-B036-VIS — maturity: raw
6. Window blurs cut 241.1, fills top 242.1; live not rendered — open gap — src: B036.md EVENTS window row — pass: CTX-G-B036-VIS — maturity: raw
