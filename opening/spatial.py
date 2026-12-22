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
        elif nm=='Leader | carrack':fade(o,3,19)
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
Z=dict(longship=1.075,kayak=.560,canoe=.256,coracle=-.219,runabout=-.382,
       speedboat=1.024,trireme=-.375,carrack=.766,galleon=.323,yacht=.178,hovercraft=-.122,
       houseboat=-.62,cutter=-.59)
# A clear margin along the front is reserved for the physical examples.
WORD=dict(longship=(-.77,1.125),kayak=(-1.22,.741),canoe=(-1.501,.414),
          coracle=(-1.665,-.183),runabout=(-1.884,-.555),
          speedboat=(.852,1.175),trireme=(.838,-.409),carrack=(1.415,.871),
          galleon=(1.855,.442),yacht=(2.014,.102),hovercraft=(1.866,-.282),
          houseboat=(.423,-1.016),cutter=(.944,-.71))
def projected(x,y,z):
    w=D/(D+C*y-S*(z-1.30))
    return Vector((x*w,(S*y+C*(z-1.3))*w))
def position(x,y,scale):
    return Vector((scale*x,scale*y*S-D*C*(1-scale),1.30+scale*y*C+D*S*(1-scale)))
# The reference plane stays fixed. The order follows the arc around the
# origin, starting at lower left and ending next to the houseboat.
CLIMB=('runabout','coracle','canoe','kayak','longship','carrack',
       'galleon','yacht','hovercraft','trireme','cutter')
def departure(k):
    return 530+5*CLIMB.index(k)
def at(f,k):
    z=lattice.lift(f)+.004*(1-speedstudy.eased(f,1,66))
    if k in ('speedboat','houseboat'):return z+speedstudy.height(f,k)-lattice.lift(f)
    begin=departure(k)
    return z+Z[k]*speedstudy.eased(f,begin,begin+32)

def stem(p,k):
    O=bpy.data.objects
    if k=='cutter':
        maproom.XY[k]=XY[k]
        a,b,c=maproom.pointer(p,k,576,maproom.tone(k,'line','#F8C886'))
        dot=maproom._dot(p,k,bpy.data.materials['Map | '+k+' | line'])
        maproom.SLOTS[k]=(*WORD[k],.615)
        label=maproom._letter(p,k,584)[0]
        for ob in [a,b,c,dot,label]:ob.animation_data_clear()
        c.scale=(1,1,1)
        on(dot,departure(k)-1,7)
    else:
        a,b,c,dot,label=[O[title+' | '+k] for title in ['Vector','Length','Head','Map pin','Word']]
    return a,b,c,dot,label

# A pale tint evokes each hull. Saturated color belongs to the comparison.
HUES={
    'canoe':'#81E2C1', 'kayak':'#93DDE6','longship':'#F6BAD2',
    'coracle':'#F1DB8C','runabout':'#98BFFF','speedboat':'#FFBB85',
    'galleon':'#FFA78A','yacht':'#8CD7FF','hovercraft':'#FF9FAD',
    'houseboat':'#78E1CC','cutter':'#91D7F3','carrack':'#FFCE8E',
    'trireme':'#D4B5F9'}
def dress(k):
    active=k in ('houseboat','speedboat')
    end=k in ('houseboat','cutter')
    colors={True:['#006956','#005549','#006956','#FFF3CD'],False:['#A64B20','#783614','#A64B20','#FFF3CD']}
    first=colors[k=='houseboat'] if active else ['#8B785C','#8C806B','#C5C1A9','#34362E']
    up=first.copy()
    up[0]=('#64EFCC' if k=='houseboat' else '#FFB052') if active else '#839D94'
    neutral=[HUES[k],'#A66E3C','#FFF0CE','#2D2620']
    if end:
        accent,tile=('#64FFC4','#005B41') if k=='houseboat' else ('#79F6F6','#075769')
        emphasis=[accent,accent,tile,'#FFFEDE']
    else:
        # Dim the others in linear light while retaining their hue differences.
        soft=tuple(.39*c+.055 for c in h.color(HUES[k])[:3])+(1.,)
        emphasis=[soft,'#927E5F','#D9CCB0','#4E4639']
    for i,part in enumerate(['line','edge','tablet','ink']):
        material=bpy.data.materials['Map | '+k+' | '+part]
        base=tuple(material.node_tree.nodes['Body'].inputs[0].default_value)
        wait=active and i in [1,2,3]
        maproom.grade(material,[(15,base),(95,first[i]),(130,first[i]),(176,up[i]),(511 if wait else 501,up[i]),
              (512 if wait else 557,neutral[i]),(904,neutral[i]),(941,emphasis[i])])
def depth_witness(p,k):
    # Each brief dotted plumb line connects a tip to its original XY
    # location. It thins in place, retaining the same height as the tip.
    x,y=XY[k]
    start=departure(k)
    line=empty('B039 | Vertical projection '+k,(x,y,1.30),p)
    mat=bpy.data.materials['Map | '+k+' | line']
    steps=max(2,round(abs(Z[k])/.079))
    for j in range(steps):
        rod(line,'B039 | Drop '+k,(0,0,Z[k]*(j+.06)/steps),
            (0,0,Z[k]*(j+.53)/steps),.0053,mat).visible_shadow=False
    for f in range(start,start+48):
        gauge=speedstudy.eased(f,start+4,start+12)*(1-speedstudy.eased(f,start+31,start+47))
        v=speedstudy.eased(f,start,start+32)
        key(line,'scale',f,(max(.00001,gauge),max(.00001,gauge),max(.00001,v)),'LINEAR')
    scl(line,(start+48,0))

def depth_width(k,frame):
    """Only the transverse dimensions change. World coordinates remain data."""
    x,y=XY[k]
    dz=at(frame,k)-lattice.lift(frame)
    facing=Vector((x,y,dz)).normalized().dot(Vector((0.,-C,S)))
    # Ease in with the third coordinate. The high, receding longship is
    # thin, while a low, approaching houseboat is thick.
    amount=speedstudy.eased(frame,492,585)
    gain=amount*facing*(.46 if facing>0 else .34)
    return 1.+gain,1.+.52*gain

def liftword(p,k):
    a,b,c,dot,word=stem(p,k)
    dress(k)
    active=k in ('houseboat','speedboat')
    if not active:depth_witness(p,k)
    for ob in [a,dot,word]:
        for sub in ob.children_recursive:
            if sub.visible_shadow:
                key(sub,'visible_shadow',18,True,'CONSTANT')
                key(sub,'visible_shadow',19,False,'CONSTANT')
    x,y=XY[k];w=maproom.SLOTS[k][2]
    orig=word.location.copy()
    end=position(*WORD[k],.738)
    start=Vector((0,0,0))
    if not active:
        # Fade at the inherited position. Reposition only while invisible.
        back=564+15*(CLIMB.index(k)//3)
        if k!='cutter':
            fade(word,3,19)
            for attr in ('location','rotation_euler','scale'):
                key(word,attr,1,tuple(getattr(word,attr)),'CONSTANT')
        key(word,'location',21,end,'CONSTANT')
        key(word,'rotation_euler',21,(lattice.VIEW,0,0),'CONSTANT')
        key(word,'scale',21,(1e-5,)*3,'CONSTANT')
        key(word,'scale',back,(.774,)*3,'CONSTANT')
        fade(word,back,back+14,enter=True)
    else:
        frames=list(range(1,98,4))+[97]
        frames+=list(range(128,191,2))+list(range(203,261,2))+[240]+list(range(264,303,2))+list(range(330,369,2))
        if k=='houseboat':frames+=list(range(98,129,2))+[128,490]+list(range(492,517,2))
        for f in sorted(set(frames)):
            u=move.ease(min(1,(f-1)/96))
            slide=speedstudy.eased(f,16,87)
            sx=1.597
            sy=projected(x,y,at(f,k))[1]
            if k=='speedboat':sy+=.180*(1-speedstudy.eased(f,213,240))
            else:
                sx=-.23+1.10*speedstudy.eased(f,203,253)
                sy-=.376
            sy=max(-1.244 if k=='speedboat' else -1.566,sy)
            q=.755
            start=position(sx,sy,.745)
            zfac=1.
            if k=='houseboat':
                zfac-=.30*speedstudy.eased(f,55,97)*(1-speedstudy.eased(f,490,516))
                eye=Vector((0,-D*C,move.TARGET[2]+D*S))
                start=eye+(start-eye)*zfac
            key(word,'location',f,orig.lerp(start,slide),'LINEAR')
            key(word,'rotation_euler',f,(.457+(lattice.VIEW-.457)*u,0,0),'LINEAR')
            key(word,'scale',f,((1+slide*(q-1))*zfac,)*3,'LINEAR')
        loc(word,(516,start),(603,end))
        scl(word,(516,q),(603,.774))
    frames=[1,36,66,97]+list(range(128,191,2))+[213,240,264,302,330,368,517,616]
    frames+=list(range(492,618,4))+[585,616]
    if active:frames+=list(range(213,241,2))+list(range(264,303,2))+list(range(330,369,2))
    else:frames+=list(range(departure(k),departure(k)+33))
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
        width,head=depth_width(k,f)
        key(b,'scale',f,(length-.091,width,width),'LINEAR')
        key(c,'scale',f,(1.,head,head),'LINEAR')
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
        if active:on(arm,597,12)
        else:fade(arm,back,back+14,enter=True)
    if k=='cutter':on(a,departure(k)-25,25)
    # Do not pulse the depth cue at the shutter. Later, focus changes
    # the width within each class, without making the far rays vanish.
    width,head=depth_width(k,616)
    highlight=k in ('houseboat','cutter')
    selected=min(1.63,1.28*width) if highlight else max(.64,.84*width)
    scl(b,(901,(length-.091,width,width)),(940,(length-.091,selected,selected)))


def lesson(p):
    for k in XY:liftword(p,k)
    speedstudy.build(p)
    purpose.build(p)
    plane.snapshot(p,704,2)

def reserve_lanes(s):
    """One smooth detour per crossing on the way to the resting positions."""
    lanes={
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
