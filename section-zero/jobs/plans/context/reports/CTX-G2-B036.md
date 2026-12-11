# CTX-G2-B036-CLOSE — verify + close G2 (B036, glaze authority)

Start 12:22:34 EST, end 12:23:30 EST, 2026-12-11. G2 (12:17–12:20) was cut off before writing its report; no report file existed. Its edits were already in B036.md: SOURCES READ table, 7 authority.* PROPOSED bullets, 6 new EVENTS rows (brief said 5 — actual count 6: 14 → 19 rows). This pass verified all of them against glaze/scene/scene.py, style.py and plans/jobs/CTX-B036/cut-keys.json, added the PASSES lines, ticked the 2 gaps G2 substantively closed, and added one open timing question. No new ffmpeg work. No JSON/branch/asset writes.

## Verification (all correct, 0 wrong)
- Grid fade mid/full: fade=ease(t,.4,2.1) scene.py:115; mid (fade .5) at scene 1.25 → cut 239.25, full at 2.1 → cut 240.1; live mids/full 251.908/252.783 match prims[28–48] 251.033–252.783; deltas +0.40/+0.43 check out against voice-aligned rel times.
- Axis labels: scene.py:144–147 (fade>.01 gate, Size (2,26), History (8,-22), arrow (28,79,80) 225·fade 3 px); chart() dark plaque (22,54,64) Bold 28 in style.py:3,5–10. Live missing — matches STABLE (only b036-lblSpeed).
- Origin arrows: scene.py:157,160 cream (248,226,179) 9 px 234·fade under coloured 6 px 255·fade; speedboat (153,77,31), houseboat (29,87,76); tip dot r4 scene.py:162.
- Boat tags: label() anchor+[0,18] scene.py:184; cream box (245,235,211) 235·fade, Regular 32, text (43,63,48) scene.py:65–67 + style.py:4.
- Grid lift: lift=ease(t,6.88,10.48), height 2.07977·lift scene.py:117; flat grid not drawn once lift>.001 scene.py:121–139.
- Board fadeout: alpha ×(1−ease(t,.3,2.05)) scene.py:114 → cut 238.3–240.05.
- Grid fade-out row: cut-keys i13 (244.1 "grid fading") / i14 (244.6 "grid gone"); live never fades per STABLE prims[28–48].
- Label conflict bullet: glaze plaques vs Hadi 02:27 handwritten rule — correctly flagged, needs Hadi decision.

## New open question (glaze timing)
Cut flat grid fades out 244.1–244.6 but glaze lift starts scene t 6.88 → cut 244.88 (scene.py:117). The cut's fade-out precedes the lift by ~0.3 s — anchor uncertainty or a master-edit crossfade. Needs a C pass; not guessed. Added to B036.md GAPS.

## Playbook defects
1. Brief said "5 new event rows" — actual 6; count rows in the file before briefing a close job.
2. G2 closed gaps in substance (authority bullets + event rows) but ticked no gap line; a close job should tick the gap lines it closes.

STATS new_items=0 sourced_items=13 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=2 json_writes=0 plan_ready=no

CLAIMS:
1. Grid fade mid at scene t 1.25 (fade=ease(t,.4,2.1) = 0.5) → cut 239.25, live mid 251.908, delta +0.40. src: glaze/scene/scene.py:115; cut-keys.json i3; B036.md STABLE prims[28–48]
2. Axis labels Size/History drawn only if fade>.01, arrows (28,79,80) alpha 225·fade 3 px, chart() plaque Bold 28 white on dark (22,54,64). src: glaze/scene/scene.py:144–147; style.py:3,5–10
3. Origin→boat arrows: cream (248,226,179) 9 px alpha 234·fade under coloured 6 px alpha 255·fade; speedboat (153,77,31), houseboat (29,87,76); tip dot r4. src: glaze/scene/scene.py:155–162
4. Boat tags: label() at anchor + [0,18], cream box (245,235,211) alpha 235·fade, Noto Sans Regular 32, text (43,63,48). src: glaze/scene/scene.py:184,65–67; style.py:4
5. Grid lift: lift=ease(t,6.88,10.48), height 2.07977·lift, z .13 → .13+2.08; flat grid not drawn once lift>.001. src: glaze/scene/scene.py:117,121–139
