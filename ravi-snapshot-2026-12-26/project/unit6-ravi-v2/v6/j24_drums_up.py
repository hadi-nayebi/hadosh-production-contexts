"""FA-J24: lift the three drums (all 'Drum *' objects) by one world-Z offset so their rims clear the
fleet heads/pins by >=8 px while the camera holds (f97-777). Pure world translation of every location key
(no parents); rotation/scale/colour keys untouched. Reason: drums were set at the cluster's depth from a
screen layout (b11_drum_world.py) and sat on the speedboat/longship balls (G11 A pairs #0-#3, Hadi #26).
World Z projects to screen-up here (+0.01 u = 42.6 px up, 1 px sideways at f401)."""
import bpy, sys, json, time
t0=time.time()
argv=sys.argv[sys.argv.index('--')+1:]; OUT=argv[0]; DZ=float(argv[1])
obs=[o for o in bpy.data.objects if o.name.startswith('Drum ')]
assert len(obs)==105 and all(o.parent is None for o in obs)
n=0
for o in obs:
    fc=o.animation_data.action.fcurves.find('location',index=2)
    assert fc is not None
    for k in fc.keyframe_points:
        k.co[1]+=DZ; k.handle_left[1]+=DZ; k.handle_right[1]+=DZ; n+=1
    fc.update(); o.location[2]+=DZ
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, copy=False)
print('J24 DONE objects',len(obs),'keys',n,'dz',DZ,'secs',round(time.time()-t0,1))
