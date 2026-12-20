#!/bin/bash
# ONE blender_lock ticket (asset prio): diagnosis + factory proof. Every step independent; a failure does not stop the rest.
cd "$(dirname "$0")"
BL=~/workspace/tools/blender-4.2.23-linux-x64/blender
RIDE=~/workspace/your_files/section-zero-pdfs-ravi/unit-09/sketches-20261219-2126-blender/rebuild6/ride6.py
W=../factory_worker.py
mkdir -p out logs
echo "START $(date '+%F %T') slot=$BLENDER_SLOT" >> logs/run.log
# 1 startup: empty Blender, no scene
python3 timed.py startup logs/startup.log -- $BL -b --factory-startup --disable-autoexec --python-expr "import bpy"
# 2 old path, exactly as the live ticket runs it (one process, lib load + per-frame rebuild + RC.build)
python3 timed.py oldproc logs/oldproc.log -- $BL -b --disable-autoexec --python render_reveal_snap.py -- reqs-arrows.json out/A_oldproc b825-f005-arrows,b825-f009-arrows,b825-f013-arrows
# 3 factory worker on the SAME 3 frames: persist profile (same render settings as old) and fast profile; then a re-run (cache)
for p in persist fast; do rm -rf jobs_$p; mkdir -p jobs_$p; cp spec_b825_$p.json jobs_$p/; done
FACTORY_NO_YIELD=1 python3 timed.py factory_persist logs/factory.log -- $BL -b --disable-autoexec --python $W -- jobs_persist asset
FACTORY_NO_YIELD=1 python3 timed.py factory_fast logs/factory.log -- $BL -b --disable-autoexec --python $W -- jobs_fast asset
rm -rf jobs_cache; mkdir -p jobs_cache; sed 's/"name": "b825-fast"/"name": "b825-fastrerun"/' spec_b825_fast.json > jobs_cache/s.json
FACTORY_NO_YIELD=1 python3 timed.py factory_cache logs/factory.log -- $BL -b --disable-autoexec --python $W -- jobs_cache asset
# 4 lever matrix on the old code path, same frames, one process (which lever costs/saves what)
python3 timed.py bench_reveal logs/bench_reveal.log -- $BL -b --disable-autoexec --python bench_u8.py -- old,emisnone,border,bounces,fast reveal:b825-f005-arrows,b825-f009-arrows,b825-f013-arrows out/reveal
python3 timed.py bench_diag logs/bench_diag.log -- $BL -b --disable-autoexec --python bench_u8.py -- nodenoise,noglare reveal:b825-f009-arrows out/reveal
# 5 05:14 primitives demo (long line, halo, distance reveal, punch-through, held camera -> cache)
rm -rf jobs_demo; mkdir -p jobs_demo; cp spec_ride_demo.json jobs_demo/
FACTORY_NO_YIELD=1 python3 timed.py factory_demo logs/factory.log -- $BL -b --disable-autoexec --python $W -- jobs_demo asset
# 6 U8 library tile (3727 dots + 29 arrows), live ticket settings 640x360 12 spp
python3 timed.py bench_tile logs/bench_tile.log -- $BL -b --disable-autoexec --python bench_u8.py -- old,emisnone,fast tile:t12 out/tile
# 7 U9 ride frame, maker's script unmodified, own outdir
python3 timed.py ride_F01 logs/ride.log -- $BL -b --disable-autoexec --python $RIDE -- out/ride --res 960 540 --samples 4 F01
echo "END $(date '+%F %T')" >> logs/run.log
