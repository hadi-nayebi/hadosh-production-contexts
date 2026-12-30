"""The original fleet, using one survey, one origin and one small suffix vector.

Import after the measured language clock has run. Frame numbers are one-based
chapter times. No second scene, hidden camera, media input or retiming.
"""
import json
import math
from pathlib import Path
import bpy
from mathutils import Matrix, Vector as V
import space09 as S

G = '10 • Thirteen boats'
N = '11 • A name for the average'
SPEC = json.loads(Path(__file__).with_suffix('.json').read_text())
# Offsets in output pixels, positive y upward, measured from the real tip.
READ = {
    'canoe':     ((-36, 121), 2444),
    'kayak':     ((108, 118), 2450),
    'houseboat': ((-176, -189), 2453),
    'galleon':   ((139, -43), 2459),
}
def sec(frame):
    return (frame - 1) / 30

def envelope(parts, points):
    for ob in parts:
        S.exposed(ob, [(sec(f), value) for f, value in points])

def identify(word, tip, offset, color, times, size=35):
    key = 'Fleet • ' + word
    S.title(key, word, tip, S.zero, *map(sec, times), offset=offset,
            g=N, tint=color, px=size)
    local = bpy.data.objects['Optical size | ' + key]
    # Use the lettering's optical-size driver. This keeps leader clearance
    # constant as the boat approaches and the camera turns.
    dx, dy = offset
    side = 1 if dx > 0 else -1
    gap = {'canoe': 47, 'kayak': 45, 'houseboat': 95,
           'galleon': 71, 'boatness': 105}[word]
    ex = dx - side * gap
    if word in ('canoe', 'kayak'):
        elbow = (ex * .73, dy * .76)
    elif word == 'boatness':
        elbow = (ex * .54, 22)
    else:
        elbow = (ex * .75, dy * .95)
    p = V(elbow).normalized() * 6
    knots = [(p.x, p.y), elbow, (ex, dy)]
    leader = S.arc('Leader | ' + key, N, local,
                   [(x/size,y/size,.02) for x,y in knots], color, .68/size)
    a,b,c,d = times
    envelope([leader], [(a,0), (b,.7), (c,.7), (d,0)])

def build(scale=None, step=None):
    scale = SPEC['scale'] if scale is None else scale
    step = SPEC['step'] if step is None else step
    B = V(S.E['active']['boat']['tip'])
    O = S.O.copy()
    axis = (B - O).normalized()
    h = V(SPEC['offset_axis'])
    d = (h - axis * h.dot(axis)).normalized() * step
    M = B + d
    rotation = Matrix(SPEC['rotation'])
    points = {k:V(p) for k,p in SPEC['tips'].items()}
    assert len(points) == 13 and set(points) == set(SPEC['id_colors'])
    assert abs(rotation.determinant()-1) < .00001 and step>0 and scale>0
    center = sum(points.values(), V()) / len(points)
    tips = {k: M + (rotation @ (p-center))*scale for k,p in points.items()}
    assert (sum(tips.values(), V())/13 - M).length < .000005
    assert max((p-O).angle(axis) for p in tips.values()) < math.radians(5)
    assert (M-O).angle(axis) < math.radians(1)
    rig = S.obj('Fleet | origin reference', None, G, S.hub)
    rig['survey'] = SPEC['inputs']['Upstream/Chapter2/six/filmwork/unit6-build/spec/entrance.json']
    rig['scale_factor'] = scale
    rig['step_world'] = tuple(d)
    heads = {}
    # Order controls only the short emergence. Geometry stays fixed.
    order = list(READ) + [k for k in points if k not in READ]
    for i,k in enumerate(order):
        col = tuple(SPEC['id_colors'][k])
        major = k in READ
        tip = S.obj('Fleet | tip • '+k, None, G, rig, tips[k]-O)
        tip['word_id'] = k
        rad = .0034 if major else .0026
        pair = S.arrow('Fleet | '+k,G,rig,S.zero,tips[k]-O,col,
                       r=rad,h=.063 if major else .051,w=.017 if major else .014)
        heads[k] = pair[1]
        heads[k]['word_id'] = k
        start = 2409 + 3*i
        value = 1 if major else .67
        envelope(pair,[(start,0),(start+21,value),(2488,value),(2540,value*.67),
                       (2590,value*.46),(2790,value*.46),(2840,0)])
        if major:
            offset,a = READ[k]
            identify(k,tip,offset,S.tint(col,.39),(a,a+14,2562,2586))
    gold = S.color('#ffda82',1.28)
    cyan = S.color('#62efed',1.47)
    average = S.obj('Fleet | arithmetic mean',None,N,rig,M-O)
    mean = S.arrow('Fleet | boatness',N,rig,S.zero,M-O,gold,r=.0056,h=.099,w=.023)
    envelope(mean,[(2471,0),(2495,1),(2790,1),(2840,0)])
    identify('boatness',average,(228,0),gold,(2517,2543,2790,2840),47)
    # The displacement is physically seated at B. The stem and its cone
    # grow together. No change to the positions of boat or boatness.
    step_parts = S.arrow('Fleet | suffix',N,rig,B-O,M-O,cyan,r=.005,h=.026,w=.010)
    for f,t in ((2557,.003),(2562,.15625),(2567,.5),(2572,.84375),(2577,1.)):
        S.morph(step_parts,sec(f),B-O,B-O+d*t,.005*t,.026*t,.010*t)
    envelope(step_parts,[(2557,0),(2564,1),(2790,1),(2840,0)])
    return dict(B=B,O=O,M=M,d=d,tips=tips,step=step_parts,mean=mean,
                heads=heads,start=2395,end=2840)

def check_apices(fleet):
    """Call after frame_set on each full comparison pose in the audit."""
    def apex(head):
        return head.matrix_world @ V((0,0,1))
    points = {k:apex(head) for k,head in fleet['heads'].items()}
    mean = sum(points.values(),V()) / len(points)
    errors = [(mean-apex(fleet['mean'][1])).length,
              (mean-fleet['M']).length,
              max((p-fleet['tips'][k]).length for k,p in points.items())]
    if 2577 <= S.sc.frame_current <= 2790:
        errors += [(mean-apex(fleet['step'][1])).length,
                   (fleet['B']-fleet['step'][0].matrix_world.translation).length]
    assert max(errors) < .00003, (S.sc.frame_current, errors)
    return max(errors)
