"""Hadi 04:41: one frame, half the labels at 24 px (x1.5 delta_scale), half at current 16 px. Alternating neighbours so both sizes include tags and words."""
import bpy, sys
out = sys.argv[sys.argv.index('--')+1]
BIG = ['Tag | KAYAK','Tag | RECENT','Word | coracle','Word | trireme','Word | galleon','Word | yacht','Word | runabout','Word | speedboat']
for n in BIG:
    o=bpy.data.objects[n]; o.delta_scale=tuple(v*1.5 for v in o.delta_scale); print('BIG',n)
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
