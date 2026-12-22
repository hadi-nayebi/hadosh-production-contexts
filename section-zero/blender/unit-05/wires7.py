"""Fixed, individually editable wire studies of the thirteen original vessels."""
import stage as s
from stage import bpy, np, screen, put, mix, pulse, ramp, band, F, Q, X, Y
import wireboats as wb
from functools import lru_cache
from math import atan2, hypot

# Order is spatial. Large profiles use the upper row, with the two vessels
# recalled by the shafts at opposite ends. Each number is the drawing onset.
TOP = (
    ('longship', 65.95, 160), ('carrack', 68.61, 155),
    ('cutter', 69.34, 163), ('galleon', 69.70, 154),
    ('trireme', 68.94, 157), ('hovercraft', 66.43, 159),
)
BOTTOM = (
    ('canoe', 68.13, 140), ('kayak', 69.18, 139),
    ('coracle', 70.11, 122), ('houseboat', 70.50, 139),
    ('speedboat', 70.08, 143), ('runabout', 69.37, 139),
    ('yacht', 68.39, 141),
)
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
        poly.points.foreach_set('co',np.array([(*p,1.) for p in path],dtype='f4').ravel())
    s.forms[key]=data
    return key

@lru_cache(None)
def _layout():
    models=[]
    for row,y,pitch in ((TOP,177.,195.),(BOTTOM,607.,169.)):
        for i,(name,start,width) in enumerate(row):
            x=640.+(i-(len(row)-1)*.5)*pitch
            pts=np.array([p for _,path in wb.paths(name) for p in path])
            scale=min(width/np.ptp(pts[:,0]),110./np.ptp(pts[:,1]))
            # Face each model towards the viewer in perspective, including
            # at the lateral extremes where much of the stern would be hidden.
            yaw=atan2(640.-x,F)
            tilt=atan2(360.-y,hypot(F,x-640.))
            pose=Q(Y,yaw)@Q(X,tilt)
            models.append((name,start,x,y,scale,pose))
    assert sorted(r[0] for r in models)==sorted(wb.NAMES)
    return models

def wires(t):
    if t<=65.95 or t>=80.56:
        return
    s.layer='09  /  Thirteen wire portraits'
    # Let the stationary studies recede as the family direction gets its
    # gold shaft. The same gold climbs the existing deck details on “share”.
    quieter=band(t,71.20,73.71,76.31,78.62)
    unison=pulse(t,78.88,1.35)
    leave=1-ramp(t,79.33,80.56)
    for name,start,x,y,scale,pose in _layout():
        if t<=start:
            continue
        emphasis=pulse(t,68.05,.94) if name in ('longship','hovercraft') else 0.
        z=1.4
        pos=screen(x,y,z)
        for role,(ink,width,delay) in INK.items():
            ready=ramp(t,start+delay,start+delay+.51)
            alpha=ready*leave*(.82-.38*quieter+.17*emphasis)
            if alpha<.001:
                continue
            mark=(role=='gold')
            color=mix(ink,'FFF5D6',(.57 if mark else .09)*unison)
            if emphasis and role in ('line','rim'):
                # Match the selected pair's original pin colors.
                color=mix(color,'F6BAD2' if name=='longship' else 'FF9FAD',.8*emphasis)
            shape=_portrait(name,role,width,scale)
            put(shape,shape,pos,s.A@pose,scale*z/F,color,alpha,.20 if mark else .12,True)
