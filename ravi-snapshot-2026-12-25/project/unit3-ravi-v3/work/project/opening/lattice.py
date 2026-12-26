"""The floating plane stays registered to the speed axis, even in long shots."""
from motifs import *
import plane
from math import radians, hypot
VIEW=radians(82)
ORIGIN=1.30
LOW=.036
AQUA='#90E4DF'
PARCHMENT='#FFE0A4'
PEACOCK='#085353'
WARM='#EDA854'

def lift(f):
    t=min(1.,max(0.,(f-128)/62))
    return LOW+(ORIGIN-LOW)*t*t*(3.-2.*t)

def lit(label,events):
    surf=h.emit('Speed grid | '+label,events[0][1],1.)
    socket=surf.node_tree.nodes['Glow'].inputs[0]
    for f,v in events:
        socket.default_value=h.color(v)
        socket.keyframe_insert('default_value',frame=f)
    return surf

def thread(p,along_x,offset,shade):
    # Camera-facing thickness is tapered smoothly in both directions.
    # Changing thickness leaves every grid intersection in its exact place.
    v=[];faces=[]
    for j in range(65):
        t=j/32-1
        x,y=(3.36*t,offset) if along_x else (offset,2.35*t)
        fall=max(.0,1-(x/3.36)**2-(y/2.35)**2)
        width=(.00395 if along_x else .0041)*fall**1.48
        for side in [-1,1]:
            if along_x:v.append((x,0,side*width))
            else:v.append((side*width,y,0))
        if j:
            a=2*j
            faces.append((a-2,a-1,a+1,a))
    pos=(0,offset,0) if along_x else (offset,0,0)
    obj=mesh('B037 | Parallel to '+('size' if along_x else 'history'),v,faces,pos,shade,p)
    # Generate the plane from its center without shifting the spacing.
    lag=round(abs(offset)*8)
    def dims(length,gauge):
        return (length,1,gauge) if along_x else (gauge,length,1)
    scl(obj,(74+lag,0),(75+lag,dims(.001,.001)),(104+lag,dims(1,1)),
        (485,dims(1,1)),(533,dims(1,.48)),(1744,dims(1,.48)),(1781,dims(1,.001)),(1782,0))

def build(p):
    system=empty('B037 | The speed reference',(0,0,0),p)
    g=empty('B037 | Suspended XY',(0,0,LOW),system)
    for fr in range(128,191):
        key(g,'location',fr,(0,0,lift(fr)),'LINEAR')
    # Dim outer parallels with distance. The central measures remain
    # readable without drawing a frame around the floating plane.
    for along,number,pitch in [(True,7,.293),(False,11,.279)]:
        for k in range(1,number+1):
            shade=lit('Grid',[(75,'#296763'),(130,'#296763'),(166,'#91CBC4'),
                (191,'#93D3CC'),(487,'#93D3CC'),(530,'#607875')])
            shade.node_tree.nodes['Glow'].inputs[1].default_value=.85-.66*(k/number)**1.25
            for sign in (-1,1):thread(g,along,sign*k*pitch,shade)
    center=empty('B037 | Fulcrum',(0,0,0),g)
    ball('B037 | Pivot',(0,0,0),.062,m(INK),center)
    ball('B037 | Brass stud',(0,-.041,.006),.040,m(WARM),center)
    on(center,78,15)
    off(center,1760,23)
    axes(system,g)
    accents(g)
    for o in system.children_recursive:o.visible_shadow=False
    return g

def axes(system,g):
    # The spindle is fixed in world space. The horizontal origin slides
    # along that spindle when the reference rises.
    brass=lit('Spindle',[(58,'#AA5A21'),(120,'#E39A42'),(170,'#F5B865'),
                          (478,'#F5B865'),(528,'#646156')])
    spindle=empty('B036 | Speed axis',(0,0,.018),system)
    rod(spindle,'Spindle | inlay',(0,0,0),(0,0,2.38),.009,brass)
    point=plane.cone(spindle,(0,0,2.37),(0,0,1),.043,.108,brass)
    scl(spindle,(57,0),(58,(1,1,.001)),(87,1),(479,1),(528,(.33,.33,1)),
        (1324,(.33,.33,1)),(1336,(.001,.001,1)),(1337,0))
    off(point,490,15)
    caption=empty('B036 | Speed heading',(0,0,2.654),system)
    caption.rotation_euler.x=VIEW
    plate(caption,'B036 | Brass keyline',(0,0,0),.610,.220,WARM,.055,.008)
    pill(caption,'SPEED',(0,0,.003),.595,.205,PEACOCK,PAPER,sz=.116)
    on(caption,83,14)
    off(caption,491,14)
    a=lit('Principal axes',[(74,'#064949'),(130,'#064949'),(170,'#BCF9EA'),
                              (482,'#BCF9EA'),(532,'#6F8984')])
    for direction in (0,1):
        ax=empty('B037 | '+('Size' if not direction else 'History'),(0,0,0),g)
        extent=(2.52,0,0) if not direction else (0,1.933,0)
        rod(ax,'Principal measure',-Vector(extent),Vector(extent),.009,a)
        # Narrow the line without disturbing the map's scale.
        thin=(1,.36,.36) if not direction else (.36,1,.36)
        scl(ax,(75,0),(76,(.002,.002,.002)),(114,1),(482,1),(532,thin),
            (1745,thin),(1782,0))

def wave(g,start,stop):
    # A single luminous contour sweeps over the actual plane. Scale in Z
    # falls while the wave expands, so its edge thins instead of swelling.
    shine=lit('Passing light '+str(start),[(start,'#8EC9C2'),(start+8,'#FFF0C2'),
                        (stop-14,'#A0E1D4'),(stop,'#627F7A')])
    v=[];faces=[]
    for i in range(145):
        t=i*pi/72
        for side in [-1,1]:
            v.append((cos(t),sin(t),.009*side))
        if i:
            a=i*2
            faces.append((a-2,a-1,a+1,a))
    o=mesh('B037 | Radial light',v,faces,(0,0,.009),shine,g)
    # Two fine crests at grazing angles read as one optical glint.
    ride=empty('B037 | Radial light edge',(0,0,.009),g)
    rim(ride,1,shine,z=0,weight=.002)
    for q in (o,ride):
        scl(q,(start,0),(start+5,(.089,.089,.98)),(stop-10,(1.75,1.75,.41)),
            (stop,(2.05,2.05,.0001)),(stop+1,0))

def square(g,start,stop):
    # True XZ plane perpendicular to the reference surface.
    glint=h.emit('B047 | Square corner '+str(start),'#FFDB87')
    q=empty('B047 | Right angle',(0,-.021,0),g)
    border=h.emit('B047 | Square outline '+str(start),'#09383B')
    for depth,weight,shade in [(0,.019,border),(-.013,.0115,glint)]:
        stroke(q,'Right angle',[(.217,depth,0),(.217,depth,.217),(0,depth,.217)],weight,shade)
    on(q,start,13)
    off(q,stop-12,12)

def accents(g):
    wave(g,153,207)
    wave(g,452,505)
    square(g,171,222)
    square(g,1713,1782)
    corner=empty("B047 | Corner extension",(0,0,0),g)
    light=h.emit("Corner light","#FFDA8D")
    for d in [(.499,0,0),(0,0,.493)]:
        rod(corner,"Corner extension",(0,0,0),d,.0085,light)
    depth=h.emit('Corner | Receding leg','#60E7D2')
    rod(corner,'Corner | History',(0,0,0),(0,1.65,0),.011,depth)
    for j in range(1,4):
        y=.50*j
        rod(corner,'Corner | Receding tick',(-.080,y,0),(.080,y,0),.008,depth)
    on(corner,1710,14)
    off(corner,1771,12)
    # An accent travels along each of the three already registered axes.
    for label,lo,hi,tip,color in [('size',1337,1399,(1.54,0,0),'#9EC9FF'),
                                  ('history',1402,1450,(0,1.903,0),'#60E7D2'),
                                  ('speed',1454,1515,(0,0,.866),'#FFD18A')]:
        hot=lit(label,[(lo,'#71817A'),(lo+11,color),(hi-11,color),(hi,'#71817A')])
        o=empty('B045 | '+label,(0,0,0),g)
        arm=Vector(tip)
        rod(o,'B045 | Highlight',(0,0,0),arm,.012,hot)
        if label=='history':
            # The grid recedes away from the lens. Three transverse inlays
            # distinguish this foreshortened movement from a vertical lift.
            for j in range(1,4):
                y=j*.55
                rod(o,'History | Depth cue',(-.103,y,0),(.103,y,0),.010,hot)
        else:
            plane.cone(o,arm,arm,.033,.087,hot)
        on(o,lo,17)
        off(o,hi-13,13)
