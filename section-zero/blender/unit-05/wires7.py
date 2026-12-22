"""Two unbroken rightward passages of the thirteen editable workshop vessels."""
import stage as s
from stage import bpy, np, screen, put, mix, pulse, ramp, band, F, Q, X, Y
import wireboats as wb
from functools import lru_cache
from math import atan2, hypot

# Mirror the native curves laterally to put the bows along the mean.
# One shared bearing matters here. Different headings would contradict the
# spoken near-alignment. Separate longitudinal spacing keeps the masts clear.
TOP = (
    ('longship',194), ('yacht',188), ('carrack',195),
    ('cutter',194), ('trireme',193), ('galleon',194),
)
BOTTOM = (
    ('hovercraft',172), ('canoe',171), ('houseboat',164),
    ('kayak',171), ('speedboat',171), ('coracle',148), ('runabout',170),
)
START=66.32
END=80.24
# Each stroke has its own thickness in screen pixels, delay and luminosity.
INK = {
    'detail': ('4395AC', 1.05, .22),
    'line':   ('64C2D5', 1.65, .10),
    'rim':    ('BDF5F8', 2.58, .00),
    'gold':   ('FFCE84', 2.13, .31),
}

@lru_cache(None)
def _portrait(name, role, width, scale):
    key='Wire boat | '+name+' | '+role
    data=bpy.data.curves.new(key,'CURVE')
    data.dimensions='3D'
    data.resolution_u=1
    data.bevel_depth=width*.5/scale
    data.bevel_resolution=0
    data.use_fill_caps=True
    data.materials.append(s.material())
    for group,path in wb.paths(name):
        if role!=group:
            continue
        poly=data.splines.new('POLY')
        poly.points.add(len(path)-1)
        poly.points.foreach_set('co',np.array([(-p[0],p[1],p[2],1.) for p in path],dtype='f4').ravel())
    s.forms[key]=data
    return key

def _integral(t,lo,hi):
    # Integral of smoothstep. This changes the speed continuously, without
    # hand-keyed jolts when the viewer's attention shifts to the mean.
    length=hi-lo
    u=max(0.,min(1.,(t-lo)/length))
    return length*u**3*(1.-.5*u)+max(t-hi,0.)

def _elapsed(t):
    quiet=_integral(t,71.48,73.96)-_integral(t,76.12,78.58)
    return t-START-.43*quiet

@lru_cache(None)
def _layout():
    models=[]
    for row,y,pitch,pace in ((TOP,186.,249.,96.),(BOTTOM,598.,220.,103.)):
        x0=640.+.5*(pace*_elapsed(END)-(len(row)-1)*pitch)
        for i,(name,width) in enumerate(row):
            pts=np.array([p for _,path in wb.paths(name) for p in path])
            scale=min(width/np.ptp(pts[:,0]),139./np.ptp(pts[:,1]))
            models.append((name,x0+i*pitch,y,scale,pace))
    assert sorted(r[0] for r in models)==sorted(wb.NAMES)
    return models

def _pose(x,y):
    # Compensate perspective at the sides so the hull never turns end-on.
    yaw=atan2(640.-x,F)
    tilt=atan2(360.-y,hypot(F,x-640.))
    return Q(Y,yaw)@Q(X,tilt)

def _passage(t):
    if not START<t<END:
        return
    elapsed=_elapsed(t)
    for name,initial,y,scale,pace in _layout():
        x=1280.-initial+pace*elapsed
        # The whole boat enters together inside the safe margins. No
        # model wraps around or has a cropped bow or stern in the frame.
        visible=band(x,147.,232.,1048.,1133.)
        # Let the mean finish growing before introducing the final pair.
        # Its two silhouettes join the others on “Here in concept space”.
        if name in ('galleon','runabout'):
            visible*=ramp(t,75.63,76.54)
        if visible>.0001:
            yield name,x,y,scale,_pose(x,y),visible

def wires(t):
    if not START<t<END:
        return
    s.layer='09  /  Fleet in passage'
    quieter=band(t,71.25,73.65,76.31,78.62)
    unison=pulse(t,78.88,1.35)
    leave=1-ramp(t,79.10,END)
    for name,x,y,scale,pose,visible in _passage(t):
        emphasis=pulse(t,68.05,.94) if name in ('longship','hovercraft') else 0.
        z=1.4
        pos=screen(x,y,z)
        for role,(ink,width,delay) in INK.items():
            # Introduce the leading boats, then keep each moving model whole
            # through the side fades. All four layers share one transform.
            # Let the leading pair establish the two rows. The next pairs
            # follow in order, without a simultaneous full-frame flare.
            first=START+delay+{'yacht':.35, 'canoe':.35, 'carrack':.70, 'houseboat':.70}.get(name,0.)
            ready=ramp(t,first,first+.71)
            alpha=ready*leave*visible*(.85-.39*quieter+.14*emphasis)
            if alpha<.001:
                continue
            mark=(role=='gold')
            color=mix(ink,'FFF5D6',(.57 if mark else .09)*unison)
            if emphasis and role in ('line','rim'):
                color=mix(color,'F6BAD2' if name=='longship' else 'FF9FAD',.8*emphasis)
            shape=_portrait(name,role,width,scale)
            put(shape,shape,pos,s.A@pose,scale*z/F,color,alpha,.20 if mark else .12,True)
