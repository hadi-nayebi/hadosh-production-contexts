---
id: N-759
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
# N-759 CODE B015 twice-patch corrected proposal

Fixes N-752 FAIL on N-746. Proposal: `patch-B015-twice-n759.json`.
`integrated/` untouched, read-only. No self-review; Ravi reviews.

## Claims (3)
1. Parent fixed: brass spans are nested `nodes.in-teaching-surface-1[3]
   station-yacht > children[4] folding-rule > children[5/6]`, not direct
   children of `in-teaching-surface-1` (6 direct: equal-unit-rule,
   clear-key-cast-shadow, clear-key-carrier, station-yacht/canoe/galleon).
   Token appended under exact `folding-rule` path, after span-2.
2. Timing fixed: dropped `arithmetic-arithmetic` (75.813s, first-mention/
   brass window). New root cue `b015-twice-second` = measured onset of 2nd
   spoken 'twice' on ravi-b015, provisional lower bound 78.912s
   (pulse-8 78.762+0.15='over EIGHT' onset); caption cue uses same anchor.
   Node ends 80.953s as parent folding-rule fades to 81.203s; if measured
   onset >=80.953, stop and reparent with Ravi.
3. Placeable + asset honest: node now has `box [-91,-110,182,77]`
   (arbitrary-name size, above spans `[-339,-16,350,32]`), `origin
   [0.5,0.5]`, opacity/scale `tracks`, `children []`. Asset
   `arithmetic-twice-word-glazed` still does not exist: creation +
   root registration spec'd as explicit apply-blocker, not assumed.

Apply-blockers: create/register asset; measure cue. Then Ravi player-check
legibility/collisions. gaps_closed 0, plan_ready no.
