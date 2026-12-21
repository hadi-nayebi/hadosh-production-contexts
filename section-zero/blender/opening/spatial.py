"""Carry the same size/history map out of the tabletop and into the terminal."""
from motifs import *
import transition,move,maproom,plane,lattice,purpose,portal,focus
from math import asin,atan2,pi,hypot
def prior(s):
    initial=set(bpy.data.objects)
    transition.build(s)
    s.frame_set(4145)
    keep=set()
    for o in set(bpy.data.objects)-initial:
        if o.type in ('MESH','FONT','CURVE') and o.matrix_world.to_scale().length>.001 and not o.hide_render:
            a=o
            while a and a not in initial:keep.add(a);a=a.parent
    for o in list(set(bpy.data.objects)-initial-keep):
        bpy.data.objects.remove(o,do_unlink=True)
    for o in list(keep)+[s.camera]:
        if o.animation_data:o.animation_data_clear()
    for mat in bpy.data.materials:
        if mat.node_tree and mat.node_tree.animation_data:mat.node_tree.animation_data_clear()
    for a in list(bpy.data.actions):
        if not a.users:bpy.data.actions.remove(a)
    s.frame_set(1)
    print('Kept',len(keep),[o.name for o in keep if o.type=='EMPTY' and not o.name.startswith(('Length |','Word |','Vector |','Head |','Map pin |'))])
    move.volume(s)
    small=bpy.data.objects['Ink | smaller']
    scl(small,(20,tuple(small.scale)),(33,0))
    for nm in ['Tag | RECENT','Tag | EARLIER','Tag | SIZE']:
        off(bpy.data.objects[nm],22,15)
    for nm in ['B035 | Speedboat coordinates','B035 | Tether','Leader | houseboat','Leader | carrack','B027 | Compass cap','Grid • size and history']:
        o=bpy.data.objects[nm]
        if 'coordinates' in nm:off(o,8,1)
        elif nm=='B035 | Tether':scl(o,(23,tuple(o.scale)),(47,0))
        elif 'Leader' in nm:off(o,23,24)
        elif 'Grid' in nm:scl(o,(53,1),(88,(1,.19,.05)),(94,0))
        else:off(o,75,17)

def build(s):
    prior(s)
    p=group('04.01    /   Size, history and speed')
    lattice.build(p)
    lesson(p)
    reserve_lanes(s)
    focus.optics(s)
    # The world is held still as the camera travels through it.
    old=set(bpy.data.objects)
    portal.build(s,1788,1908)
    for o in set(bpy.data.objects)-old:o['background']=True

import speedstudy
D=move.DIST
S,C=sin(move.SLOPE),cos(move.SLOPE)
# The cutter is introduced only when all vessels have received their third value.
XY=dict(maproom.XY)
hx,hy=XY['houseboat']
# Rotate the horizontal base on a circle. The slight change of elevation
# keeps the two projected arrows visibly separate, without changing magnitude.
hh=hypot(hx,hy)
angle=atan2(hy,hx)+.148
XY['cutter']=(hh*cos(angle),hh*sin(angle))
Z=dict(longship=1.075,kayak=.560,canoe=.256,coracle=-.219,runabout=-.442,
       speedboat=1.024,trireme=-.375,carrack=.766,galleon=.323,yacht=.178,hovercraft=-.122,
       houseboat=-.62,cutter=-.59)
# A clear margin along the front is reserved for the physical examples.
WORD=dict(longship=(-.77,1.125),kayak=(-1.22,.741),canoe=(-1.501,.414),
          coracle=(-1.665,-.183),runabout=(-1.884,-.612),
          speedboat=(.852,1.175),trireme=(.838,-.409),carrack=(1.415,.871),
          galleon=(1.855,.442),yacht=(2.014,.102),hovercraft=(1.866,-.282),
          houseboat=(.423,-1.016),cutter=(.944,-.71))
FOLD=dict(longship=(-1.932,.893),kayak=(-1.932,.57),canoe=(-1.932,.247),
          coracle=(-1.932,-.076),runabout=(-1.932,-.399),
          trireme=(2.219,1.00),carrack=(2.464,.689),galleon=(2.408,.378),
          yacht=(2.408,.067),hovercraft=(2.408,-.244))
def projected(x,y,z):
    w=D/(D+C*y-S*(z-1.30))
    return Vector((x*w,(S*y+C*(z-1.3))*w))
def position(x,y,scale):
    return Vector((scale*x,scale*y*S-D*C*(1-scale),1.30+scale*y*C+D*S*(1-scale)))
def at(f,k):
    z=lattice.lift(f)+.004*(1-speedstudy.eased(f,1,66))
    if k in ('speedboat','houseboat'):return z+speedstudy.height(f,k)-lattice.lift(f)
    lag=tuple(Z).index(k)*4
    return z+Z[k]*speedstudy.eased(f,530+lag,567+lag)

def stem(p,k):
    O=bpy.data.objects
    if k=='cutter':
        maproom.XY[k]=XY[k]
        a,b,c=maproom.pointer(p,k,576,maproom.tone(k,'line','#F8C886'))
        dot=maproom._dot(p,k,bpy.data.materials['Map | '+k+' | line'])
        maproom.SLOTS[k]=(*WORD[k],.615)
        label=maproom._letter(p,k,584)[0]
        for ob in [a,b,c,dot,label]:ob.animation_data_clear()
        c.scale=(1,1,1);on(dot,582,9)
    else:
        a,b,c,dot,label=[O[title+' | '+k] for title in ['Vector','Length','Head','Map pin','Word']]
    return a,b,c,dot,label

def dress(k):
    active=k in ('houseboat','speedboat')
    end=k in ('houseboat','cutter')
    colors={True:['#006956','#005549','#006956','#FFF3CD'],False:['#A64B20','#783614','#A64B20','#FFF3CD']}
    first=colors[k=='houseboat'] if active else ['#8B785C','#826E55','#ECDDBE','#574A38']
    up=first.copy()
    up[0]=('#64EFCC' if k=='houseboat' else '#FFB052') if active else '#839D94'
    neutral=['#FFE4AE','#A66E3C','#FFF0CE','#2D2620']
    emphasis=['#62FAD4','#94F9D3','#006453','#FFFCEA'] if end else ['#91A69E','#927E5F','#D9CCB0','#4E4639']
    for i,part in enumerate(['line','edge','tablet','ink']):
        material=bpy.data.materials['Map | '+k+' | '+part]
        base=tuple(material.node_tree.nodes['Body'].inputs[0].default_value)
        wait=active and i in [1,2,3]
        maproom.grade(material,[(15,base),(95,first[i]),(130,first[i]),(176,up[i]),(511 if wait else 501,up[i]),
              (512 if wait else 557,neutral[i]),(904,neutral[i]),(941,emphasis[i])])
def liftword(p,k):
    a,b,c,dot,word=stem(p,k)
    dress(k)
    active=k in ('houseboat','speedboat')
    for ob in [a,dot,word]:
        for sub in ob.children_recursive:
            if sub.visible_shadow:
                key(sub,'visible_shadow',18,True,'CONSTANT')
                key(sub,'visible_shadow',19,False,'CONSTANT')
    x,y=XY[k];w=maproom.SLOTS[k][2]
    orig=word.location.copy()
    end=position(*WORD[k],.738)
    start=Vector((0,0,0))
    if k!='cutter':
        frames=list(range(1,98,4))+[97]
        if active:
            frames+=list(range(128,191,2))+list(range(213,261,2))+[240]+list(range(264,303,2))+list(range(330,369,2))
        for f in sorted(set(frames)):
            u=move.ease(min(1,(f-1)/96))
            slide=speedstudy.eased(f,11 if k=='carrack' else 31 if k=='trireme' else 16,78 if not active else 87)
            if active:
                sx=1.597
                sy=projected(x,y,at(f,k))[1]
                if k=='speedboat':sy+=.180*(1-speedstudy.eased(f,213,240))
                else:
                    sx=-.704+2.301*speedstudy.eased(f,218,256)
                    sy-=.165*(1-speedstudy.eased(f,260,287))
                sy=max(-1.244,sy)
            else:sx,sy=FOLD[k]
            q=.755 if active else .678
            start=position(sx,sy,.745)
            key(word,'location',f,orig.lerp(start,slide),'LINEAR')
            key(word,'rotation_euler',f,(.457+(lattice.VIEW-.457)*u,0,0),'LINEAR')
            key(word,'scale',f,(1+slide*(q-1),)*3,'LINEAR')
        if k=='trireme':
            loc(word,(500,start),(540,position(1.310,.575,.745)),(575,position(.803,.006,.745)),(610,end))
        else:loc(word,(516,start),(603,end))
        scl(word,(516,q),(603,.774))
    else:
        word.location=end;word.rotation_euler.x=lattice.VIEW;scl(word,(586,0),(607,.774))
    frames=[1,36,66,97]+list(range(128,191,2))+[213,240,264,302,330,368,517,616]
    if active:frames+=list(range(213,241,2))+list(range(264,303,2))+list(range(330,369,2))
    else:frames+=list(range(530,617,3))
    for f in sorted(set(frames)):
        if f==1 and k!="cutter":
            for ob,attr in [(a,"location"),(a,"rotation_euler"),(b,"scale"),(c,"location"),(dot,"location"),(dot,"rotation_euler")]:
                key(ob,attr,1,tuple(getattr(ob,attr)),"LINEAR")
            continue
        origin=lattice.lift(f)+.004*(1-speedstudy.eased(f,1,66))
        z=at(f,k)
        length=Vector((x,y,z-origin)).length
        key(a,'location',f,(0,0,origin),'LINEAR')
        key(a,'rotation_euler',f,(0,-atan2(z-origin,hypot(x,y)),atan2(y,x)),'LINEAR')
        key(b,'scale',f,(length-.091,1,1),'LINEAR')
        key(c,'location',f,(length-.096,0,0),'LINEAR')
        key(dot,'location',f,(x,y,z-.005),'LINEAR')
        key(dot,'rotation_euler',f,(lattice.VIEW*speedstudy.eased(f,23,96),0,0),'LINEAR')
    # Narrow tethers distinguish nearby tips and leave the arrowheads legible.
    tip=projected(x,y,1.30+Z[k])
    dx,dy=Vector(WORD[k])-tip
    t=max(.001,1-min(w*.5/max(.0001,abs(dx)),.094/max(.0001,abs(dy))))
    a0=Vector((x,y,Z[k]+1.30))
    if t>.10:
        endp=position(tip.x+t*dx,tip.y+t*dy,.751)
        arm=empty('B039 | Fine leader '+k,a0,p)
        rod(arm,'Filament | '+k,(0,0,0),endp-a0,.004,bpy.data.materials['Map | '+k+' | line']).visible_shadow=False
        on(arm,597,15)
    if k=='cutter':on(a,560,29)
    if k not in ('houseboat','cutter'):
        scl(b,(901,(length-.091,1,1)),(940,(length-.091,.78,.78)))
    else:
        scl(b,(901,(length-.091,1,1)),(940,(length-.091,1.41,1.41)))


def lesson(p):
    for k in XY:liftword(p,k)
    speedstudy.build(p)
    purpose.build(p)
    plane.snapshot(p,704,2)

def reserve_lanes(s):
    """One smooth detour per crossing on the way to the resting positions."""
    lanes={
        'galleon':[(10,0,0),(21,0,11),(39,0,11),(49,0,0)],
        'trireme':[(40,0,0),(60,0,-44),(65,0,-44),(78,0,0),
                   (313,0,0),(350,32,0),(496,32,0),(513,25,6),(526,0,6),(540,0,0)],
        'carrack':[(493,0,0),(513,0,18),(526,0,18),(547,0,0)],
        'speedboat':[(24,0,0),(43,0,-15),(47,0,-15),(64,105,-15),(70,100,-10),
                     (96,26,0),(128,32,0),(155,6,16),(217,6,16),(240,0,0),
                     (321,0,0),(350,-12,0),(492,-12,0),(511,-12,-12),(518,-12,-12),(530,0,0)]}
    # Offsets use the 1280 x 720 reference frame. Recover world units at
    # the current depth. The camera and physical geometry never move here.
    previous=s.frame_current
    for name,poses in lanes.items():
        word=bpy.data.objects['Word | '+name]
        for i,((a,x,y),(b,u,v)) in enumerate(zip(poses,poses[1:])):
            frames=[b] if (x,y)==(u,v) else range(a+(i>0),b+1)
            for f in frames:
                s.frame_set(f)
                cam=s.camera.matrix_world.normalized()
                depth=-(cam.inverted() @ word.matrix_world.translation).z
                per_pixel=depth*s.camera.data.sensor_width/(1280*s.camera.data.lens)
                t=speedstudy.eased(f,a,b)
                d=Vector((x+(u-x)*t,-y-(v-y)*t,0.0))*per_pixel
                word.delta_location=word.parent.matrix_world.to_3x3().inverted() @ cam.to_3x3() @ d
                word.keyframe_insert('delta_location',frame=f,group='Label clearance')
        for fc in word.animation_data.action.fcurves:
            if fc.data_path=='delta_location':
                for kf in fc.keyframe_points:kf.interpolation='LINEAR'
    s.frame_set(previous)
