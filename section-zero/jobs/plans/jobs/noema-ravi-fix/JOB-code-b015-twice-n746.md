---
id: N-746
beat: B015
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---
# N-746 CODE B015 'twice' token

Source (read-only, not edited): `integrated/section-zero/b011-015.json`, B015 74.945-83.412s.
Proposal: `patch-B015-twice-n746.json`. No self-review; Ravi reviews.

## Claims (3)
1. Picture token MISSING: narration/caption say 'twice' twice, but `on_screen_text=[galleon,yacht,anything,2,4,8]`; 103 nodes (74 image/28 group/1 cord), zero text nodes, zero ids/assets with 'twice'. Nearest: `matching-brass-span-1/2` equal-span reflections + `arbitrary-name`/`anything-word-glazed` — relation shown, word never pictured.
2. Not timed: `cues={}`, `tracks={}`; only B015 signal `pulse-8-b012-15` at 78.762s is for 'over EIGHT', not 'twice'.
3. Caption metadata-only: `written.caption` contains both 'twice' mentions, but no caption node/cue/track times it in this fragment (root wiring unchecked).

## Proposal
Add `twice` to on_screen_text; new `twice-word-token` image node (new `arithmetic-twice-word-glazed`, style-matched to anything) timed `[arithmetic-arithmetic, arithmetic-relation+0.47]` with the brass spans; split timed caption cue for the "That 'twice'..." sentence. Ravi: confirm cue = 2nd-'twice' onset on ravi-b015, check legibility/collisions in player. gaps_closed 0 until integrated+reviewed; plan_ready no.
