# LAYER-B055-4 (row 3208) — B055 pulses, cycle2115

status: done-unreviewed
json_writes=1 (inbox LAYER-B055-4)
gaps_closed=0 (execution row; P5-drop decision was GAPCLOSE-B055-TAKE-0655, not re-counted)
B041-B048: untouched. Local only, no GitHub/HQ.

## Schema found (in-fragment, copied exactly)
Pulses = per-prim `tracks.scale` on space3d arrow prims, node clock = film - 2.133333:
- b052-fan ray-* (13 prims): [[339.482732,1],[339.635421,1.1,"smooth"],[339.839006,1,"smooth"]]
- b052-fan core052: peak 341.910486, same shape
- b054-bundle ray54-* (13 prims, LAYER-B054-4): [[351.707836,1],[351.860525,1.1,"smooth"],[352.064110,1,"smooth"]]
Shape: attack peak-0.152689, peak 1.10x, release peak+0.203585, smooth both sides, no colour change.

## Pulse added (exactly one)
nodes.film[b055-fan].prims[ray-boatness].tracks.scale =
[[358.699702,1],[358.852391,1.1,"smooth"],[359.055976,1,"smooth"]]
Peak node 358.852391 = film 360.985724, 20 ms before "average" onset film 361.005724
(voice-b055 start 359.865724 in this fragment + in-take "average" @1.14, B055.md AUDIO).
No label prim exists in b055-fan yet, so arrow only. P5 not added ("direction" absent in
kept take). Spacing: 6.99 s after B054 pulse peak (node 351.860525), >=0.5 s OK.
In-take 1.14 is ASR-rounded, so peak carries ~+/-0.05 s anchor uncertainty.

## DEVIATION from brief number — read this
Brief said peak scene 357.60 / onset 357.62. That is the old plan clock, not this
fragment's clock: 357.60 as node time = film 359.733, which is BEFORE voice-b055 onset
359.866 (before "This", let alone "average"); as film time it is earlier still.
B055.md AUDIO itself records scene 356.05 for the same anchor under an earlier placement,
confirming the absolute scene number drifts with placement. Placed per the governing rule
(peak 20 ms before stressed syllable of the placed take) instead. Reviewer: if literal
357.60 was intended, reject the inbox entry — do not land a pre-voice pulse silently.

## Diff verification (python, vs src/b051-055.json)
- Valid JSON; src roundtrip (json.dumps indent=1) byte-identical, so formatting preserved.
- Text diff: +19/-1 lines, one hunk (ray-boatness tracks + b055-fan why append).
- Key diff: added leaf keys = only prims[13].tracks.scale[0..2] (8 values);
  removed keys = none; changed keys = only nodes.film[3].why (appended provenance note).
- base_blob 8aae6bb8e2ef4c3cce6f03f7c19a2636cf0698d6 (fragment-meta.json, muse/sz-next).

## Outputs
- stage_inbox/LAYER-B055-4/b051-055.json (full edited fragment)
- stage_inbox/LAYER-B055-4/meta.json
- r3208.md (status done-unreviewed, inbox: plans/stage_inbox/LAYER-B055-4/)
Not verified: validator/player render (local-only brief, no player access in sources);
schema is byte-shape-identical to landed b052/b054 pulses.
