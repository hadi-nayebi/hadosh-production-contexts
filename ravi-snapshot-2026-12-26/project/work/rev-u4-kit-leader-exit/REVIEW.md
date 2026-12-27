# REV-U4-KIT-LEADER-EXIT — verdict: right way (no must-fix)

Reviewed: U4-KIT-LEADER-EXIT leader part only (leader_rig.diff, arrow_layer LEADER_ITEM_KEYS / build_leaders exit call /
key_leader_exit). U5-ARROW-3D edits in arrow_layer not judged. No Blender (beside C1 build).

## Critical list
| Item | Evidence | Result |
|---|---|---|
| Absent exit = Unit 1–3 unchanged | leader_plan_snapshot rerun, `cmp` vs builder before/leader_plan.json: SNAP-IDENTICAL (rerun.log); code: req gets 'exit' only when declared | covered, pass |
| Exit keys correct | selftest_leader_fade 25/25 (rerun): sz_fade keys (-7,1)(1,0)(3,0)(17,1), smoothstep err <1e-9, key_fade(3,17) | covered, pass |
| Hidden after | presence CONSTANT hidden from f18 (selftest); fades.key_fade exit keys (first,0),(last+1,1) by code read | covered, pass |
| Enter keys kept | events merged in fades (overlap refused); selftest checks enter keys survive | covered, pass |
| Matches Hadi rule / SO-5 | fill rows exit {3,14,fade} -> fade f3–17, last visible f16, gone f18 = GEN-INPUTS-DECISIONS SO-5 "finished by f16" | covered, pass |
| Refusal of bad shapes | known_bad_probe 6/6; selftest refusals by name; test_arrow_layer 176/176 incl. build-time refusals | covered, pass |
| Exit only on its own leader | test_arrow_layer "reaches the fade step for that leader only"; plant P4 caught | covered, pass |
| Live census | exit_census.py: 10 leaders.json, 44 items, 0 declare exit yet, 3 fill rows; count_outside 0 | covered |

## Unseen plants (plants.py / plants.log): 4 caught, 1 missed
- P2 exit never hides -> CAUGHT (selftest). P3 window +1 -> CAUGHT. P4 wrong leader -> CAUGHT (test_arrow_layer). P5 overlap accepted -> CAUGHT.
- P1 production branch (build_leaders fade=None) drops key_leader_exit -> MISSED by all three tests. Live code is correct
  (arrow_layer.py lines ~1655-1656, read). ARCHIVE (no a/b/c today): test gap; the C1 built-picture leader check must
  verify the three leaders are hidden from f18 in the real dump — that is the real proof of this branch.

## Named limit
Fake-bpy F-curve evaluation (selftest) is a hand model; the Blender proof is the C1 dump (leaders' hide_render 1 at f18, sz_fade 1 at f17).

## Flags for the parent (out of this job's scope, affect the C1 build)
1. Live unit4-build/spec/leaders.json and spec-chunk-0001-0680/leaders.json: all 3 early leaders have enter {frame 1, frames 0}
   -> validate_leader_spec refuses ("enter.frames must be >= 1") before any leader builds. (Builder flagged -7; live value is now 1/0.)
   A valid spelling that keeps the leader fully drawn at f1: enter {frame 0, frames 1}; then exit {3,14} is accepted (3 > 0+1).
2. The exits are not yet in leaders.json (0 items declare exit); the spec owner must add them from the 3 SO-5 fill rows.
3. Story check for the spec owner: in anim.json only Word | carrack shrinks f3–17; Word | speedboat / Word | houseboat (leader ends)
   do not shrink there. The leaders still exit per SO-5, but whether "its tray label" is the Word object needs the spec owner's read.
