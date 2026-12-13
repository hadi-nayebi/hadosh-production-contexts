# prod-3208 LAYER-B055-4 (row 3208) — verification only, local
verdict: PASS (pulse P4 as landed in pre-existing inbox; full row closure not claimed)
json_writes=0
gaps_closed=0
plan_ready=no
owncite=0

## Claims (sed -n verified before citing)
1. Row scope: pulses = one per spoken mention of an on-screen object, peak 20 ms before stressed syllable, ≥0.5 s apart; target fragment is b051-055.json — src/r3208.txt:26, src/r3208.txt:19.
2. Inbox meta matches that row/target and states P4 peak node 358.852391 (film 360.985724, onset−20 ms on 'average'), P5 dropped (direction absent), with base_blob present — src/inbox_meta.txt:2, src/inbox_meta.txt:5, src/inbox_meta.txt:6, src/inbox_meta.txt:7.
3. Inbox JSON ray-boatness scale track is 1 @358.699702 → 1.1 @358.852391 → 1 @359.055976, and its why-line gives film peak 360.985724 = 20 ms before 'average' onset film 361.005724, P5 dropped — src/inbox_json.txt:1829, src/inbox_json.txt:1859, src/inbox_json.txt:1863, src/inbox_json.txt:1868, src/inbox_json.txt:1876. Arithmetic: 361.005724−360.985724=0.020000 s.
4. Anchor still present in current unit wording: B055 line contains both "average" and "boatness" and no "direction", so P4 anchor holds and P5-drop is consistent — src/u5v3.txt:17. Inbox narration likewise contains "average"/"boatness", no "direction" — src/inbox_json.txt:121.
5. Howto form satisfied on paper: surgical JSON-only change under system/scenes/, never player/b036-040, meta carries job/row/author/target/base_blob/msg — src/inbox_howto.txt:9, src/inbox_howto.txt:14, src/inbox_meta.txt:2. Both inbox files parse as valid JSON locally (python json.load, this job).

## Caveats / not verified locally
- base_blob equality to current sz-next, validator-0-errors, 390 px still, identity render (src/r3208.txt:27) and _landed record (src/inbox_howto.txt:26) cannot be checked local-only/no-GitHub; inbox landing taken as given per task. Hence PASS is pulse-internal, not row closure; row file still status pending / waiting_for plan_ready inputs — src/r3208.txt:7, src/r3208.txt:17.
- Counting: this verification wrote no JSON, json_writes=0; the original inbox landing itself would count json_writes>=1 in its cycle per src/inbox_howto.txt:31.
- No named gap line closed by this verification: gaps_closed=0, plan_ready=no.
