---
id: N-138
row: "?"
beat: B054
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 15:28 EST"
attempts: 1
report:
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 8
  minutes: 2
start: "15:26"
end: "15:28"
branch: muse/sz-noema-ctx
---
# B054 CODE observe (staged p072-exec b051-055.json vs live cc698c6: B054 not live, film ends B039; json_writes=0)
CLAIMS:
1. Beat window 350.139-357.01 (6.871s), unit U05 motif M08, narration exact final_script: "On the workshop tile, those arrowheads looked far apart. From here, we can see how closely they travel together." src beats[3]
2. Voice voice-b054 asset ravi-b054 350.239-356.213 gain 0.861, 0.10s after beat start, P068 placed, do not move; hadi variant exists (voice49a.wav) not yet in voices map — Ravi-only satisfiable, MIXED variant pending P063. src audio_runs.voice-b051-055
3. Pulse code correct shape+wiring: pulse-arrowheads-b054 amount 0.1 attack 0.15 release 0.2, cue say-arrowheads-b054 351.729 = onset 351.899-0.17, peak onset-0.02; signal referenced 14x in fragment (13 tips + definition) — wired, not orphan. src signals/cues + count
4. Picture in window: 46 active nodes — void2-bg opaque, fan-void2 with 13 ray-*/tip-* pairs, void2-origin, wirefleet-b053 (13 wire boats), avg-b055 enters 354.2667 (B055 average arrow starts growing inside B054 tail, before B055 beat/voice — continuity choice, verify intended vs early steal).
5. DEFECT still-image risk: only track keys inside B054 window are opacity on 6 wire-* groups; fan/rays/tips have no in-window track keys (fan tracks=null) — picture motion = wire procession + starfield drift only. Against no-still->3s / meaningful-motion bar, B054 6.87s hold needs player frame-diff proof; code alone does not show tip-spread emphasis motion.
6. Duplicate-stage DEFECT (same as N-135 B051): own void2 axes/rays/tips/labels instead of consuming b049-052 exported stage; integrating both doubles stage. B054 inherits it.
7. Clock conflict: code beat 350.139 vs plan scene 349.812 (delta 0.327) and script-est 370.06 — three clocks, integrator must convert; pulse cue is film-local placed-clip based. src beats vs B051-055.md plan (N-118)
8. on_screen_text=[] and purpose/on_screen_text_note both "draft: needs Hadi" in code — PLAN cannot close B054 text/purpose from code; status "cut only (polish scope). Strong. Open for review."
GAPS: live re-fetch vs cc698c6, player frame-diff still check 350.1-357.0, avg-b055 early-entry ruling, tip spread measured in code coords, hadi variant registration.
HADI: none found in sources read; no quote invented.
STATS: N-138,B054,CODE,15:26,15:28,2,8,8,0,0,0,2,pending-review,ravi,0,0,2,no,y
