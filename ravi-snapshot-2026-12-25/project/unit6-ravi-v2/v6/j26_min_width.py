"""FA-J26: on-screen width floor 1.5 px for line cylinders (local bbox x,y in +-1, z 0..1) in the
wide pull-back / house landing, f1500-2346. Reason (Hadi #30, FRAME-AUDIT-U6 row 7-8): world-constant
radii fall to 0.06-0.16 px after the 10x dolly and render as dotted spray. Rule: radius =
max(baked radius, 0.75 px * depth(midpoint)/focal_px) per frame; lines already >=1.5 px untouched;
length, rotation, location, colour untouched. Post-pass: rerun after any geometry/camera rebuild."""
import bpy, sys, json, time
from mathutils import Vector
t0=time.time()
argv=sys.argv[sys.argv.index('--')+1:]; OUT=argv[0]; F0,F1=int(argv[1]),int(argv[2]); MINPX=float(argv[3]) if len(argv)>3 else 1.5
sc=bpy.context.scene; cam=sc.camera; FPX=cam.data.lens/cam.data.sensor_width*sc.render.resolution_x
def is_line(o):
    if o.type!='MESH' or o.name.startswith('Origin grid') or o.name.startswith('Drum '): return False
    bb=o.bound_box; xs=[v[0] for v in bb]; zs=[v[2] for v in bb]
    return abs(min(xs)+1)<1e-4 and abs(max(xs)-1)<1e-4 and abs(min(zs))<1e-4 and abs(max(zs)-1)<1e-4
lines=[o for o in bpy.data.objects if is_line(o)]
need={}
for f in range(F0,F1+1):
    sc.frame_set(f); ci=cam.matrix_world.inverted()
    for o in lines:
        M=o.matrix_world; s=o.scale
        if min(M.to_scale())<=1e-6 or o.hide_render: continue
        dep=-(ci@(M@Vector((0,0,.5)))).z
        if dep<=0: continue
        par=o.parent.matrix_world.to_scale().x if o.parent else 1.
        rmin=MINPX/2*dep/FPX/par
        if s.x<rmin or s.y<rmin:
            need.setdefault(o.name,{})[f]=(max(s.x,rmin),max(s.y,rmin))
changed=0
for n,fr in need.items():
    o=bpy.data.objects[n]
    if not o.animation_data: o.animation_data_create()
    if not o.animation_data.action: o.animation_data.action=bpy.data.actions.new(n+' action')
    act=o.animation_data.action
    for i in (0,1):
        fc=act.fcurves.find('scale',index=i)
        if fc is None:
            fc=act.fcurves.new('scale',index=i); fc.keyframe_points.insert(1,o.scale[i])
        lo,hi=max(1,F0-1),min(sc.frame_end,F1+1)
        orig={f:fc.evaluate(f) for f in range(lo,hi+1)}
        for f in range(lo,hi+1):
            v=fr[f][i] if f in fr else orig[f]
            k=fc.keyframe_points.insert(f,v,options={'FAST'}); k.interpolation='LINEAR'
        fc.update(); changed+=len(fr)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, copy=False)
rep=dict(lines=len(lines),objects_changed=len(need),frame_keys=changed,secs=round(time.time()-t0,1),
         objs={n:[min(fr),max(fr),len(fr)] for n,fr in need.items()})
json.dump(rep,open(OUT+'.j26.json','w'),indent=0)
print('J26 DONE',json.dumps({k:v for k,v in rep.items() if k!='objs'}))
