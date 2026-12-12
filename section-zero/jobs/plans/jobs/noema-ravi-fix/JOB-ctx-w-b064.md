---
id: N-128
row: ?
beat: B064
family: W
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
# B064 W observe
SOURCES: final_script.json, local brief-p074/b061-065.json, B061-065_v2.3.md beat plan. W primary assets-intake/ (grounded/takes/voice57.wav) ABSENT on Noema machine — unread, blocker, gaps_closed=0.
CLAIMS:
1. Narration exact "That step points toward the idea of a house. It is part of what makes the houseboat a boat you can live on." script start 445.89 dur 6.9 speech 6.1 kind same; fragment beat 425.455-431.991 U05, beat-plan scene window 423.578-430.412 (clocks differ, do not mix). src final_script+fragment+plan §1
2. Role M09 payoff: copied step's direction is "house"; houseboat = boatness + a bit of house; only after reaching origin does copy grow toward house cluster, houseboat direction stays in view. src plan §1 + fragment visual.notes
3. Voice: Ravi TTS placeholder placed P068/J0107, line 5.64s + 0.90s gap; Hadi take same wording assets-intake/grounded/takes/voice57.wav (48kHz, NOT computer/voice57.wav older line) @423.828, speech 424.04-426.12 / 426.56-429.27, sentence gap 0.44s (<0.6 floor, D15), peak 0.0 dBFS full-scale samples (D16). src fragment audio/timing + plan §1-2
4. Neighbour continuity: B063 copy-to-origin hands in (gap B063->B064 1.24s); hold houseboat + short step while "boat you can live on", then resume approach; B065 house cluster/average follows (gap 1.43s). src fragment visual + plan §1
5. Defects in cut: D8 second camera move peak ~2.5px/frame starts with first word (no settle); D9 flight-to-house whip from 427.8, flow 10-35px/frame ~6s, shafts cut by frame edges 428.6-431.6 (cap 6px/frame); D10 houseboat label fades out during "a boat you can live on", boatness fades as B064 starts, ghost partial opacity. src plan §2
6. Labels houseboat/boatness/house 16px cap (floor 27, target 34), contrast 13.4-15.6:1 fine (D12); zero scale pulses in stretch vs 11 mentions (D14) — house/houseboat mentions unpulsed. src plan §2
7. Status cut-only, Doc verdict Strong, open Hadi comment #23 (see B063); purpose + on_screen_text draft:needs Hadi, sfx=[] — not plan-ready. src fragment
EVENTS 0.5s (scene): 423.5 beat-in | 424.0 speech1 | 425.0 step-grow | 426.0 gap0.44 | 426.5 speech2 | 427.5 hold houseboat | 428.0 flight starts | 429.0 speech ends | 430.0 approach->B065
GAPS: assets-intake primary unread (blocker); live fragment re-verify vs cc698c6 (local copy may be stale); purpose/on_screen_text Hadi; pulse cues + label size fix owner PLAN.
HADI: none found for B064 specifically (comment #23 referenced via B063, text not in sources read); no quote invented.
STATS: N-128,B064,W,15:26,15:27,1,7,7,0,0,0,1,pending-review,ravi,0,9,0,no,y
