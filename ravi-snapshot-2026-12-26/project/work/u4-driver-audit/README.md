# Unit 4 driver / NLA / action-assignment audit (Dec 26, 2026)

Read-only. Evidence: audit.py, known-bad.log, run.log, rerun.log
(diff-empty), slots.csv, actions.csv. Source:
unit4-build/dump/dump-v3.json. Reference: locked Unit 3 source
dump-v9 through the same extractor and judge.

Extractor proof: inv_method/dump_build.py anim() writes a
drivers key only when the driver list is non-empty and an nla
key only when the track list is non-empty, so an absent key is a
measured zero, not an unrecorded field. It does not record
driver mute, NLA mute, blend type or influence; those shapes are
judged when present in plants and named as a limit below.

## Known-bad first (known-bad.log)

Plants through classify()+judge() together: none PASS-NONE,
clean action PASS-ACTION, empty action EMPTY-ACTION, unlisted
action FAIL-UNLISTED-ACTION, fcurve mismatch FAIL-FCURVE-COUNT,
clean driver DRIVER-PRESENT, muted driver MUTED-DRIVER, NaN
influence and bool index NONFINITE, missing variable target
FAIL-MISSING-TARGET, unknown and lowercase driver type and
unknown variable type FAIL-UNKNOWN-TYPE, clean NLA NLA-PRESENT,
missing and unlisted strip action FAIL-MISSING-ACTION, reversed
strip span FAIL-SPAN, NaN strip influence NONFINITE, muted
strip MUTED-NLA, extra anim key and empty anim NONFINITE.
Action plants: assigned PASS-ASSIGNED, orphan ORPHAN, duplicate
DUPLICATE, zero users FAIL-USERS, wrong-type users NONFINITE.

Reference Unit 3 source: slots 4026 judged 4026 named_unjudged
0, drivers 0, nla_tracks 0, actions 325, orphan 0; verdicts
EMPTY-ACTION 1, PASS-ACTION 324, PASS-NONE 3701.

## Census (run.log)

Slots source 3210 judged 3210 named_unjudged 0 difference 0.
Slot kinds: compositor 1, data 1376, material 224,
material-nodes 224, object 1376, scene 1, shape-keys 7, world
1. Anim kinds: compositor 1, data 1, material-nodes 81, object
344. Slot verdicts: EMPTY-ACTION 1, PASS-ACTION 426, PASS-NONE
2783. Drivers 0, nla_tracks 0, nla_strips 0.

Actions source 427 judged 427 named_unjudged 0 difference 0;
action verdicts PASS-ASSIGNED 427. Assigned slots 427,
distinct_assigned 427, listed 427, orphan 0, duplicate 0. The
empty action is Compositing NodetreeAction, the same shape as
the Unit 3 reference. Synonym near-miss 3, named in run.log
(inlay and strip prop names, no driver or NLA behind them).

Finding: Unit 4 source animation is already keyframed only.
There is no driver, NLA track or orphan action to carry or
drop; any GEN driver or NLA strip is a new declared mechanism,
never inherited. Every listed action is assigned exactly once,
so the carry list is the assignment list, nothing hidden.

## Decisions for U4-GEN-INPUTS

1. GEN animation keyframed only; GEN check re-proves drivers 0
   and nla_tracks 0 outside a per-path declaration naming path,
   expression, variables and targets, any other DRIVER-PRESENT
   or NLA-PRESENT refuses.
2. No source driver or NLA to carry; declared kit drivers (if
   any) are built by the kit and declared, never copied.
3. GEN zero MUTED-DRIVER and MUTED-NLA dead motion, zero
   FAIL-MISSING-TARGET and FAIL-MISSING-ACTION.
4. GEN actions assigned exactly once: orphan 0, duplicate 0,
   FAIL-USERS 0 re-proved; the empty compositor action declared
   or dropped, never carried silently.
5. GEN check reads driver mute and NLA mute/blend/influence
   from the built scene, since the dump extractor does not
   record them.

## Named limits

Driver mute and NLA track/strip mute, blend type and influence
are not in the dump; live drivers and tracks are 0 so nothing
live depends on them, and decision 5 puts the read in GEN.
Anim slots are the slots the extractor writes; a data-block
kind it never visits (node groups, texts, images, fonts) is
outside this census, and node_groups in the dump is empty.
Fcurve content is the animation-channel audit's read; here
only assignment and fcurve count are judged.
