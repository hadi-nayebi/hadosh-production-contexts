"""Equal-volume specimens on the Chapter 2 clock.

The glass-ink material, Lora type and colors come from the native home drawings.
All sample bodies use the same local coordinates and transform scale. Grain and
firing marks live on the actual block faces, so they turn with the volume.
"""
from math import cos,sin,pi,radians,exp
from random import Random
from mathutils import Vector as V, Matrix as M, Quaternion as Q
import bpy
from animate import channel,visible,vector
from materials import tick,CREAM,WOOD,BRICK,STONE

A,B=tick(196.85),tick(215.95)
WOOD_END=tick(206.22)+9
JOINTS=tick(213.46)
# In arbitrary model units, common to both specimens.
L,H,D=46.,21.,24.
FRONT=((0,0,D),(1,0,0),(0,1,0))
END=((L,0,0),(0,0,-1),(0,1,0))
TOP=((0,H,0),(1,0,0),(0,0,-1))

def face(frame,u,v,w=0.):
    p,x,y=map(V,frame)
    return p+u*x+v*y+w*x.cross(y)

class Brush:
    def __init__(self):
        self.points=[]
        self.faces=[]
    def poly(self,ps):
        start=len(self.points)
        self.points.extend(ps)
        self.faces.append(tuple(range(start,len(self.points))))
    def line(self,frame,pts,width,level=.15):
        # Tangent-aligned ink on the sampling surface.
        left,right=[],[]
        for i,p in enumerate(pts):
            tangent=V(pts[min(i+1,len(pts)-1)])-V(pts[max(i-1,0)])
            dx,dy=tangent.normalized()
            w=(width(i/(len(pts)-1)) if callable(width) else width)*.5
            left.append(face(frame,p[0]-dy*w,p[1]+dx*w,level))
            right.append(face(frame,p[0]+dy*w,p[1]-dx*w,level))
        for i in range(1,len(pts)):
            self.poly((left[i-1],right[i-1],right[i],left[i]))
    def mesh(self,name,mat):
        d=bpy.data.meshes.new('Samples • '+name)
        d.from_pydata(self.points,[],self.faces)
        d.update()
        d.materials.append(mat)
        return d

def outline():
    edge=Brush()
    for frame,w,h in [(FRONT,L,H),(END,D,H),(TOP,L,D)]:
        for a,b in [((-w,-h),(w,-h)),((w,-h),(w,h)),((w,h),(-w,h)),((-w,h),(-w,-h))]:
            edge.line(frame,[a,b],1.95,.31)
    return edge

def grain():
    grain,shine=Brush(),Brush()
    # Long grain parts around an elliptical knot cut by the wide face.
    for surface,y0,rng in [(FRONT,2,[-16,-12,-8,-4,0,3,6,10,14,17]),(TOP,2,[-19,-14,-10,-6,-2,2,6,10,15,20])]:
        for i,b in enumerate(rng):
            if surface==FRONT and b==3:continue
            left=-44.2 if i%4 else -36.
            right=44.2 if i%5 else 34.
            line=[]
            for j in range(65):
                x=left+(right-left)*j/64.
                knot=0
                if surface==FRONT:
                    knot=(1 if b>y0 else -1)*8.1*exp(-((x+10.)/15.5)**2 - abs(b-y0)/6.)
                y=b+1.1*sin(.082*x+b*.17)+.58*cos(.14*x+b*.095)+knot
                line.append((x,y))
            brush=grain if i%4!=1 else shine
            brush.line(surface,line,lambda p:.56+.75*sin(pi*p)**.6)
    for j in (0,1):
        grain.line(FRONT,[(-10+(6.7-3.9*j)*cos(a),1+(2.85-1.7*j)*sin(a)) for a in [pi*k/14 for k in range(29)]],1.28)
    # Annual rings on the narrow cut end, drawn on a plane orthogonal to the grain.
    for r in (3,7.4,12,16.8,21.8,27.1,32.8):
        path=[]
        for i in range(160):
            a=i*pi/72.
            x=-6+(r+.38*sin(3*a))*cos(a)*1.22
            y=-5+(r-.77*cos(2*a))*sin(a)
            if abs(x)<22.5 and abs(y)<19.7:
                path.append((x,y))
            elif len(path):
                if len(path)>1:grain.line(END,path,1.40)
                path=[]
        if len(path)>1:grain.line(END,path,1.40)
    return grain,shine

def clay():
    grain,shine=Brush(),Brush()
    rand=Random(4)
    for surface,a,b,n in [(FRONT,L,H,60),(END,D,H,39),(TOP,L,D,57)]:
        for k in range(n):
            x=rand.uniform(3-a,a-3)
            y=rand.uniform(2.5-b,b-2.5)
            ra=rand.uniform(.48,1.87)
            rb=rand.uniform(.42,1.04)
            a0=rand.uniform(-.8,.8)
            mark=[]
            for i in range(6):
                theta=2*pi*i/6.
                u,v=ra*cos(theta)*rand.uniform(.7,1.21),rb*sin(theta)
                mark.append(face(surface,x+u*cos(a0)-v*sin(a0),y+u*sin(a0)+v*cos(a0),.12))
            (grain if k%3 else shine).poly(mark)
            if ra>1.54 and k%3:
                shine.line(surface,[(x-ra*.75,y-rb),(x+.5*ra,y-rb-.3)],.59,.23)
    return grain,shine

def stone():
    # Irregular mineral inclusions and split planes. The volume has been cut
    # square for the comparison. Its natural texture follows the exposed faces.
    dark,light=Brush(),Brush()
    rnd=Random(841)
    for face_id,a,b,n in [(FRONT,L,H,47),(TOP,L,D,46),(END,D,H,32)]:
        for k in range(n):
            r=rnd.uniform(.85,3.4)
            x,y=rnd.uniform(4-a,a-4),rnd.uniform(4-b,b-4)
            shallow=rnd.uniform(.28,.84)
            pebble=[]
            for j in range(6):
                theta=2*pi*j/6.
                u=r*cos(theta)*rnd.uniform(.58,1.13)
                v=r*sin(theta)*shallow*rnd.uniform(.6,1.08)
                pebble.append(face(face_id,x+u,y+v+u*.18,.115))
            (light if k%3 else dark).poly(pebble)
    for x,y,sign in [(-45,-9,1),(-45,-12,1),(45,16,-1),(45,7,-1)]:
        pts=[(x+sign*u,y+sign*v) for u,v in [(0,0),(12,4),(15,3),(22,6.5),(27,6.1),(34,9)]]
        light.line(FRONT,pts,1.13,.20)
    return dark,light

def masonry(tag):
    # Staggered running bond on brick, larger irregular blocks on stone.
    shade,bed=Brush(),Brush()
    def seam(surface,path):
        shade.line(surface,path,3.35,.30)
        bed.line(surface,path,1.9,.44)
    if tag=='brick':
        for h in (-7.,7.):
            seam(FRONT,[(-L,h),(L,h)])
            seam(END,[(-D,h),(D,h)])
        for j in range(3):
            h=-H+j*14.
            for x in ([-23.,0.,23.] if j!=1 else [-34.5,-11.5,11.5,34.5]):
                seam(FRONT,[(x,h),(x,h+14.)])
                if j==2:seam(TOP,[(x,-D),(x,D)])
            for z in ([0.] if j!=1 else [-12.,12.]):
                seam(END,[(z,h),(z,h+14.)])
    else:
        seam(FRONT,[(-L,2),(-31,3),(-23,1),(-9,2),(9,-2),(15,-1),(29,-3),(L,-2)])
        seam(FRONT,[(-23,1),(-24,7),(-21,16),(-22,H)])
        seam(FRONT,[(15,-1),(14,11),(18,H)])
        seam(FRONT,[(-9,2),(-7,-6),(-11,-11),(-10,-H)])
        seam(FRONT,[(29,-3),(30,-10),(27,-H)])
        seam(END,[(-D,-2),(-7,-1),(4,-3),(D,-2)])
        seam(END,[(4,-3),(6,4),(4,H)])
        seam(TOP,[(-22,-D),(-20,-14),(-23,2),(-21,D)])
        seam(TOP,[(18,-D),(21,-14),(17,6),(19,D)])
        seam(TOP,[(17,6),(26,6),(39,3),(L,4)])
    return shade,bed

def install(s):
    f=s.frame_current
    s.frame_set((A+B)//2)
    c=s.camera
    pose=c.matrix_world.normalized()
    hub=s.objects['arrow/home.cabin/shaft'].matrix_world.translation
    depth=-(pose.inverted()@hub).z*.81
    px=depth*c.data.sensor_width/(c.data.lens*s.render.resolution_x)
    assert depth>0 and c.data.type=='PERSP'
    ink=s.objects['Home 01 | detail'].active_material
    assert ink==s.objects['Type | pair hut'].active_material
    def point(x,y):
        return pose@V(((x-640)*px,(360-y)*px,-depth))
    def create(tag,part,d=None,parent=None,rgba=None,opacity=None):
        o=bpy.data.objects.new('Sample | '+tag+' | '+part,d)
        bpy.data.collections['Lettering' if part=='label' else 'Drawing'].objects.link(o)
        o.parent=parent
        if d:
            start,end={'wood':(A,WOOD_END),'stone':(WOOD_END,B),'brick':(A,B)}[tag]
            if opacity is None:
                opacity=[(start,0),(start+3,.18),(start+6,.8),(start+9,1),
                         (end-9,1),(end-6,.8),(end-3,.18),(end,0)]
            visible(o,[(opacity[0][0],opacity[-1][0])])
            o.color=(*rgba,1.)
            channel(o,'color',3,opacity)
        return o
    faces=[]
    for name,frame,w,h in [('broad',FRONT,L,H),('end',END,D,H),('upper',TOP,L,D)]:
        p=Brush()
        p.poly([face(frame,u,v) for u,v in [(-w,-h),(w,-h),(w,h),(-w,h)]])
        # Add the opposite face in reverse winding, preserving a closed solid.
        center=V(frame[0])
        p.poly([v-2*center for v in p.points[::-1]])
        faces.append((name,p.mesh(name,ink)))
    edges=outline().mesh('edge',ink)
    for tag,x,accent,colors,detail in (
        ('wood',287,WOOD,[(.58,.238,.060),(.28,.093,.032),(.90,.491,.168),(.121,.054,.018),(.99,.685,.277)],grain),
        ('stone',287,STONE,[(.315,.444,.546),(.142,.209,.288),(.526,.664,.756),(.112,.177,.239),(.667,.776,.854)],stone),
        ('brick',416,BRICK,[(.53,.103,.052),(.26,.048,.029),(.80,.239,.134),(.147,.029,.017),(.96,.413,.273)],clay)):
        o=create(tag,'equal volume')
        o.location=point(x,144)
        o['sample dimensions']=[2*L,2*H,2*D]
        o['sample volume']=8*L*H*D
        view=(pose.translation-o.location).normalized()
        right=(pose.to_3x3()@V((0,1,0))).cross(view).normalized()
        rot=M((right,view.cross(right),view)).transposed().to_quaternion()
        o.rotation_mode='QUATERNION'
        times=list(range(A,B+1))
        def ease(u):
            t=min(1,max(0,u))
            return t*t*(3-2*t)
        angles=[]
        scales=[]
        for t in times:
            p=ease((t-A)/(B-A))
            enter=ease((t-A)/9.)
            leave=ease((t-(B-9))/9.)
            yaw=-21.-6.*enter-7.*p-4.*leave
            angles.append(rot@Q((1,0,0),radians(18.+2*p))@Q((0,1,0),radians(yaw)))
            scales.append((px*(.82+.18*enter-.12*leave),)*3)
        vector(o,'rotation_quaternion',times,angles)
        vector(o,'scale',times,scales)
        for (name,d),fill in zip(faces,colors):
            create(tag,name,d,o,fill)
        create(tag,'outline',edges,o,CREAM)
        for brush,name,fill in zip(detail(),('texture','light'),colors[3:]):
            create(tag,name,brush.mesh(tag+' '+name,ink),o,fill)
        if tag!='wood':
            # One soft heat pulse crossing the two samples together. The timing
            # illustrates the question, without assigning conductivity values.
            for j,(surface,w,h) in enumerate(((FRONT,L,H),(TOP,L,D),(END,D,H))):
                for k in range(1 if surface==END else 12):
                    lo=-w+2*w*k/12.
                    hi=w if surface==END else -w+2*w*(k+1)/12.
                    strip=Brush()
                    strip.poly([face(surface,u,v,.254) for u,v in [(lo,-h),(hi,-h),(hi,h),(lo,h)]])
                    at=tick(211.74)+(23 if surface==END else 2*k)
                    alpha=[(at,0),(at+5,.064),(at+11,.255),(at+16,.185),(at+23,.035),(at+28,0)]
                    create(tag,'warmth %d.%02d'%(j,k),strip.mesh('warmth',ink),o,(1.,.465,.086),alpha)
            for brush,name,fill,peak in zip(masonry(tag),('recess','mortar'),[(.026,.039,.056),CREAM],[.61,.91]):
                j=JOINTS+(2 if name=='mortar' else 0)
                alpha=[(j,0),(j+4,peak*.16),(j+13,peak*.87),(j+17,peak),
                       (B-9,peak),(B-6,.8*peak),(B-3,.18*peak),(B,0)]
                create(tag,name,brush.mesh(tag+' '+name,ink),o,fill,alpha)
        label=bpy.data.curves.new('Sample • '+tag,'FONT')
        label.font=bpy.data.fonts['Lora Bold']
        label.size=px*40
        label.align_x='CENTER'
        label.align_y='CENTER'
        label.resolution_u=12
        label.body=tag
        label.materials.append(ink)
        caption=create(tag,'label',label,rgba=accent)
        caption.rotation_mode='QUATERNION'
        caption.rotation_quaternion=pose.to_quaternion()
        caption.location=point(x,205.)
    s.frame_set(f)
