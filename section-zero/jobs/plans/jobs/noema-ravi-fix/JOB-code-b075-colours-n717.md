---
id: N-717
beat: B075
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 1
---
# N-717 CODE B075 purpose colours (colour-only patch, staged file NOT edited, no project code run)

Target found: `hidden_files/p076-exec/stage/section-zero/muse-polish/system/scenes/section-zero/b073-077.json` (grep: #D679A8 x15 lines/15 occ, #73D3A7 x15, primary #A879D6/#A7D373 x0). Patch: `patch-B075-colours-n717.json` in this dir.

## CLAIMS (max 3)
1. B075 sport nodes (7: sport-carry-dashed, sport-direction-ray, step-canoe/kayak/runabout/speedboat-b075, label-sport-b075-leader) carry path.strokes[0].color #D679A8 -> patch to primary #A879D6 (N-703 rank3).
2. B075 transport nodes (7: transport-carry-dashed, transport-direction-ray, step-galleon/coracle/carrack/hovercraft-b075, label-transport-b075-leader) carry #73D3A7 -> patch to primary #A7D373. Total 14 colour-only changes, no other field touched.
3. GAP/out-of-scope: same permutation on 16 ray-*-b073 occurrences (children indices 0-23) excluded by B075-only scope; applying only B075 leaves B073/B075 category colours inconsistent until Ravi extends the replace. Player frame check + live-head integration owed to Ravi; not self-reviewed.

STATS: verified 0, wrong 0, duplicates 0, gaps_closed 0, plan_ready no, json_writes 1. Blocker: Ravi review/integrate + B073 extension decision.
