"""End of the neighborhood lesson. Build on the saved R6 world before changing its clock.

The size ruler is the size bearing extended on both sides. The canoe grows out of
the existing hull sections, using the same drawing data, in every appearance.
"""
from math import pi,cos,sin
import numpy as np
import bpy
from mathutils import Vector as V, Quaternion as Q
from stage6 import (s,O,cam,C,curve,tab,vals,R,F,smooth,visible,channel,vector,m,
                    ink,gold,cream,pale,arrows,motion)
from illustrate6 import caption as original_caption,fade
SPORT=(.31,1.,.47)
SIZE=(.18,.83,.95)
CARGO=(1.,.315,.60)
COLD=(.27,.63,.96)
PLANK=(1.,.61,.25)
ELEMENT='Closing map • '
def caption(*args,**kwargs):
    # Separate late labels from the retired R6 material overlays.
    ob=original_caption(*args,**kwargs)
    ob.name=ELEMENT+"word "+ob.data.body
    return ob

def make(name,d=None,p=None):
    o=bpy.data.objects.new(ELEMENT+name,d)
    bpy.data.collections['Drawing'].objects.link(o)
    o.parent=p
    if d is None:o.empty_display_size=.001
    return o

def rig(start,stop,loc,name,anchor=None,depth=.116):
    # Project camera-facing lettering/drawings into world coordinates without parenting
    # anything to the camera. Real anchors take their depth from their own 3D point.
    a,b=F(start),F(stop)
    frames=np.arange(a,b+1)
    dt=(frames-1)/30
    i=frames-_first
    z=np.full(len(i),depth)
    if anchor is not None:
        points=np.broadcast_to(np.asarray(anchor),(len(i),3))
        z=np.einsum('ij,ij->i',points-_eye[i],_fwd[i])
    scale=z*_unit[i]
    ref=_eye[i]+z[:,None]*_fwd[i] if anchor is None else points
    P=make(name)
    P.rotation_mode='QUATERNION'
    x,y=loc(dt) if callable(loc) else loc
    if anchor is None:x,y=x-640,360-y
    pos=ref+_right[i]*(x*scale)[:,None]+_up[i]*(y*scale)[:,None]
    vector(P,'location',frames,pos)
    vector(P,'rotation_quaternion',frames,_rot[i])
    vector(P,'scale',frames,np.repeat(scale[:,None],3,1))
    return P

def shapes(parent,name,paths,color,a,b,width=.9,alpha=1.,rise=.24,fall=.25):
    d=bpy.data.curves.new(ELEMENT+name,'CURVE')
    d.dimensions='3D'
    d.resolution_u=1;d.bevel_resolution=1;d.bevel_depth=width;d.use_fill_caps=True
    d.materials.append(O['Type | pair hut'].active_material)
    for points in paths:
        sp=d.splines.new('POLY')
        sp.points.add(len(points)-1)
        for v,pt in zip(sp.points,points):
            v.co=(*pt,1.) if len(pt)==3 else (*pt,0.,1.)
    o=make(name,d,parent);o.color=(*color,1)
    fade(o,a,b,alpha,rise,fall)
    return o

def mesh(parent,name,verts,tri,color,a,b,alpha=1.,rise=.31,fall=.3):
    d=bpy.data.meshes.new(ELEMENT+name)
    d.from_pydata(verts,[],tri);d.update()
    d.materials.append(O['Type | pair hut'].active_material)
    o=make(name,d,parent);o.color=(*color,1)
    fade(o,a,b,alpha,rise,fall)
    return o

def roundpath(x,y,rx,ry=None,start=0,stop=2*pi,n=42):
    ry=rx if ry is None else ry
    return [(x+rx*cos(t),y+ry*sin(t))for t in np.linspace(start,stop,n)]

def boat(p,n,a,b,amount,shade,xrot=-.20,yrot=-.115):
    h=make(n+' • hull',p=p)
    h.rotation_euler=(xrot,yrot,0)
    if callable(amount):
        fs=np.arange(F(a),F(b)+1);arr=amount((fs-1)/30)
        vector(h,'scale',fs,np.repeat(arr[:,None],3,axis=1))
    else:h.scale=(amount,)*3
    for k,col in [('rim',shade),('line',pale),('gold',gold),('detail',(.34,.65,.88))]:
        key='Wire boat | '+n+' | '+k if n=='galleon' else 'Recall drawing | '+n+' • '+k
        ob=make(n+' • '+k,O[key].data,h)
        ob.color=(*col,1);fade(ob,a,b,1,.3,.25)
    return h

def recall():
    # Let the hull change with the question. The original voice held houseboat
    # longer. Only the matching drawings and their captions change their marks.
    for ob in O:
        house=ob.name in ('Recall word | houseboat','Recall word | house') or ob.name.startswith('Recall drawing | houseboat • ')
        cutter=ob.name=='Type | cutter hull' or ob.name.startswith('cutter | ')
        if not (house or cutter) or not ob.animation_data or not ob.animation_data.action:continue
        for fc in ob.animation_data.action.fcurves:
            if fc.data_path not in ('color','hide_render','hide_viewport'):continue
            for k in fc.keyframe_points:
                t=(k.co.x-1)/30
                if (house and 276.8<t<280.3) or (cutter and 279.9<t<280.6):
                    advance=28 if t>=279 else 14
                    k.co.x-=advance
                    k.handle_left.x-=advance
                    k.handle_right.x-=advance
            fc.update()

def patrol():
    # Keep the original cutter at its mast. A running light circles a pair of buoys.
    a,b=281.12,285.02
    p=rig(a,b,(1034,405),'patrol course')
    for x in [-53,53]:
        paths=[[(x-6,0),(x-2,13),(x+2,13),(x+6,0),(x-6,0)],
               [(x-4,7),(x+4,7)],[(x,13),(x,20)],[(x-12,-5),(x+12,-5)],
               [(x-6,-10),(x+6,-10)]]
        shapes(p,'channel marker',paths,pale,a,b,1.18,.88)
    dashes=[]
    for v in range(36):
        dashes.append(roundpath(0,0,124,51,v*pi/18,(v+.54)*pi/18,5))
    shapes(p,'patrol loop',dashes,COLD,a,b,1.28,.77)
    lamp=make('patrol light',p=p)
    fs=np.arange(F(a),F(b)+1);dt=(fs-1)/30
    angle=pi - 2*pi*smooth(dt,a+.1,b-.12)
    vector(lamp,'location',fs,np.column_stack((124*np.cos(angle),51*np.sin(angle),np.full(len(dt),3.))))
    shapes(lamp,'light outline',[roundpath(0,0,8)],COLD,a,b,1.5)
    shapes(lamp,'beacon',[roundpath(0,0,2)],cream,a,b,2.9)

def race():
    # The boat names travel with their original drawings as the bows clear one finish.
    a,b=285.29,290.32
    for name,early,late,x1,x2 in [('kayak',285.60,289.54,941.,1097.),('canoe',285.87,289.94,940.,1084.)]:
        ob=O['Recall mount | '+name]
        f=np.arange(F(a),F(b)+1);idx=f-_first
        t=(f-1)/30
        z=-tab(ob,'location',f)[:,2]
        pos=(x1-640+(x2-x1)*smooth(t,early,late))*z*_unit[idx]
        R.replace(ob,'location',0,f[0],f[-1],f,pos)
    p=rig(a,b,(1165,258),'race finish',depth=.070)
    # Checker flag and two waterline marks align to one finish, behind the two racers.
    faces=[];verts=[]
    for j in range(4):
        for k in range(6):
            if (j+k)%2==0:
                x=k*7.;y=165.+j*7.
                i=len(verts)
                verts.extend([(x,y,0),(x+7,y,0),(x+7,y+7,0),(x,y+7,0)])
                faces.append((i,i+1,i+2,i+3))
    mesh(p,'finish pennant',verts,faces,cream,a,b)
    marks=[[(0,153),(0,197)],[(0,165),(42,165),(42,193),(0,193)]]
    marks += [[(0,146-14*i),(0,139-14*i)] for i in range(21) if i not in (7,8,9,10,11)]
    shapes(p,'shared finish',marks,cream,a,b,1.06,.81)

def shipping():
    # Keep the illustrated carrack aloft. One sealed crate changes hands between two harbors.
    a,b=290.86,296.01
    p=rig(a,b,(212,469),'harbors')
    for x,side in [(-126,1),(126,-1)]:
        line=[[(x-30*side,-14),(x+31*side,-14),(x+31*side,-22),(x-30*side,-22),(x-30*side,-14)],
              [(x-20*side,-23),(x-20*side,-31)],[(x+20*side,-23),(x+20*side,-31)],
              [(x-29*side,-14),(x-26*side,16),(x-16*side,16),(x-13*side,-14)],
              [(x-30*side,16),(x-30*side,24),(x-21*side,30),(x-12*side,24),(x-12*side,16),(x-30*side,16)],
              [(x-30*side,24),(x-12*side,24)],[(x-27*side,4),(x-15*side,4)]]
        shapes(p,'harbor tower',line,pale,a,b,1.15)
    line=[[(i,-26),(i+10,-26)] for i in range(-89,93,16)]
    shapes(p,'crossing',line,CARGO,a,b,1.1,.82)
    crate=make('crate',p=p)
    fs=np.arange(F(a),F(b)+1);t=(fs-1)/30
    u=smooth(t,291.53,294.53)
    vector(crate,'location',fs,np.column_stack((-112+224*u,1+30*np.sin(u*pi),np.full(len(t),3))))
    line=[[(-13,-13),(13,-13),(13,13),(-13,13),(-13,-13)], [(-12,-12),(12,12)],[(12,-12),(-12,12)],
          [(-13,13),(-7,18),(19,18),(13,13)],[(13,-13),(19,-8),(19,18)]]
    shapes(crate,'freight',line,gold,a,b,1.25)

def ruler():
    # Use the unit vector of the actual size concept in the measured view. Both pairs use
    # exactly this 3D axis and the same two positions, without assigning invented scores.
    a,b=296.64,310.92
    d=vals(O['arrow/concept.size/head'],'location',F(300))-C
    sh=O['arrow/concept.size/shaft'].data
    axis=make('borrowed direction')
    axis.location=V(C);axis.rotation_mode='QUATERNION';axis.rotation_quaternion=arrows.orient(d,None)
    axis['reference']='arrow/concept.size/head'
    spans=[(-2.18,-.052),(1.06,2.14)]
    for lo,hi in spans:
        count=round((hi-lo)/.073)
        for j in range(count):
            x=lo+(hi-lo)*j/count
            rod=make('size dash',sh,axis)
            rod.location.z=x*np.linalg.norm(d);rod.scale=(.00445,.00445,.042)
            rod.color=(*SIZE,1)
            fade(rod,a+.32*abs(x)/2.5,b,.84,.27,.4)
    for j,mul in enumerate((-1.775,1.65)):
        pt=C+mul*d
        p=rig(a,b,(0,0),'size tick',anchor=pt)
        shapes(p,'register',[[(1,13),(-1,-13)]],SIZE,a+.25,b,1.9)
        shapes(p,'projection',[[(-.1,y),(-.1,y+6)]for y in range(23,60,13)],pale,a+.25,b,1.08,.61)
        word=['canoe','galleon'][j]
        start=298.28 if j==0 else 299.98
        end=303.99
        sh=SPORT if not j else gold
        hull=rig(start,end,(0,112 if not j else 137),'compare '+word,anchor=pt)
        view=boat(hull,word,start,end,1.17 if not j else 2.24,sh)
        m.keys(view,'rotation_euler',1,[(start,-.28),(start+1.4,-.10),(end,.10)])
        caption(p,word,sh,start,end,44,offset=(0,-45,1))
        start=304.08 if not j else 304.92
        word=['hut','palace'][j]
        mount=rig(start,b,(0,73),'compare '+word,anchor=pt)
        target=make(word,p=mount)
        target.scale=(1.86,1.86,.39) if j==0 else (2.65,2.65,.59)
        m.keys(target,'rotation_euler',1,[(start,.24),(start+2.1,.09),(b,-.14)])
        for k,c in [('rim',(.24,.40,.51)),('line',pale),('gold',gold),('detail',(.39,.63,.82))]:
            data=O[f'Home {3-j:02d} | '+k].data
            ob=make(word+' • '+k,data,target);ob.color=(*c,1)
            fade(ob,start,b)
        caption(p,word,cream,start,b,44,offset=(0,-45,1))
    p=rig(a,b,(857,334),'size label')
    caption(p,'size',SIZE,297.42,b,46)
    cursor=make('axis to origin',O['Mean light | wood'].data)
    fs=np.arange(F(306.45),F(309.04)+1);t=(fs-1)/30
    dist=1.65*(1-smooth(t,306.53,307.81))+.98*smooth(t,307.88,308.99)
    vector(cursor,'location',fs,C+dist[:,None]*d)
    cursor.scale=(.024,)*3;cursor.color=(*cream,1)
    fade(cursor,306.45,309.04,1,.18,.17)

def install():
    global _eye,_right,_up,_fwd,_rot,_unit,_first
    _first=F(276.2)
    fs=np.arange(_first,F(324.77)+2)
    _eye=tab(cam,'location',fs)
    _rot=tab(cam,'rotation_quaternion',fs,4)
    basis=np.array([Q(q).normalized().to_matrix()for q in _rot])
    _right,_up,_fwd=basis[:,:,0],basis[:,:,1],-basis[:,:,2]
    lens=curve(cam.data,'lens',0)
    _unit=cam.data.sensor_width/(1280*np.array([lens.evaluate(int(f)) if lens else cam.data.lens for f in fs]))
    for o in list(O):
        if o.name.startswith(('Type | group ','Type | family ','Type | intro age','Type | intro speed',
                            'Type | intro water','Type | intro glass','Type | intro size',
                            'Family bracket | ','Reading | ','Comparison | ')):
            R.disable(o)
    recall()
    patrol()
    race()
    shipping()
    ruler()
    ending()

def canoe_surface(hull,a,b):
    # Build the sides directly from the approved canoe's rim, center strake and keel.
    rim=O['Recall drawing | canoe • rim'].data.splines[0].points
    line=O['Recall drawing | canoe • line'].data.splines
    outer=np.array([p.co[:3]for p in rim])
    front=outer[:7]
    middle=np.array([front[0]]+[p.co[:3]for p in line[1].points]+[front[-1]])
    base=outer[6:17][::-1]
    far=np.array([p.co[:3]for p in line[0].points])
    # A denser longitudinal sampling leaves the ink and ribs just above the boards.
    def board(tag,hi,lo,col):
        pts=[];faces=[]
        def sample(u,v):
            def interp(path):
                U={7:[0,1,2,3,4,5,6],9:[0,1/3,1,2,3,4,5,17/3,6],
                   11:[0,1/3,2/3,1,2,3,4,5,16/3,17/3,6]}[len(path)]
                return np.array([np.interp(u,U,column) for column in path.T])
            p=(1-v)*interp(hi)+v*interp(lo)
            return tuple(p+[0,0,-.64])
        for u in np.linspace(0,6,37):
            for v in [0.,.5,1.]:
                i=len(pts)
                pts.append(sample(u,v))
                if i>=3 and i%3:
                    faces.extend([(i-4,i-3,i-1),(i-1,i-3,i)])
        mesh(hull,tag,pts,faces,col,a,b,1,.65)
        return sample
    board('opposite strake',far,base,(.21,.079,.015))
    for j,(upper,lower,rgb) in enumerate([(front,middle,(.65,.285,.083)),(middle,base,(.49,.16,.035))]):
        sample=board('canoe planks',upper,lower,rgb)
        for color,offset in [((.17,.049,.008),.24),((1.,.57,.185),.62)]:
            paths=[]
            for u0,u1 in [(.14,1.63),(1.57,3.38),(3.41,5.78)]:
                pts=[]
                for u in np.linspace(u0,u1,41):
                    v=offset+.09*sin(8*u+j)+.075*sin(11*u)
                    pts.append(np.array(sample(u,v))+[0.,0.,.29])
                paths.append(pts)
            shapes(hull,'wood grain',paths,color,a+.18,b,.20,.98,.52)
    # A hand-laid grain knot between ribs, on the brighter near-side plank.
    knot=lambda u,v:(1-v)*((1-u)*front[2]+u*front[3])+v*((1-u)*middle[3]+u*middle[4])
    shapes(hull,'grain knot',[[knot(.48+.13*cos(u),.5+.17*sin(u)) for u in np.linspace(0,2*pi,37)]],(.20,.055,.012),a+.25,b,.23,.98)

def light():
    # Limit emphasis to the spoken ideas. Store and restore the original alpha
    # on both sides of the edit, including partial visibility during growth.
    active={'size':319.01,'wood':318.26,'sport':319.58}
    fs=np.arange(F(296.37),F(324.53)+1)
    t=(fs-1)/30
    for n in motion.CONCEPTS:
        shade=.135-.046*smooth(t,310,312)
        if n in active:
            tx=active[n]
            shade+=(1-shade)*smooth(t,tx,tx+.27)
        if n=='size':
            shade=np.maximum(shade,1.-.875*smooth(t,311.04,311.66))
        if n=='boat':
            shade=shade*(1.-smooth(t,317.3,317.65))
        w=1.-smooth(t,296.37,297.34)*(1.-smooth(t,323.52,324.53))*(1.-shade)
        for part in ['head','shaft']:
            ob=O['arrow/concept.'+n+'/'+part]
            alpha=tab(ob,'color',fs,4)[:,3]
            R.replace(ob,'color',3,fs[0],fs[-1],fs,alpha*w)
            if n=='size':
                c=np.array([.13,.86,1.])
                for j in range(3):
                    y=np.array([R.get(ob,'color',j,int(f))for f in fs])
                    u=smooth(t,297.,297.6)*(1.-smooth(t,310.68,311.5))
                    R.replace(ob,'color',j,fs[0],fs[-1],fs,y+(c[j]-y)*u)
    # Defer the wider vocabulary until the last four directions have landed.
    for o in O:
        if not o.name.startswith('Type | end '):continue
        fc=curve(o,'color',3)
        if not fc or fc.range()[0]<F(321) or fc.range()[0]>F(324.35):continue
        # Preserve original handles after this single short replacement.
        tt=324.04 if o.data.body in ('boat','wood','sport','size') else 323.63
        pts=fc.keyframe_points
        for k in reversed(range(len(pts))):
            if pts[k].co.x<F(324.52):pts.remove(pts[k],fast=True)
        fc.update()
        for x,y in [(tt,0.),(324.43,1.)]:
            pts.insert(F(x),y).interpolation='LINEAR'
        fc.update()

def ending():
    light()
    a,b=311.25,317.90
    plate=rig(a,b,lambda t:(191+7*smooth(t,312,315),346.-5*smooth(t,311.5,316)),'race canoe close-up')
    hull=boat(plate,'canoe',a,b,lambda t:1.40+.71*smooth(t,311.4,314.7)-.27*smooth(t,315.6,317.95),SPORT)
    m.keys(hull,'rotation_euler',0,[(a,-.22),(314,-.08),(316,.08),(b,.03)])
    m.keys(hull,'rotation_euler',1,[(a,-.19),(314,-.08),(b,.14)])
    for obj in list(hull.children):
        final=gold if obj.name.endswith('gold') else (1.,.755,.448) if obj.name.endswith('rim') else (.97,.66,.375) if obj.name.endswith('line') else (.39,.125,.025)
        for j in range(3):m.keys(obj,'color',j,[(313.19,obj.color[j]),(314.55,final[j])])
    canoe_surface(hull,313.21,b)
    caption(plate,'canoe',cream,a+.15,317.36,45,offset=(0,-122,4))
    # Preserve the canoe's measured offset within the boat family while the
    # camera orbits. The four named bearings remain independent, linked 3D nodes.
    colors={'canoe':cream,'wood':PLANK,'size':SIZE,'sport':SPORT}
    moments={'canoe':317.43,'wood':318.26,'size':319.01,'sport':319.58}
    for word,start in moments.items():
        stop=324.04
        frames=np.arange(F(start),F(stop)+1)
        t=(frames-1)/30
        head=O['arrow/concept.'+('boat' if word=='canoe' else word)+'/head']
        pts=tab(head,'location',frames)
        if word=='canoe':
            L=V(motion.L-C)
            local=V(np.asarray(motion.M['boats']['canoe'])-C).normalized()
            oriented=np.array([L.rotation_difference(V(v-C))@local for v in pts])
            pts=C+oriented*np.linalg.norm(pts-C,axis=1)[:,None]
            qlast=None;rotations=[]
            for d in oriented:
                qlast=arrows.orient(d,qlast)
                rotations.append(tuple(qlast))
            for part in ['head','shaft']:
                ref=O['arrow/boat.canoe/'+part]
                obj=make('measured canoe '+part,ref.data)
                obj.rotation_mode='QUATERNION'
                obj.color=(*cream,1.)
                obj['source']='r2/motion/measurements.json • boats.canoe'
                vector(obj,'rotation_quaternion',frames,rotations)
                if part=='head':vector(obj,'location',frames,pts)
                else:obj.location=V(C)
                obj.scale=(.036,.036,.103) if part=='head' else (.0094,.0094,motion.RADIUS-.103)
                fade(obj,start,stop,1,.26,.45)
        # Each label backs away from its own bearing, including the orbital handoff.
        idx=frames-_first
        x=np.einsum('ij,ij->i',pts-C,_right[idx])
        y=np.einsum('ij,ij->i',pts-C,_up[idx])
        length=np.hypot(x,y)
        ox=77*x/length;oy=(53 if word=='canoe' else 39)*y/length
        tag=rig(start,stop,(ox,oy),'tip '+word,anchor=pts)
        caption(tag,word,colors[word],start,stop,44,start=.24)
        glow=make('follow '+word,O['Mean light | wood'].data)
        u=smooth(t,start,start+.36)
        vector(glow,'location',frames,C+(pts-C)*u[:,None])
        glow.scale=(.026,)*3;glow.color=(*cream,1)
        fade(glow,start,start+.55,1,.09,.18)
