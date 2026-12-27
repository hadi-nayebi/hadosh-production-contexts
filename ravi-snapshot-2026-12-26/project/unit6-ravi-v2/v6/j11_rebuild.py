"""FA-J11/J12 (Unit 6 FILM_FRAME): rotate the whole unit by TURN^-1 about O_world, so the data frame
(size/history/speed) IS the world frame (kit/film_frame FILM_X/Y/Z); move the distant hub to
FAR_new = O - 1.023*d4, d4 = (-1,-1,+1)/sqrt3 (equal angle to size/history/speed, Hadi/Ravi A);
re-lay every shaft that started at the old FAR so its tail is the new FAR hub (tips, radii, colours
unchanged, length follows); add Hub empties (local O, common FAR); re-lay the dashed Axis rods through
the common hub along world X/Y/Z (their alpha keys untouched here; FA-J13 sets the timing).
Narration reason for the grid (FA-J13): the fleet arrows all start at the common origin and the words are
about the three axes those arrows share (f326-660, then the different three f634-1304), so the grid is
the common origin's grid, on while those arrows are the subject; no local grid in Unit 6 (the boatness
point is a tip, not a space the words open); the house fan also starts at the common origin, so the same
grid returns for 'take a copy back to the common origin' (f1630) to the end.
Every object except the old 'Origin grid' bake (deleted in FA-J13) is rotated: Unit 6 is a computer-space
scene, so picture = camera + geometry; rotating both keeps every screen position identical."""
import bpy, sys, json, math, time
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
from mathutils import Vector, Quaternion, Matrix
import u5geom as g
from kit import film_frame as ff
t0=time.time()
argv=sys.argv[sys.argv.index('--')+1:]; OUT=argv[0]
sc=bpy.context.scene
OW=g.W(g.O); FAR_OLD=g.W(g.FAR)
Q=g.TURN.inverted()
d4=Vector((-1.,-1.,1.)).normalized(); D=1.023
FAR_NEW=OW-D*d4
def rot(p): return OW+Q@(Vector(p)-OW)
rep=dict(OW=list(OW),FAR_old=list(FAR_OLD),FAR_new=list(FAR_NEW),d4=list(d4))
# sanity: old FAR maps onto the camera side; tips land at O + S*tip_local
rep['far_rot']=list(rot(FAR_OLD))
# 1) rotate every non-grid object about OW (location + rotation keys; parents: only Arrow base -> Head,
#    both rotated the same, matrix_parent_inverse adjusted below)
skip=lambda o: o.name.startswith('Origin grid')
nobj=nkeys=0
for o in bpy.data.objects:
    if skip(o): continue
    nobj+=1
    if o.parent is None:
        o.location=rot(o.location)
    if o.rotation_mode=='QUATERNION':
        o.rotation_quaternion=Q@o.rotation_quaternion
    elif o.rotation_mode!='AXIS_ANGLE':
        o.rotation_euler=(Q@o.rotation_euler.to_quaternion()).to_euler(o.rotation_mode)
    ad=o.animation_data
    if not ad or not ad.action: continue
    fcs={(c.data_path,c.array_index):c for c in ad.action.fcurves}
    if o.parent is None and ('location',0) in fcs:
        ks=[fcs[('location',i)].keyframe_points for i in range(3)]
        frames=sorted({k.co[0] for k in ks[0]})
        for f in frames:
            p=Vector([fcs[('location',i)].evaluate(f) for i in range(3)])
            q=rot(p)
            for i in range(3):
                kp=fcs[('location',i)].keyframe_points.insert(f,q[i],options={'FAST'}); kp.interpolation='LINEAR'; nkeys+=1
    if ('rotation_quaternion',0) in fcs:
        frames=sorted({k.co[0] for k in fcs[('rotation_quaternion',0)].keyframe_points})
        for f in frames:
            qq=Quaternion([fcs[('rotation_quaternion',i)].evaluate(f) for i in range(4)]).normalized()
            nq=Q@qq
            for i in range(4):
                kp=fcs[('rotation_quaternion',i)].keyframe_points.insert(f,nq[i],options={'FAST'}); kp.interpolation='LINEAR'; nkeys+=1
    elif ('rotation_euler',0) in fcs:
        frames=sorted({k.co[0] for k in fcs[('rotation_euler',0)].keyframe_points})
        for f in frames:
            e=[fcs[('rotation_euler',i)].evaluate(f) for i in range(3)]
            ne=(Q@Quaternion(Vector(e).to_track_quat('Z','Y')) if False else Q@__import__('mathutils').Euler(e,o.rotation_mode).to_quaternion()).to_euler(o.rotation_mode)
            for i in range(3):
                kp=fcs[('rotation_euler',i)].keyframe_points.insert(f,ne[i],options={'FAST'}); kp.interpolation='LINEAR'; nkeys+=1
    for c in ad.action.fcurves: c.update()
for o in bpy.data.objects:
    if o.parent is not None and not skip(o):
        o.matrix_parent_inverse=Matrix.Identity(4)  # parent rotated by same Q about OW: local frame follows
rep['rotated_objects']=nobj; rep['rotated_keys']=nkeys
# 2) re-lay shafts whose tail was the old FAR (now at rot(FAR_OLD)): tail -> FAR_NEW, far end fixed
def relay(o, tail_new):
    """Cylinder z 0..1 (or -1..1) object: keep the far end point and radius, move the near end."""
    bb=o.bound_box; z0=min(v[2] for v in bb); z1=max(v[2] for v in bb)
    ad=o.animation_data; fcs={(c.data_path,c.array_index):c for c in ad.action.fcurves} if ad and ad.action else {}
    def val(path,n,cur,f): return [fcs[(path,i)].evaluate(f) if (path,i) in fcs else cur[i] for i in range(n)]
    frames=range(sc.frame_start,sc.frame_end+1)
    for f in frames:
        loc=Vector(val('location',3,o.location,f)); scl=Vector(val('scale',3,o.scale,f))
        if ('rotation_quaternion',0) in fcs: qq=Quaternion(val('rotation_quaternion',4,o.rotation_quaternion,f)).normalized()
        else: qq=__import__('mathutils').Euler(val('rotation_euler',3,o.rotation_euler,f),o.rotation_mode).to_quaternion()
        if min(scl)<1e-7: continue
        p0=loc+qq@Vector((0,0,z0*scl.z)); p1=loc+qq@Vector((0,0,z1*scl.z))
        near,far=(p0,p1) if (p0-tail_new).length<(p1-tail_new).length else (p1,p0)
        v=far-tail_new; L=v.length
        if L<1e-9: continue
        zdir=v/L
        nq=Vector((0,0,1)).rotation_difference(zdir) if z0>=0 else Vector((0,0,-1)).rotation_difference(zdir)
        span=(z1-z0) if z0>=0 else (z1-z0)
        nloc=tail_new if z0>=0 else far  # z0=-1: loc is centre
        if z0<0: nloc=(tail_new+far)/2
        nscl=Vector((scl.x,scl.y,L/span))
        for i in range(3):
            for path,valv in (('location',nloc[i]),('scale',nscl[i])):
                if (path,i) in fcs:
                    kp=fcs[(path,i)].keyframe_points.insert(f,valv,options={'FAST'}); kp.interpolation='LINEAR'
        if ('rotation_quaternion',0) in fcs:
            for i in range(4):
                kp=fcs[('rotation_quaternion',i)].keyframe_points.insert(f,nq[i],options={'FAST'}); kp.interpolation='LINEAR'
    for c in fcs.values(): c.update()
    sc.frame_set(1); o.location=Vector(val('location',3,o.location,1))
shafts=[o for o in bpy.data.objects if o.name.startswith('Shaft | ') or o.name.endswith('• shaft') or o.name=='Mean • shaft']
done=[]
for o in shafts:
    sc.frame_set(2000 if 'House' in o.name or 'Mean' in o.name else 401)
    loc=o.matrix_world.translation
    if (loc-rot(FAR_OLD)).length<1e-3 or (loc-FAR_NEW).length<1.2:
        relay(o,FAR_NEW); done.append(o.name)
rep['shafts_relaid']=done
# 3) hubs
ff.hub('local',OW); ff.hub('common',FAR_NEW)
# 4) dashed axes through the common hub along world X/Y/Z (J65 pattern, span 1.5 L, 20 dashes)
L=sorted((Vector(g.tips[k])*g.S).length for k in g.names)[len(g.names)//2]
rep['L']=L
step=2*1.5*L/20
for j in range(3):
    a=Vector(ff.FILM_X if j==0 else ff.FILM_Y if j==1 else ff.FILM_Z)
    for i in range(-10,10):
        o=bpy.data.objects['Axis %d %d'%(j,i)]
        centre=FAR_NEW+a*((i+.5)*step)
        ad=o.animation_data
        if ad and ad.action:
            for c in list(ad.action.fcurves):
                if c.data_path in ('location','rotation_quaternion','rotation_euler','scale'):
                    ad.action.fcurves.remove(c)
        o.parent=None; o.location=centre; o.rotation_mode='QUATERNION'
        o.rotation_quaternion=Vector((0,0,1)).rotation_difference(a)
        bb=o.bound_box; span=max(v[2] for v in bb)-min(v[2] for v in bb)
        o.scale=(0.0030*L,0.0030*L,step*.55/span)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
rep['secs']=round(time.time()-t0,1)
json.dump(rep,open(OUT+'.j11.json','w'),indent=0,default=str)
print('J11 DONE',json.dumps({k:v for k,v in rep.items() if k!='shafts_relaid'},default=str)[:800])
print('RELAID',done)
