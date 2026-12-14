# ATOM-B049-1-X producer report (row 32364, 2026-12-14 01:12 EST)
STATS: new_items=1 sourced_items=1 gaps_closed=0 json_writes=1
CLAIMS:
1. B049 compartment in system/scenes/section-zero/b046-050.json gained
   visual.camera.track = one static pose key {"at": ["@B049", 0],
   "pose": "inherited", "hold": true}, why/src citing
   plans/context/B049.md:39 + B049.md:179
   + units/unit-05/TRANSCRIPT_LOCKED.md:48; pose inherited unchanged at
   B049 entry, origin registered at frame centre, hold/no interpolation;
   no camera-move key intersecting B049 (only B050 camera_turn keys at
   node-clock 328.91-331.36), no absolute film second in the track,
   b036-040/live untouched. Enqueued stage_writer.py
   1797228707104-ATOM-B049-1-X --root work/32364-root --base-from
   work/32364-pristine, spool cf0bce72 != base ba0b7cc6 (queued
   ATOM-B048-1-X copy; first enqueue refused stale base 96923b54 exit 5).
2. Validators on work/32364-root: validate_compartments.py 0 errors/
   0 warnings (195 beats, duration 1200.782607);
   validate_scene.py --no-smooth 0 errors/48 warnings;
   validate_scene.py full crashes pre-existing in scene_motion.py:78
   TypeError unhashable list (same crash siblings ATOM-B042-2-X/
   ATOM-B043-1-X measured identically on pristine and edited tree).
3. VERIFY row 33458 ATOM-B049-1-V minted pending (validators 0 errors,
   no camera-move/absolute second in B049, 390 px still at B049 mid-beat,
   identity render if picture bytes changed). No GitHub calls.
