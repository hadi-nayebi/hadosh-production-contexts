---
id: N-147
row: "?"
beat: B062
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
  minutes: 1
start: "15:27"
end: "15:28"
branch: muse/sz-noema-ctx
plan_ready: no
json_writes: 0
---
# B062 CODE observe (staged p074-exec/b061-065.new.json vs repo shell brief-p074; B062 not live, film ends B039/cc698c6)
CLAIMS:
1. Beat 411.152-418.129 U05/M09, narration exact final_script, voice ravi-b062 411.252-417.332 (6.080s, -20.1 LUFS placeholder, sha in asset note). src beats/assets
2. Repo shell: nodes=voice only, signals/cues empty — picture exists only in staged build, never integrated. src brief-p074/b061-065.json
3. Staged: 114 nodes in in-film-12; 14 purpose rays ray-*-b061 (+heads) incl cruise-ship, carried into B062. src nodes
4. avg-b062 path origin (200,384)->tip (617.14,336.57), why="mean of 14 tips exact by construction (screen space)"; draw+opacity 410.617-411.067 smooth, held to 428.817. Recompute vs ray tips not done — gap.
5. step-b062 dashed [14,10] avg tip (617.14,336.57)->houseboat tip (870,454), same entry/hold; isolated at B062 end for B063 copy — continuity OK in code.
6. label-boatness-b062 image box [366.5,211,267,68] cap38 asset J-label-boatness-plate.webp + leader; label-houseboat [680,467,300,84] carried. DEFECT: written.on_screen_text=[] contradicts on-screen labels; purpose still "draft: needs Hadi".
7. Pulses shape correct 0.1/0.15/0.2 but ESTIMATED onsets (boatness cue 414.38/onset 414.55, direction 416.18/416.35, clips not local) — fails measured-onset standard until re-measured. DEFECT: no pulse for spoken "houseboat"/"little step" in B062.
8. Motion: world x/y shift ends 410.617 then hold to 429.517, scale 1 — B062 picture static except draw-in + 2 pulses; still-gap 411.07-414.38 >3s candidate FAIL. void-bg-b062/b063 identical #0a0a10 full-frame swap at 415.996 mid-beat (redundant, pop risk if render order differs).
GAPS: avg-tip recompute, measured onsets, player frames, live re-fetch.
HADI: comment #22 "Look at the houseboat" — done (beat status); purpose draft needs Hadi.
STATS: N-147,B062,CODE,15:27,15:28,1,8,8,0,0,0,3,pending-review,ravi,0,0,0,no,y
