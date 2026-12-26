#!/bin/bash
# A00-cam (A00r): pure Python on the camera dumped from the fixed v7 base (A00). No Blender, no slot.
#  1. derive_u5_windows.py -> u5-windows-v7fixed.json (B_ARRIVE, C1, C2, DASH, A08, slide_src) + asserts
#  2. camera_lookback.py   -> camera-lookback-v7fixed.json (J57b look-back path re-derived on the new camera)
#  3. check_camera.py --existing on the new dump (J57b limits + every grid event, A1/A2 slivers)
cd /home/hatch/workspace/projects/section-zero-blender/origin-grid/stability
export CAM_JSON=$PWD/u5-camera-v7fixed.json
[ -s "$CAM_JSON" ] || { echo "no camera dump $CAM_JSON"; exit 3; }
python3 derive_u5_windows.py --cam "$CAM_JSON" --out u5-windows-v7fixed.json; r1=$?
[ $r1 -eq 0 ] || { echo "A00-cam: windows FAIL, stopping"; exit $r1; }
python3 camera_lookback.py; r2=$?
python3 check_camera.py --existing; r3=$?
echo "A00-cam rc windows=$r1 lookback=$r2 check_camera=$r3"
[ $r2 -eq 0 ] && [ $r3 -eq 0 ]
