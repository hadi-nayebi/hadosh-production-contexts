"""Camera-facing wall samples from the twelve house fixtures, in local pixels.

Each view crops the same 1.20 m width of wall. The pitch is measured between
joint centers. Partial boards and units continue past the edge of the crop.
The top and cut end illustrate thickness only.
"""
from math import cos, sin, exp, pi
from random import Random
import bpy
from mathutils import Vector as V
from animate import channel, visible
from samples4 import Brush
from r4data import _FIXTURE, GROUPS

_PITCH = {r[0]: r[-2:] for r in _FIXTURE}
_GROUP = {key: group for group, keys in GROUPS.items() for key in keys}
# Same broad face, cut end, top, dark grain and light grain as R5.
_INK = {
    'wood': ((.58,.238,.060),(.28,.093,.032),(.90,.491,.168),(.121,.054,.018),(.99,.685,.277)),
    'stone': ((.315,.444,.546),(.142,.209,.288),(.526,.664,.756),(.112,.177,.239),(.667,.776,.854)),
    'brick': ((.53,.103,.052),(.26,.048,.029),(.80,.239,.134),(.147,.029,.017),(.96,.413,.273)),
}
_RIM = (1., .933, .699)
_FACE = ((0,0,0),(1,0,0),(0,1,0))


def _bands(length, pitch, shift):
    """Crop repeating intervals to [0, length] without rescaling cut units."""
    if pitch <= 0:
        yield 0., length
        return
    start = -pitch * shift
    while start < length:
        end = min(start + pitch, length)
        if end - max(0., start) > .001:
            yield max(0., start), end
        start += pitch


def _board(rand, ink, light, frame, w, lo, hi, dx, dy, k, show_knot):
    h = hi - lo
    if h < 6*k:
        return
    # Long grain parts around a knot. The cropped end shows annual rings.
    knot = w * rand.uniform(.22,.78)
    center = (lo+hi)*.5
    r = min(3.6*k, .14*h)
    phase = rand.uniform(0,2*pi)
    for side in (-1,1):
        count = max(1,round(h/(8*k)))
        for j in range(count):
            offset = (.5*h - 1.5*k) * (j+.65)/count
            path = []
            left = rand.uniform(.01,.17) * w
            right = rand.uniform(.84,.99) * w
            for i in range(33):
                x = left + (right-left) * i/32
                bend = r*1.65*exp(-((x-knot)/(7*r))**2 - offset/(2.4*r)) if show_knot else 0.
                wave = .78*k*sin(x/(10*k)+phase+.3*j)
                y = center + side*(offset+bend) + wave
                path.append((x, min(hi-1.5*k,max(lo+1.5*k,y))))
            (ink if j%2==0 else light).line(frame,path,lambda t:k*(.31+.89*sin(pi*t)),.28)
    if show_knot:
        ink.line(frame,[(knot+2.7*r*cos(i*pi/10),center+r*sin(i*pi/10))
                        for i in range(21)],1.1*k,.29)
        ink.line(frame,[(knot-r,center),(knot+r,center)],1.15*k,.29)
    else:
        ink.line(frame,[(w*t,center+.45*k*sin(9*t+phase))
                        for t in (i/12 for i in range(1,12))],.95*k,.29)
    # Project the arcs onto the exposed right end, following the receding edge.
    for v in (.26,.55,.84):
        path=[]
        for i in range(11):
            t = (i+.5)/11
            u = v + .17*cos((t-.5)*pi)
            path.append((w+u*dx,lo+h*t+dy*u))
        light.line(frame,path,.81*k,.28)


def _mineral(rand, ink, light, frame, x0, y0, x1, y1, k, rock, marble):
    """Firing marks in clay, angular inclusions and mineral veins in stone."""
    w, h = x1-x0, y1-y0
    if min(w,h) < 3*k:
        return
    if rock and w>18*k and h>11*k:
        # Veins remain within a unit. The cave has one continuous face.
        for row in range(1+int(h/(28*k))):
            yc = y0 + (row+.5)*h/(1+int(h/(28*k)))
            start = x0+w*rand.uniform(.03,.39)
            end = x1-w*rand.uniform(.04,.29)
            direction = rand.choice((1,-1))
            pts=[]
            for j in range(8):
                x = start + (end-start)*j/7
                y = yc + direction*(j/7-.5)*min(.46*h,14*k) + rand.uniform(-1.8,1.8)*k
                pts.append((x,min(y1-1.6*k,max(y0+1.6*k,y))))
            light.line(frame,pts,lambda t:k*(.4+.93*sin(t*pi)),.29)
            if marble or w>90*k:
                ink.line(frame,[(x,y-1.4*k) for x,y in pts[1:5]],.7*k,.28)
    count = round((w/k)*(h/k)/(135 if rock else 66))
    for j in range(count):
        radius = min(.32*w,.28*h,k*rand.uniform(.95,2.85 if rock else 1.45))
        x = rand.uniform(x0+radius,x1-radius)
        y = rand.uniform(y0+radius,y1-radius)
        p=[]
        for i in range(6):
            u = radius*cos(i*pi/3)*rand.uniform(.64,1.)
            v = radius*sin(i*pi/3)*rand.uniform(.31,.75)
            p.append(V(frame[0])+V((x+u,y+v+u*.18,.22)))
        (light if rand.random()<.40 else ink).poly(p)


def wall(s, parent, name, home, width, height, show, hide):
    """Build the sample beneath an existing centered, camera-facing Empty.

    Pixel axes are right, up, toward the camera. The caller owns placement and
    labeling. Return the mesh objects so the caller can inspect or retime them.
    """
    group = _GROUP[home]
    if not (width>0 and height>0 and hide-show>=2):
        raise ValueError('A wall needs positive dimensions and a visible exposure')
    rand = Random('Chapter 2 wall '+home)
    broad, end, upper, dark, pale = _INK[group]
    k = min(width/128.,height/92.)
    dx,dy,dz = 9*k,5*k,-2*k
    w,h = width-dx-3*k, height-dy-3*k
    origin = V((-width/2+1.5*k,-height/2+1.5*k,0))
    frame = (origin,*_FACE[1:])
    m = w/1.20
    course,cross = (p*m for p in _PITCH[home])
    brushes = {}
    def part(key, rgb):
        b=Brush()
        brushes[key] = (b,rgb)
        return b
    def point(x,y,z=0.):
        return origin+V((x,y,z))
    def stroke(brush,pts,size,z):
        brush.line(frame,pts,size*k,z)

    # A front elevation with two receding cut planes and a narrow bright rim.
    side = part('cut end',end)
    top = part('top',upper)
    side.poly([point(w,0),point(w+dx,dy,dz),point(w+dx,h+dy,dz),point(w,h)])
    top.poly([point(0,h),point(w,h),point(w+dx,h+dy,dz),point(dx,h+dy,dz)])
    shade = {'hut':.83,'cabin':1.08,'palace':1.24,'fortress':.86,
             'villa':1.1,'mansion':.90,'high-rise':.83}.get(home,1.)
    tones = [part('face '+str(i+1),tuple(c*shade*t for c in broad))
             for i,t in enumerate((.82,1.,1.16))]
    ink=part('grain',dark)
    light=part('flecks',pale)
    recess=part('joint shadow',(.025,.033,.041) if group!='wood' else (.075,.020,.005))
    joint=part('bedding',(.94,.815,.637) if group=='brick' else (.705,.817,.861))
    rim=part('rim',_RIM)
    def seam(a,b):
        stroke(recess,[a,b],{'stone':2.9,'wood':2.16,'brick':1.91}[group],.36)
        if group=='wood':
            stroke(light,[(x,y+.95*k) for x,y in (a,b)],.83,.45)
        else:
            stroke(joint,[a,b],1.13 if group=='brick' else 1.24,.46)
    # Center the crop between courses, avoiding slivers along the top edge.
    phase = (1.-(h/course)%1)*.5 if course else 0.
    if .0 < phase < .075:
        phase += .50
    for row,(bottom,top_y) in enumerate(_bands(h,course,phase)):
        if row:
            seam((0,bottom),(w,bottom))
            seam((w,bottom),(w+dx,bottom+dy))
        for col,(left,right) in enumerate(_bands(w,cross,.23+.5*(row%2))):
            tone = rand.choice((0,1,1,2)) if course else 1
            tones[tone].poly([point(left,bottom),point(right,bottom),
                              point(right,top_y),point(left,top_y)])
            if col:
                seam((left,bottom),(left,top_y))
                if top_y==h:
                    seam((left,h),(left+dx,h+dy))
            if group=='wood':
                _board(rand,ink,light,frame,w,bottom,top_y,dx,dy,k,row%3!=1)
            else:
                _mineral(rand,ink,light,frame,left,bottom,right,top_y,k,
                         group=='stone',home=='palace')
    border = [(0,0),(w,0),(w+dx,dy),(w+dx,h+dy),(dx,h+dy),(0,h),(0,0)]
    for a,b in zip(border,border[1:]):
        stroke(rim,[a,b],1.35,.56)
    for a,b in [((w,0),(w,h)),((w,h),(0,h)),((w,h),(w+dx,h+dy))]:
        stroke(rim,[a,b],1.03,.56)

    material = s.objects['Home 01 | detail'].active_material
    drawing = bpy.data.collections['Drawing']
    fade = min(10,(hide-show)//2)
    keys = sorted({(show,0.),(show+fade,1.),(hide-fade,1.),(hide,0.)})
    objects=[]
    for key,(brush,rgb) in brushes.items():
        if not brush.faces:
            continue
        item = name+' | '+key
        obj = bpy.data.objects.new(item,brush.mesh(item,material))
        drawing.objects.link(obj)
        obj.parent = parent
        obj.color = (*rgb,1.)
        obj['wall sample'] = home
        obj['pitch m'] = _PITCH[home]
        obj['front width m'] = 1.20
        visible(obj,[(show,hide)])
        channel(obj,'color',3,keys)
        objects.append(obj)
    return objects
