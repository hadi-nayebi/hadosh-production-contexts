# C3 — exit-length harmonisation (U4-07, 08, 10, 21, 24, 37, 42, 48, 49)

Done, code-verified only, no render. Test scene:
`work/project/opening/Picture-04-C3.blend` (apply.py re-runnable, idempotent).

## Convention (important)
Kit `exits.exit_shrink` = start key to start+14 (diff 14). Inventory lengths
are diff−1 (e.g. tags 22–37 called "14 f"). I harmonised to the kit code:
every exit below is exactly 14 frames key-to-key, end frame kept (grid group
end moved to F1768 on "three." per task). So tags moved 22→23 and speed
heading 491–505 was already kit-14 (checked, unchanged).

## Changes (start → end, all 14f, start values/mechanism preserved)
- U4-07: Tag SIZE/EARLIER/RECENT 23–37; Ink smaller 19–33.
- U4-08: Leader houseboat + B035 Tether 33–47.
- U4-10: B027 Compass cap 78–92. Grid morph untouched.
- U4-21: Arrowhead 491–505; heading 491–505 (already 14); Lift houseboat/
  speedboat, Speedboat coordinates (readout incl. Third slot ,/4 children),
  Plumb line 504–518; "Size and history stay fixed" caption 503–517.
  Speed-axis morph to 0.33 and radial-light hand-off untouched.
- U4-24: 11 B039 Vertical projections, baked LINEAR xy profile compressed
  16f→14f keeping each end (runabout 563–577 … cutter 613–627; z drop
  end→end+1 preserved). Name tags/leaders untouched (C1).
- U4-37: B043 Patrol course (cutter model is its child) 1287–1301;
  Function Patrol and Function Home tags 1279–1293. Original numbering kept
  for C8's 8f pull.
- U4-42: B045 speed underline 1501–1515; B045 SPEED register tag 1498–1512
  (was 7f, not 12f). Highlight glow untouched (C7).
- U4-48: B047 Trial direction 1732–1746 (ends just after "perpendicular"
  F1744); Corner extension 1769–1783; Right angle.001 1768–1782.
- U4-49: 36 parallels (mechanism preserved: full 1754, shrinking axis
  0.001 at 1767, hidden 1768), B037 Size/History labels and Fulcrum
  1754–1768 — all end on "three." F1768. Register indicators B045
  SIZE/HISTORY/SPEED entries 7f→14f keeping ends (1739–1753, 1745–1759,
  1751–1765).

## Flags / judgement calls for coordinator
1. Witness: B046 Right angle witness has no own exit — a pulse
   1733→1746 (1.27)→1759, then exits via parent B045 Shared corner
   1768–1783 (15f). Shared corner also carries Corner Copper rivet, which
   the task says is Keep, so I did not touch Shared corner or the witness.
   Witness/shared-corner exit therefore stays 15f unless coordinator
   overrides the rivet Keep.
2. Register "underlines 7f" at F1746–1765 are entries (grow), not exits;
   harmonised to 14f per explicit task listing, ends kept. Their earlier
   exits: SPEED done above; SIZE 1390–1397 and HISTORY 1443–1450 (7f) are
   outside my rows/ranges — left, flagging. Likewise lowercase B045
   size/history underline exits 1386–1399 / 1437–1450 (13f) left (outside
   F1490–1515).
3. Function Home tag included with U4-37 (same 1280–1293 exit as Patrol).

## Verify (in code, -t 1)
- Before/after diff of all 1,655 F-curves (objects+materials+nodes):
  219 scale curves on 73 objects changed, nothing else; no materials.
- Every listed exit: keys at start/end, hidden at end, monotonic shrink,
  no overshoot above start value, still hidden at end+20 (stale-key audit:
  apply.py asserts no keys between start/end on each replaced channel;
  projection/profile keys rebuilt, z stale keys removed).
- Keeps proven unchanged: B044 Home (houseboat 1768–1783), B045 Shared
  corner, B046 witness.
- Idempotent: re-running apply.py on the applied copy → 0 curve diffs.

## Render ranges for coordinator batch
19–47, 75–92, 490–518, 561–628, 1279–1301, 1498–1515, 1732–1783
(union in touches.json).

Times: edit 212 s, verify 55 s, total 267 s (report writing after).
