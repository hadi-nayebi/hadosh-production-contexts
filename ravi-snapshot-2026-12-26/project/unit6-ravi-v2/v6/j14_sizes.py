"""FA-J14 (Unit 6 sizes): arrowheads read as cones, not balls (Hadi #29, FRAME-AUDIT-U6 row 6).
Measured at the main camera (0.195 u from the cluster): cone base 16 px, cone length 47 px, tip pin
sphere 14 px = the cone's width, so the tip reads as a ball. Fix, world-ratio on every key: head base
radius x1.35 (base ~21 px, base/length 0.45), pin sphere x0.55 (~8 px, half the head base) so the cone
is the tip and the pin is its point. Lengths, positions, colours untouched. Post-pass: rerun after any
geometry rebuild. Reason: a direction must read as a direction at the main distance."""
import bpy, sys, json, time
t0=time.time()
argv=sys.argv[sys.argv.index('--')+1:]; OUT=argv[0]
heads=[o for o in bpy.data.objects if o.name.startswith('Head | ') or o.name.endswith('• head')]
pins=[o for o in bpy.data.objects if o.name.startswith('Pin | ')]
def scale_keys(o,factors):
    ad=o.animation_data
    if not ad or not ad.action: return 0
    n=0
    for fc in ad.action.fcurves:
        if fc.data_path!='scale' or fc.array_index not in factors: continue
        f=factors[fc.array_index]
        for k in fc.keyframe_points:
            k.co[1]*=f; k.handle_left[1]*=f; k.handle_right[1]*=f; n+=1
        fc.update()
    for i,f in factors.items(): o.scale[i]*=f
    return n
nh=sum(scale_keys(o,{0:1.35,1:1.35}) for o in heads)
np_=sum(scale_keys(o,{0:.55,1:.55,2:.55}) for o in pins)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('J14 DONE heads',len(heads),'keys',nh,'pins',len(pins),'keys',np_,'secs',round(time.time()-t0,1))
