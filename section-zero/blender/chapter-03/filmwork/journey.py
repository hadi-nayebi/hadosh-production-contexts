"""One optical path from the English meaning to the common origin and back."""
import bpy, json, math, pathlib
from mathutils import Vector as V, Matrix, Quaternion
from math import radians as rad
import space09 as s
import fleet, grammar, bundles, surface, definition
from rail09 import pchip
P=pathlib.Path(__file__).parent
X,Y,Z=s.X,s.Y,s.Z
G='12 • The inward journey'
obj=bpy.data.objects
sec=lambda f:(f-1)/30
def change(ob,attr,f,val,index=-1):
    if index>=0: getattr(ob,attr)[index]=val
    else: setattr(ob,attr,val)
    ob.keyframe_insert(data_path=attr,frame=f,index=index)
def clip_future(ob,fields,at=2395):
    if ob.animation_data and ob.animation_data.action:
        for c in ob.animation_data.action.fcurves:
            if c.data_path not in fields:continue
            if c.data_path=='color' and c.array_index!=3:continue
            for p in list(c.keyframe_points)[::-1]:
                if p.co.x>at:c.keyframe_points.remove(p,fast=True)
            c.update()
def retire(ob,a,b):
    alpha=ob.color[3]
    clip_future(ob,{'hide_render','hide_viewport','color'})
    for k in ('hide_render','hide_viewport'):
        change(ob,k,2395,False)
        change(ob,k,b,True)
    for f,v in [(2395,alpha),(a,alpha),(b,0.)]:
        change(ob,'color',f,v,3)
def continuation():
    sc=s.sc; sc.frame_set(2395)
    for ob in list(sc.objects):
        if ob.name.startswith(('Concept | ','English • mean · ')) and ob.type=='MESH':
            hero=ob.name.startswith('Concept | boat · ')
            retire(ob,2790 if hero else 2398,2820 if hero else 2457)
            if hero:
                size=ob.scale.copy()
                loc=ob.location.copy()
                head=ob.name.endswith('head')
                change(ob,'scale',2395,size)
                if head:change(ob,'location',2395,loc)
                for f,v in [(2480,.50),(2540,.394),(2750,.32)]:
                    if head:
                        change(ob,'location',f,loc*v)
                        change(ob,'scale',f,size*v)
                    else:
                        change(ob,'scale',f,V((size.x*v,size.y*v,size.z+.22357*(1-v))))
        if ob.name.startswith('Yacht | traveller | '):retire(ob,2480,2520)
    hull=obj['Yacht | traveller']
    for k,v in [('scale',(94,)*3),('location',(-57,132,3))]:
        change(hull,k,2395,getattr(hull,k).copy())
        change(hull,k,2460,v)
    for k in ('Text','Shade'):
        ob=obj[k+' | Home']
        retire(ob,2790,2820)
        change(ob,'delta_location',2395,V())
        change(ob,'delta_location',2450,V((-81,90,0))/obj['Tag | Home']['pixel_size'])
    for ob in [obj['Warm origin']]+[obj['Lantern | '+str(i)] for i in range(6)]:
        v=ob.scale.copy()
        for f,hidden in [(2395,False),(2815,True),(5390,False)]:
            for attr in ('hide_render','hide_viewport'):change(ob,attr,f,hidden)
        for f,m in [(2395,1),(2585,.56),(2814,.001),(3500,.001),(5390,.001),(5540,.21),(5810,.22),(6250,.5)]:
            change(ob,'scale',f,v*m)

def animate(data):
    cam=s.cam; sc=s.sc; B=data['B']; O=s.O; L=(B-O).length
    sc.frame_set(2394);q0=cam.rotation_quaternion.copy();src=[]
    for f in (2393,2394,2395):
        sc.frame_set(f);src.append([f,*cam.location,*cam.rotation_quaternion])
    keys=[];frames=[]
    def knot(f,point,q,d,x=640,y=360):
        if hasattr(q,'to_quaternion'):q=q.to_quaternion()
        pos=point+q@V(((640-x)*d/s.F,(y-360)*d/s.F,d))
        keys.append((f,pos,q))
    for f,d,x,y,a in [(2428,8.91,648,330,.50),(2476,6.25,625,343,1.4),(2540,4.6,620,355,2.4),(2650,4.12,617,358,3.8),(2750,3.8,620,355,5.0)]:
        knot(f,B,Quaternion(Z,rad(a))@q0,d,x,y)
    R=grammar.R
    path=[[2750,L],[2770,L],[2810,32.125],[2900,30.5],[3060,27.2],[3150,22.0],[3270,15.8],[3390,9.8],[3540,4.68],[5250,4.68],[5540,0.]]
    def along(f):
        return O+(B-O)*(pchip(path,f)[0]/L)
    follow=s.obj('Guide | one inward bearing',None,G)
    for f in list(range(2750,5540,5))+[5540]:change(follow,'location',f,along(f))
    for f,d,x,y,yaw,pitch in [(2830,4.35,645,374,-33,-3),(2900,4.8,650,380,-28,-7),(3050,4.8,650,380,-22,-8),(3150,4.8,650,380,-17,-6),(3270,5.1,655,388,-19,-7),(3390,5.55,648,396,-21,-8),(3540,5.8,590,412,-23,-8),(3750,5.65,584,408,-25,-9),(4040,5.45,590,400,-27,-10),(4430,5.3,610,406,-30,-10),(4800,5.2,600,405,-32,-11),(5230,5.05,580,420,-35,-11)]:
        knot(f,along(f),R@grammar.view(yaw,pitch),d,x,y)
    # Target positions in the word atlas. Its X axis is the physical boat bearing.
    for f,eye,target in [(5340,(7.12,1.48,6.16),(4.0,1.0,.1)),(5410,(4.2,3.5,5),(1.85,3.38,.61)),(5510,(3.08,1.6,4.9),(.44,.58,.1)),(5620,(1.76,-1.,8.6),(0,0,0)),(5740,(1.8,-1.6,10.3),(.25,.32,0)),(5840,(2.5,-.55,10.9),(2.,3.25,.55)),(5940,(6.7,4.12,8.7),(7.5,6.7,-2.1)),(6060,(15.6,4.43,8.9),(17.4,4.62,-2.3)),(6160,(23,7.39,9.33),(24.9,6.26,-.5)),(6250,(28.7,8.7,13.7),(29.6,8.9,5.95)),(6350,(30,9.2,15.4),(30.2,9.35,7.14))]:
        mat=(V(eye)-V(target)).to_track_quat('Z','Y').to_matrix()
        keys.append((f,bundles.world(eye),(bundles.basis()@mat).to_quaternion()))
    canoe=bundles.node('word:canoe')
    for f,depth,x,y,yaw in [(6450,6.38,522,380,-.8),(6640,6.06,512,377,2),(6850,5.9,509,376,3.3)]:
        knot(f,canoe,bundles.basis()@Matrix.Rotation(rad(yaw),3,'Y'),depth,x,y)
    prev=Quaternion(src[-1][-4:])
    for f,p,q in keys:
        if q.dot(prev)<0:q.negate()
        src.append([f,*p,*q]);prev=q.copy()
    # Retain the inherited sample at 2395 and its sign. The PCHIP segments
    # carry that velocity into the authored shot and can be re-timed locally.
    for f in sorted(set(range(2396,6851,3))|{a[0] for a in keys}|{6850}):
        v=pchip(src,f);q=Quaternion(v[3:]).normalized()
        change(cam,'location',f,V(v[:3])); change(cam,'rotation_quaternion',f,q)
    for c in cam.animation_data.action.fcurves:
        for k in c.keyframe_points:
            if k.co.x>=2395:k.interpolation='LINEAR'
    return follow
def fly(data,follow):
    cyan=s.color('#62efed',1.47)
    arrow=s.arrow('Guide | borrowed step',G,follow,s.zero,data['d'],cyan,.005,.026,.010)
    fleet.envelope(arrow,[(2780,0),(2790,1),(3480,1),(3540,0),(5260,0),(5330,1),(5630,1),(5700,0)])
    for label,f,span,z in [('boat',3114,92,22),('invention',3220,96,15.8),('idea',3340,96,9.8)]:
        p=s.O+grammar.R@V((0,0,z))
        a=s.obj('Family | '+label,None,G,None,p)
        s.title('Family | '+label,label,a,s.zero,*map(sec,[f,f+18,f+span-19,f+span]),(48,100),G,s.pale,42)
        k=s.dot('Family junction | '+label,G,a,s.zero,'#ffca82',.029)
        fleet.envelope([k],[(f,0),(f+24,1),(f+span-30,1),(f+span,0)])
    for word,c,shift in [('canoe','#ffca72',(63,55)),('kayak','#73e9d5',(-12,55))]:
        p=bundles.node('word:'+word)
        a=s.obj('Back out | '+word,None,'59 • Definition',None,p)
        s.title('Outward | '+word,word,a,s.zero,*map(sec,[6235,6265,6340,6375]),shift,'59 • Definition',s.color(c),41)
        sh=s.stick('Straight bearing | '+word,'59 • Definition',s.hub,s.zero,p-s.O,c,.008)
        fleet.envelope([sh],[(5730,0),(5910,.75),(6370,.8),(6460,0)])
    # Roots meet exactly. Read the physical suffix only after the noun example has settled.
    s.title('Common return','common origin',s.hub,s.zero,*map(sec,[5530,5565,5735,5780]),
            (128,-45),G,s.pale,36)
    s.title('Ending at origin','-ness',follow,s.zero,*map(sec,[5510,5540,5645,5680]),
            (-76,70),G,cyan,38)
    last=obj['Back out | canoe']
    return last

def build():
    continuation()
    data=fleet.build()
    print('fleet ready',flush=True)
    follow=animate(data)
    last=fly(data,follow)
    surface.build(data,follow)
    definition.build(follow,last)
    grammar.build(step=fleet.SPEC['step'])
    print('grammar ready',flush=True)
    bundles.build(5310,6850,unfold=45)
    print('bundles ready',flush=True)
    sc=s.sc
    sc.frame_end=6850

    for f in (2495,2558,2577,2615,2758,2790):
        sc.frame_set(f)
        print('native mean error',f,fleet.check_apices(data),flush=True)
    assert len(bpy.data.scenes)==1 and len(bpy.data.cameras)==1
    assert not any(m.camera for m in sc.timeline_markers)
