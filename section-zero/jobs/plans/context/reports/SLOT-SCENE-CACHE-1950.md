# SLOT-SCENE-CACHE-1950 producer report (row 60124)
STATS: claimed=1 done=1 gaps_closed=0 json_writes=0 flipped=1 reviewed=0 minted=1
CLAIMS:
- Measured through tools/render_slot.sh at 480x270x8: scene build ~4 s (MODE none, real 4.2 s). Cycles "Initializing" took 45.9 s of a 53.5 s render: motion blur (motion_steps 7) re-evaluating the depsgraph. So the .blend scene cache would save ~4 s and was not built.
- slot_v2.py: `_auto_mblur(f)` turns motion blur off when no animated object moves within ±0.5 frame (rest f1, landed f72, still4 close-up) and on when something moves (spin f19). SLOT_MBLUR=0|1 forces it. Modifier bake before render, disable with SLOT_BAKE=0.
- Proof on a frozen copy of the current script, rest frame: old (SLOT_MBLUR=1 SLOT_BAKE=0) real 95.3 s, new real 13.2 s; pixel diff mean 0.0003/255, max 1/255, 0% px > 16.
- Spin frame keeps blur: log "SLOT motion blur ON at frame 19"; diff vs pre-change mean 0.0043, max 27 on 0.005% px (sampling noise).
- Docs: context/units/unit-06/slot_v2/README_CACHE.md plus a header comment in slot_v2.py.
- Caveat: dispatcher worker for 57535 was editing slot_v2.py materials concurrently; this commit includes the working-tree material values at commit time.
token SLOT-SCENE-CACHE-1950
consumer-check: cd plans/context/units/unit-06/slot_v2 && RENDER_LANE=heavy ../../../../../tools/render_slot.sh ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python slot_v2.py -- /tmp/slotcache_consumer still1 480 270 8
  Saved: '/tmp/slotcache_consumer/frame_1_rest.png' SLOT motion blur OFF at frame 1 real	0m15.647s
