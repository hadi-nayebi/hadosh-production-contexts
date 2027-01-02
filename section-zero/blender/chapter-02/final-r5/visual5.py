"""Shared physical specimens, the individual and the group, and the two repeat comparisons."""
import bpy
from mathutils import Vector as V
import numpy as np
import revise4 as R, materials as m, r4data as D, wood5
from timeline5 import F
from animate import vector,visible
from arrows import orient

def before(s):
    wood5.install(s)
    # A sample is identified by where we got it. Its material is still unknown.
    for tag,title,color in [('wood','cabin',(.262,.68,1.)),('brick','villa',(1.,.496,.23)),('stone','wall C',(.72,.87,.96))]:
        def part(n):return s.objects['Sample | '+tag+' | '+n]
        label=part('label')
        label.data=label.data.copy()
        label.data.body=title
        if tag=='stone':R.disable(label)
        for n,k in [('broad',.4),('end',.22),('upper',.73),('label',1)]:
            for j,c in enumerate(color):part(n).color[j]=c*k
        for n in ('texture','light'):R.disable(part(n))
    R.alpha(s.objects['Sample | brick | label'],[(205.6,1),(206.45,0),(216.1,0)])

def after(s):
    O=s.objects
    s.frame_set(F(255.6))
    H=V(R.H)
    def homes(n):
        i=D.HOMES.index(n)
        return [O['arrow/home.'+n+'/'+k]for k in ('head','shaft')]+[O['Type | word '+n]]+[O['Home %02d | '%i+k]for k in ('line','detail','gold','rim')]
    for n in D.GROUPS['wood']:
        for o in homes(n):
            if n!='cabin':R.alpha(o,[(236.59,.99),(237.44,.26),(242.63,.26),(243.42,.99)])
        halo=O['Material | around kind '+n]
        if n!='cabin':R.alpha(halo,[(236.59,.8),(237.44,.18),(242.63,.18),(243.42,.78)])
        label=O['Material | '+n]
        if n!='cabin':R.alpha(label,[(236.59,1),(237.44,.25),(242.63,.25),(243.42,1)])
    halo=O['Material | around kind cabin']
    for j in range(3):R.edit(halo,'scale',j,[(236.8,.00222),(237.67,.0037),(238.33,.0029),(242.02,.0029),(243.4,.00222)])
    for n in ('average of 4','wood','around mean of 4','center Mean of words | wood'):
        R.alpha(O['Material | '+n],[(258.31,1),(259.13,0),(267.,0)])
    for name in ('head','shaft'):
        o=O['arrow/step.wood/'+name]
        R.alpha(o,[(258.31,1),(259.23,.28),(266.46,.28),(267.14,1.)])
    R.alpha(O['Material | average of 12'],[(257.,1),(266.44,1),(267.13,0)])
    for tag,ink,who,offset,align,a,b,d,e in (
      ('stone',m.STONE,'castle',(-28,-21),'RIGHT',259.65,261.23,262.83,263.18),
      ('brick',m.BRICK,'villa',(37,-52),'LEFT',263.63,264.31,265.27,265.68)):
        end=266.89
        center=O['Mean of words | '+tag]
        dest=center.matrix_world.translation.copy()
        direction=dest-H
        for n in D.GROUPS[tag]:
            for i,o in enumerate(homes(n)):
                base=R.get(o,'color',3,F(a));finish=R.get(o,'color',3,F(267.15))
                R.alpha(o,[(a,base),(a+.42,.99),(b,.95),(d,.38 if i<2 else .82),(266.51,.38 if i<2 else .82),(267.15,finish)])
            pt=O['Material | R4 point '+n]
            if n==who:
                m.caption(s,pt,ink,who,a,end,offset,align,39)
                m.ring(s,pt,ink,who+' source',a,d-.17,.00262,.92)
            dot=m._new(s,'average '+n,O['Mean light | wood'].data,'Drawing')
            dot.color=(*m.CREAM,1)
            dot.scale=(.00085,)*3
            R.show(dot,b,d+.17)
            m.keys(dot,'color',3,[(b,0.),(b+.12,1.),(d,1.),(d+.16,0.)])
            times=list(range(F(b),F(d)+1))
            pos=pt.matrix_world.translation.copy()
            vector(dot,'location',times,[pos.lerp(dest,float(R.ease(u))) for u in np.linspace(0,1,len(times))])
        m.ring(s,center,ink,tag+' center',d-.28,end,.0029,1.)
        for part in ('shaft','head'):
            o=m._new(s,tag+' step '+part,O['arrow/step.wood/'+part].data,'Drawing')
            o.color=(*m.CREAM,1.)
            o.rotation_mode='QUATERNION';o.rotation_quaternion=orient(direction,None)
            R.show(o,b+.12,end)
            m.keys(o,'color',3,[(b+.12,0),(b+.35,.99),(end-.35,.99),(end,0)])
            times=list(range(F(b+.12),F(d)+1))
            grow=[.03+.97*float(R.ease(t)) for t in np.linspace(0,1,len(times))]
            shaft=part=='shaft'
            vector(o,'scale',times,[(.000265 if shaft else .00123,)*2+(((direction.length-.0031) if shaft else .0031)*u,) for u in grow])
            if shaft:o.location=H
            else:vector(o,'location',times,[H+direction*u for u in grow])
        label=O['Evidence | '+tag+' | label']
        R.alpha(label,[(259.2,0),(e-.16,0),(e+.1,1),(266.35,1),(266.69,0)])
    # Blender independently interpolates rotation, length and position. On a
    # retime the old frames land between new ones. Resolve the cap constraint
    # on every output tick where a dwelling is moving in the comparison.
    for n in D.HOMES:
        head,shaft=[O['arrow/home.'+n+'/'+k] for k in ('head','shaft')]
        frames=range(F(196.0),F(226.0)+1)
        loc=np.array([[R.get(head,'location',j,f)for j in range(3)] for f in frames])
        joints=np.asarray([R.get(head,'scale',2,f)for f in frames])
        radii=np.linalg.norm(loc-np.asarray(R.H),axis=1)
        last=None;rots=[]
        for v in loc-np.asarray(R.H):
            last=orient(v,last);rots.append(list(last))
        rots=np.array(rots)
        for o in (head,shaft):
            init=np.array([R.get(o,'rotation_quaternion',j,frames[0])for j in range(4)])
            r=rots if init@rots[0]>=0 else -rots
            for j in range(4):R.replace(o,'rotation_quaternion',j,frames[0],frames[-1],frames,r[:,j])
        R.replace(shaft,'scale',2,frames[0],frames[-1],frames,radii-joints)
    wall_study(s)

def wall_study(s):
    """Let the viewer inspect four actual pieces before naming the material."""
    from mathutils import Quaternion,Matrix
    from math import radians, sin, pi
    O=s.objects
    s.frame_set(F(231.2))
    cam=s.camera; pose=cam.matrix_world.normalized()
    depth=-(pose.inverted()@V(R.H)).z*.81
    px=depth*cam.data.sensor_width/(1280*cam.data.lens)
    def point(x,y):
        return pose@V(((x-640+1280*cam.data.shift_x)*px,(360-y+1280*cam.data.shift_y)*px,-depth))
    # Adjacent pairs come from the corresponding elevations, in reading order.
    for j,(n,x,y,x1) in enumerate([('hut',116,506,669),('bungalow',1163,507,891),
                                  ('cottage',116,616,780),('cabin',1163,620,1002)]):
        a=228.73+j*.57
        b=a+1.36
        start=point(x,y); place=point(x1,105); finish=point(819,111)
        eye=(pose.translation-place).normalized()
        right=(pose.to_3x3()@V((0,1,0))).cross(eye).normalized()
        front=Matrix((right,eye.cross(right),eye)).transposed().to_quaternion()
        hub=m._new(s,'wall from '+n,None,'Drawing')
        hub.rotation_mode='QUATERNION'
        times=list(range(F(a),F(235.53)+1));poses=[];points=[];scales=[]
        for f in times:
            t=(f-1)/30
            u=float(R.ease((t-a)/(b-a)));v=float(R.ease((t-234.49)/1.04))
            q=start.lerp(place,u).lerp(finish,v)
            if x<640:
                # Pass below the labels, then rise beside the group.
                tx=1-(1-u)**2.7
                ty=u**1.38
                q=point(x+(x1-x)*tx,y+(105-y)*ty).lerp(finish,v)
            else:
                q+=pose.to_3x3()@V((-55*px*sin(pi*u),72*px*sin(pi*u),0))
            points.append(q)
            yaw=-25.+(j-1.5)*3.-11.*(t-a)/(235.53-a)
            poses.append(front@Quaternion((1,0,0),radians(17+3*u))@Quaternion((0,1,0),radians(yaw)))
            scales.append((px*(.05+.86*u)*(1.-.36*v),)*3)
        vector(hub,'location',times,points)
        vector(hub,'rotation_quaternion',times,poses)
        vector(hub,'scale',times,scales)
        for k in ('broad','end','upper','outline','texture','light'):
            src=O['Evidence | wood | '+k]
            part=m._new(s,n+' wall '+k,src.data,'Drawing')
            part.parent=hub
            part.color=tuple(src.color[:3])+(1.,)
            R.show(part,a,235.54)
            grain=k in ('texture','light')
            t0=231.61+.48*j if grain else a
            m.keys(part,'color',3,[(t0,0),(t0+(.62 if grain else .33),1),(234.66,1),(235.49,0)])
        for k in ('line','rim','gold','detail'):
            draw=O['Home %02d | '%D.HOMES.index(n)+k]
            R.alpha(draw,[(a-.25,.99),(a+.5,.46),(234.39,.46),(235.21,.99)])
    # Neutral material faces stay at equal scale during the weight comparison.
    # Give the two samples a clear shared turn as their thickness comes into view.
    for tag in ('wood','brick'):
        block=O['Sample | '+tag+' | equal volume']
        frames=list(range(F(197.47),F(205.)+1));rots=[]
        for f in frames:
            t=(f-1)/30
            u=float(R.ease((t-197.68)/3.63));v=float(R.ease((t-201.31)/3.62))
            q=Quaternion([R.get(block,'rotation_quaternion',i,f) for i in range(4)])
            rots.append(tuple((q@Quaternion((0,1,0),radians(-19*(u-v)))).normalized()))
        for i,vals in enumerate(zip(*rots)):
            R.replace(block,'rotation_quaternion',i,frames[0],frames[-1],frames,vals)
