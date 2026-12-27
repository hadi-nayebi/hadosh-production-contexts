"""Temp spec copy with camera-rig fill overlaid, for dryrun (REV-U6-SPEC-FILL
still reading spec/camera.json). Recreate: python3 work/u6-cam-rig/make_overlay.py"""
import json, os, shutil
dst = 'unit6-build/spec-camrig-overlay'
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree('unit6-build/spec', dst)
cam = json.load(open(dst + '/camera.json'))
cam['rig'] = json.load(open('unit6-build/spec-pending/camera-rig-fill.json'))['rig']
json.dump(cam, open(dst + '/camera.json', 'w'), indent=1)
print('overlay ready', dst)
