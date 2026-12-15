# FILM-STAGING-CUE-RENDER-2000 producer report (row 60164)
STATS: claimed=1 done=1 gaps_closed=1 json_writes=0 flipped=1 reviewed=0 minted=0
CLAIMS:
- Root causes shared for [object Object] (59433) and cue 0 (59393): capture tree mixed staging scene (root 9eecf8c7, unit-05 d7d40180) with old player 2cff4f08 lacking resolveSequence (word-anchor pulses raw); and layer time ["@B048","beat_end"] unresolved by anchors()/resolve_anchors (only ["@beat",number]), leaving [0,"beat_end"].
- Staging fixes enqueued stage_writer 1797297695086-FILM-STAGING-CUE-RENDER-2000, spool!=base: player.js ad95bfce->54a83cb8 (beat_end anchor JS anchors+oanchors, generic text node, dict-form track keys, lazy variant build), scene_sequence.py e10d80d1->4a407dcb (beat_end mirror). tools/warm_png.py guard: sequence scene + player without resolveSequence = clear refusal; warm server without it -> cold.
- consumer-check: scene_load staging player+root OK duration 1202.63869 pulses 30; py scene_include B048 layer time [-0.29,4.039125].
- Render proof render_slot fast warm_png corrected tree work/60164-cue-render/tree frames 11017,10035,8865,8960,9032 rc0, 5 PNGs non-identical; viewed 11017 B052.1 void black arrow fan+caption no workshop bleed (work/render-still-u05-b052/b052.1-staging.png), 08865 B040 workshop map. Unblocks 58358/59433; 59393 frames proven.
- Note: cp wrote through hardlink, pipeline/wt player.js now ad95bfce (was 2cff4f08, no local copy, 0 GitHub calls); main to restore wt from live if needed. Never live.
token FILM-STAGING-CUE-RENDER-2000
