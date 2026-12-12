---
id: N-137
row: ?
beat: B053
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 15:27 EST"
attempts: 1
report:
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 7
  minutes: 1
start: "15:26"
end: "15:27"
branch: muse/sz-noema-ctx
---
# B053 CODE observe (scene JSON audit vs W N-117)
SOURCE: staged p072-exec/stage/.../section-zero/b051-055.json (P072 build, in-film-10) parsed programmatically. NOT live: live cc698c6 film ends 278.907, B053 window 342.444-350.139 does not play yet. json_writes=0, plan_ready: no.
CLAIMS:
1. Beat exact in code: B053 342.444-350.139 U05, narration matches W verbatim, voice-b053 asset ravi-b053 342.544-349.343 gain 0.861. Ravi-only satisfiable, do not move.
2. Wire fleet exact 13 children wire-{canoe,kayak,galleon,yacht,runabout,coracle,longship,carrack,trireme,speedboat,houseboat,hovercraft,cutter}-b053, each group+path lines; 13 stroke colours incl houseboat #79e0dc, speedboat #efa17e = W void swap confirmed in code.
3. Scroll math exact spec: x track linear -150.0 px/s = -5 px/frame@30, pitch 180 (starts 1360,1540,...3520). No easing on fleet (linear correct for procession).
4. DEFECT entry timing: wirefleet time starts 348.0667 but x-motion starts 348.8667 with canoe at x=1360 (offscreen right of 1280); canoe reaches x=1280 only ~349.40, voice ends 349.343, beat ends 350.139. Fleet is effectively invisible for almost all of B053; W claim "first entry 349.00" is not what code does. Fix: shift x starts left / start motion ~1.5s earlier, Ravi ruling.
5. DEFECT no B053 pulse: signals = pulse-three-b051, tips/starting-b052, arrowheads-b054, average/share-b055; cues likewise. Nothing pulses on "arrows"/"tips" in B053 despite on-screen arrows. W claim P3 tips 351.37 is actually B054 (cue say-arrowheads-b054 351.729) — W claim 6 wrong beat. Fix job: measure onset on ravi-b053, add pulse amount 0.10 attack 0.15 release 0.20.
6. Active nodes in window: void2-stars, fan-void2, void2-origin (all 326.9577-371.3517), wirefleet from 348.0667. No label/text node in B053 (on_screen_text [] consistent).
7. purpose field still "draft: needs Hadi" in code — plan blocker unchanged from W.
GAPS closed: code-vs-W fleet count/colours/scroll verified; pulse absence + entry defect named with exact times. Open: live integration (fragment not in live film), orbit camera peak px/frame not computed this pass, fan shaft length unverified, entry/pulse fixes need Ravi/Hadi ruling.
HADI: none found for B053 in sources read; no quote invented.
STATS: N-137,B053,CODE,15:26,15:27,1,7,7,0,0,0,2,pending-review,ravi,0,0,2,no,y
