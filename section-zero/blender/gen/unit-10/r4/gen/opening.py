"""Unit 10 opening • apply to the linked, scored R3 scene before the speech conform.

This module acts on real camera, map and GEN bearings. It introduces no second
view or plate. Its clock remains the original continuous survey. The subsequent
conform keeps controls accessible as standard Blender keys.
"""
import bpy, math
from mathutils import Matrix, Vector as V, Quaternion
from bisect import bisect_right
from math import pi, radians, sin, cos
L=32.428406
F=1280*35/36
Z=V((0,0,1))

def ramp(x,a,b):
    s=max(0,min(1,(x-a)/(b-a)))
    return s*s*(3-2*s)

def curve(rows,t):
    if t<=rows[0][0]:return rows[0][1:]
    if t>=rows[-1][0]:return rows[-1][1:]
    k=bisect_right([p[0] for p in rows],t)-1
    def slope(i,j):
        if i<=0 or i>=len(rows)-1:return 0
        a,b,c=rows[i-1:i+2]
        l=b[0]-a[0];r=c[0]-b[0]
        s=(b[j]-a[j])/l;v=(c[j]-b[j])/r
        return 0 if s*v<=0 else 3*(l+r)/((2*r+l)/s+(2*l+r)/v)
    a,b=rows[k:k+2];h=b[0]-a[0];u=(t-a[0])/h
    return [v+(b[j]-v)*ramp(u,0,1)+h*u*(1-u)*((1-u)*slope(k,j)-u*slope(k+1,j)) for j,v in enumerate(a[1:],1)]

def rot(y,p,b):
    return (Matrix.Rotation(-radians(y),3,'Y') @ Matrix.Rotation(-radians(p),3,'X') @
            Matrix.Rotation(-radians(b),3,'Z')).to_quaternion()

def apply(scene,by,frame):
    scene.frame_set(1)
    camera=scene.camera
    road=by['Boat • One bearing']
    origin=road.matrix_world.translation.copy()
    rotation=road.matrix_world.to_quaternion()
    hub=by['Landmark | boat']
    atlas=by['ATLAS • English']
    def get(o,kind,index=0):return o.animation_data.action.fcurves.find(kind,index=index)
    def key(o,kind,t,value,index=-1):
        if kind.startswith('["'):o[kind[2:-2]]=float(value)
        elif index<0:setattr(o,kind,value)
        else:getattr(o,kind)[index]=value
        o.keyframe_insert(data_path=kind,frame=frame(t),index=index)
    def move_keys(o,start,stop,newstart,newstop,paths):
        a,b,c,d=[frame(t) for t in [start,stop,newstart,newstop]]
        for fc in o.animation_data.action.fcurves:
            if fc.data_path not in paths or (fc.data_path=='color' and fc.array_index!=3):continue
            for pt in fc.keyframe_points:
                if a-.1<=pt.co.x<=b+.1:
                    for v in (pt.co,pt.handle_left,pt.handle_right):v.x=c+(v.x-a)*(d-c)/(b-a)
            fc.update()
    def gate(o,begin,end):
        for p in ('hide_render','hide_viewport'):
            key(o,p,-12,True);key(o,p,begin,False);key(o,p,end,True)
    def alpha(o,pairs):
        for t,v in pairs:key(o,'color',t,v,3)
    # Weight control in the revised reading clock. Keep the true arrival for
    # the first 13 English directions. Reframe through the pole without the
    # old downward overshoot, then sweep to a side profile of the lifted hub.
    rail=[
        (-9.2,484.8,207.6,6.18,78,1,40),(-7.6,487,202,6.05,78,1,40),
        (-5,514,194,5.93,78,1,40),(-2.1,608,208,5.38,78,1,40),
        (0,679,253,4.58,78,1,40),(3,743,287,3.95,78,1,40),
        (6,825,287,8.80,84,3,31),(8,881,271,8.78,88,5,26),
        (9.5,925,256,8.63,90,6,23),(11.4,951,261,8.42,92,7,20),
        (14.1,971,279,8.11,93,7,17),(16.6,992,298,7.62,91.5,6,14),
        (18.5,992,316,6.83,87,5,10),(20.8,968,352,5.13,70,4.8,7),
        (23,926,394,3.17,48.5,3.9,3.8),(25.4,878,412,2.04,36,3.3,1.1),
        (27.6,843,418,1.68,32,3,0),(30,802,418,1.46,30,2.7,0),
        (32.1,746,405,1.34,29,2.6,0),(33.2,713,393,1.30,29,2.6,0),
        (34,701,380,1.29,29.5,2.9,0),(36,723,358,1.32,31,3,0),
        (38.8,752,357,1.35,32,3,0)]
    tip=origin+rotation@(Z*L)
    ch=[get(camera,'location',i) for i in range(3)]+[get(camera,'rotation_quaternion',i) for i in range(4)]
    scale=[get(atlas,'scale',i) for i in range(3)]
    traveller=[get(by['Word | English'],'location',i) for i in range(3)]
    shotlength=len(ch[0].keyframe_points);assert shotlength==5700,shotlength
    for n in range(round((61+14)*30)):
        t=n/30-14
        if t< -8.5:continue
        if t<=39:
            original=[f.keyframe_points[n].co.y for f in ch]
            p=V(original[:3]);q=Quaternion(original[3:]);q.normalize()
            x,y,d,yaw,pitch,bank=curve(rail,t)
            if t<6:
                d=-(q.inverted()@(tip-p)).z
            qto=rotation@rot(yaw,pitch,bank)
            qNew=q.slerp(qto,ramp(t,3,6))
            if qNew.dot(q)<0:qNew.negate()
            center=tip if t<=34 else by['R7 • Bearing reference'].matrix_world@V([f.evaluate(frame(t)) for f in traveller])
            wanted=center+qNew@V(((640-x)*d/F,(y-360)*d/F,d))
            u=ramp(t,-8.5,-5)*(1-ramp(t,34.35,36.85))
            newp=p.lerp(wanted,u)
            newq=q.slerp(qNew,u)
            if newq.dot(q)<0:newq.negate()
            for fc,v in zip(ch,[*newp,*newq]):fc.keyframe_points[n].co.y=v
        if 6<=t<60.5:
            # Independent shell and named hub. By the time the third label
            # lands the visible grid and cone tips lie beyond the silhouette.
            a=L+(26.02-L)*ramp(t,6,10.25)+1.53*ramp(t,16.8,25.8)+.54*ramp(t,40,49)-.54*ramp(t,56.65,60.45)
            for fc in scale:fc.keyframe_points[n].co.y=a
    for f in ch+scale:f.update()
    # This really is the same GEN local origin seen on the second pass.
    # Open a better angle on it first, then resolve the local coordinate
    # basis, focal scale and bearings well before we return to it.
    tilt=rot(67,-21,21)
    ident=Quaternion()
    for i in range(6*6,30*6+1):
        t=i/6;u=1-ramp(t,15.5,28)
        k=1+1.34*u
        key(hub,'scale',t,(k,)*3)
        for title in ('canoe','kayak','houseboat'):
            key(by['Tag | Fleet '+title],'scale',t,(1/k,)*3)
        key(hub,'rotation_quaternion',t,ident.slerp(tilt,u))
    grid=by['Local map | boat']
    for pt,(t,a) in zip(get(grid,'["grid_alpha"]').keyframe_points,
                        [(6.4,0),(8.45,.98),(16,1),(23,.54),(33,.63),(41,.78),(51,.76),(54,0)]):
        pt.co.y=a
    get(grid,'["grid_alpha"]').update()
    grid['grid_level']=1.
    # Fade back the contour map when the boat, grid and smaller arrows enter.
    # Never alter the actual mesh, chart texture or source assets.
    for part in ['wash','lines']:
        tree=by['Map of English | '+part].active_material.node_tree
        fc=next(f for f in tree.animation_data.action.fcurves if 'exposure' in f.data_path)
        for pt in fc.keyframe_points:
            if pt.co.x<frame(0):pt.co.y*=.013
            elif pt.co.x<frame(56):pt.co.y*=.31 if part=='lines' else .69
        for t,v in [(2.2,.018),(4.7,.43),(6.8,.88)]:
            fc.keyframe_points.insert(frame(t),v*(.29 if part=='lines' else .85))
        fc.update()
    # The audience needs to see the arrows before the fleet is named.
    # Dim the inactive ribs slightly, making room for the average.
    words=['kayak','canoe','houseboat']
    for o in list(hub.children):
        if o.name.startswith('Fleet | '):
            word=o.name.split('| ')[1].split(' ·')[0]
            c=tuple(o.color[:3]);v=1.8 if word in words else .83
            back=.52 if word in ('speedboat','galleon','carrack','trireme','yacht') else 1.
            for t,k in [(7.1,v),(13.3,v),(16.1,.66),(24,.75),(36,.75),(42,1),(47,back),(51,back),(53.4,1)]:
                for j,val in enumerate(c):key(o,'color',t,val*k,j)
    for w,xy in zip(words,[(-17,53),(0,-109),(77,-48)]):
        px=44
        for layer in ('Shade','Text'):
            obj=by[layer+' | Fleet '+w]
            for n,wanted in enumerate(xy):
                fc=get(obj,'location',n)
                pt=fc.keyframe_points[0]
                old=pt.co.y
                base=by['Text | Fleet '+w].location[n]
                pt.co.y=(wanted/px)+(old-base)
                if w=='canoe':
                    fc.keyframe_points[1].co.y=((14,73)[n]/px)+(old-base)
                    # Drift along the outside of the emerging cone, into the
                    # left negative space as the wide-angle track draws near.
                    fc.keyframe_points.insert(frame(45.2),((-49,44)[n]/px)+(old-base))
                    fc.keyframe_points.insert(frame(47.2),((-58,17)[n]/px)+(old-base))
                if w=='houseboat' and n==1:fc.keyframe_points[1].co.y-=29/px
                fc.update()
    # Fold all 13 bearing samples back into the origin in the average beat.
    # The 13 inherited return highlights are left intact for the later passage.
    study=bpy.data.collections.new('10A • Boat and boatness')
    scene.collection.children.link(study)
    def dot(name,parent,rgb,r):
        o=bpy.data.objects.new('Lift | '+name,by['boat | origin 0'].data)
        study.objects.link(o);o.parent=parent;o.rotation_mode='QUATERNION';o.visible_shadow=False
        o.color=(*rgb,0);o.scale=(r,)*3
        return o
    fleet=[o for o in hub.children if o.name.startswith('Fleet | ') and o.type=='CURVE']
    for index,arrow in enumerate(fleet):
        path=[V(p.co[:3]) for p in arrow.data.splines[0].points]
        word=arrow.name.split('| ')[1].split(' ·')[0]
        start=13.04+.075*((index*7)%13)
        stop=14.38+.018*index
        o=dot('Gather '+word,hub,(1.42,1.05,.47),.0095)
        gate(o,start,stop+.15)
        alpha(o,[(start,0),(start+.26,.9),(stop-.1,.9),(stop+.15,0)])
        for i in range(20):
            t=start+(stop-start)*i/19
            f=(len(path)-1)*(1-ramp(t,start,stop));k=min(int(f),len(path)-2)
            key(o,'location',t,path[k].lerp(path[k+1],f-k))
    # Delay the average sweep until “average direction”, and name its tip
    # on “boatness”. Restore the plain word in the counterfactual comparison.
    for part in ('shaft','head'):
        o=by['The mean we named · '+part]
        move_keys(o,11,14,14.48,16.44,{'location','scale','rotation_quaternion','hide_render','hide_viewport','color'})
        for j in (0,1):
            f=get(o,'scale',j)
            prior=f.keyframe_points[-1].co.y
            for v in f.keyframe_points:v.co.y*=1.72
            f.keyframe_points.insert(frame(24.),prior)
            f.update()
        for k in get(o,'color',3).keyframe_points:
            if abs(k.co.x-frame(31.2))<1:k.co.x=frame(33.24)
        get(o,'color',3).update()
    for typ in ('Text','Shade'):
        o=by[typ+' | Boatness tip']
        move_keys(o,14,15,16.35,16.91,{'color','hide_render','hide_viewport'})
        move_keys(o,32,33.6,33.03,33.89,{'color','hide_render','hide_viewport'})
        o=by[typ+' | Home']
        # Arc the word around the outside of the cone while the illustrated
        # yacht recedes. A straight interpolation would cross the active shaft.
        for axis in (0,1):
            f=get(o,'location',axis)
            f.keyframe_points.remove(f.keyframe_points[2])
            for t,x,y in [(1.88,-105,48),(3.02,0,44),(4.18,80,8),(5.54,68,-37),(7.84,0,-52)]:
                f.keyframe_points.insert(frame(t),o.location[axis]+(x+144,y-52)[axis]/56)
            f.update()
        mx=1 if typ=='Text' else .84
        alpha(o,[(10,1*mx),(13.5,.62*mx),(15.3,.31*mx),(17.8,.31*mx),(20.75,mx)])
    # Draw the short cyan difference head-to-tail precisely on “plus ness”.
    # The true position of boatness and all later ride samples remain fixed.
    for part in ('shaft','head'):
        o=by['The carried ending · '+part]
        a,b=frame(21),frame(22.5);c,d=frame(28.92),frame(30.28)
        for fc in o.animation_data.action.fcurves:
            if fc.data_path=='color' and fc.array_index!=3:continue
            for pt in fc.keyframe_points:
                u=pt.co.x
                if u<a-.1 or u>frame(31.7):continue
                for h in (pt.co,pt.handle_left,pt.handle_right):
                    v=h.x
                    if u<=b+.05:h.x=c+(v-a)*(d-c)/(b-a)
                    else:h.x=d+(v-b)*(frame(31.7)-d)/(frame(31.7)-b)
            fc.update()
    for typ in ('Text','Shade'):
        move_keys(by[typ+' | Suffix'],21.4,22.6,29.85,30.95,{'color','hide_render','hide_viewport'})
    # Keep the same shell highly legible as the carrier crosses the surface.
    # Four true sections on the local tangent give a depth cue, followed by
    # a short widening ripple at penetration. All contours are camera-independent.
    skin=28.09
    material=by['boat | origin 0'].data.materials[0]
    for j,(r,w) in enumerate([(.052,.0026),(.125,.0016),(.249,.0011),(.438,.0010)]):
        count=128
        name='Lift | Surface latitude '+str(j+1)
        m=bpy.data.curves.new(name,'CURVE');m.dimensions='3D';m.bevel_depth=w;m.bevel_resolution=2
        spl=m.splines.new('POLY');spl.points.add(count)
        for k,p in enumerate(spl.points):
            a=2*pi*k/count
            p.co=(r*cos(a),r*sin(a),0,1)
            p.radius=.82+.18*cos(a*3)
        m.materials.append(material)
        o=bpy.data.objects.new(name,m);study.objects.link(o);o.parent=road
        o.visible_shadow=False;o.rotation_mode='QUATERNION'
        o.color=(.12,.83,.84,0)
        gate(o,48.8+j*.19,54.95)
        alpha(o,[(48.8+j*.19,0),(51.3,.12/(1+.32*j)),(53.11,.20/(1+.25*j)),(53.71+.16*j,.67/(1+.48*j)),(54.95,0)])
        for t,k in [(48,.84),(52.2,.96),(53.4,1.),(54.9,1.8)]:
            z=math.sqrt((skin+.002)**2-(r*k)**2)
            key(o,'location',t,(0,0,z));key(o,'scale',t,(k,)*3)
        for t,b in [(48.8+j*.19,.02),(50.85+j*.19,1.)]:key(m,'bevel_factor_end',t,b)
    scene.frame_set(1)
    scene['opening_revision']='10 R4 • 13 bearings → boatness, boat → ness → shell'
    print('R4 opening',len(fleet),'local bearings. Optical continuity preserved at inherited handoff.')
