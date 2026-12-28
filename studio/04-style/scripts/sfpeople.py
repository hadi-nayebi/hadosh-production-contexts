"""Quadrillion stage 3: the people (figure design, v3; review-style-v2 SF7 4).

People recur from the first frame to the last, always seen through windows at 130-500 px tall. One design for all:
- soft, simply modelled, general-audience figures: rounded forms that merge (metaballs), never rigid parts on show
  (v2's bean torsos with ribbed sausage arms read as ghosts or bowling pins);
- adult proportions about 6.5 heads tall (a slightly large head reads warmer and survives at 130 px), a neck,
  shoulders wider than the hips, hands as simple mitten shapes, shoes;
- a face kept to two dark dot eyes and a small mouth line (enough for "she looks up and smiles" at 30-40 px of head,
  never a detailed face); hair as a simple mass whose silhouette tells the person apart (bun, short crop, bob, curls,
  grey fringe);
- clothes in warm, muted colours a step lighter than the room behind them, each person one top colour and one bottom
  colour, so the silhouette reads against a dim room; skin tones varied;
- pre-lit like the stage (mat_prelit: ambient, sky from above, the room lamp's warm pool), never graded as a character.

Poses are joint positions in the figure's frame (it faces +x, toward the window; y to its left; z up; metres).
Everything is deterministic.
"""
import math
import numpy as np
import bpy
import sflib as L

# ------------------------------------------------------------------ the cast (shot plan section 2.1 People; section 4)
CAST = {
    'her':     dict(h=1.64, skin='#B58D72', hair='#3A2C26', hair_style='bun', top='#7C8A70', bottom='#4A4A55', shoe='#3A302C',
                    note='the woman at her laptop (lines 1-2 and 14; the film opens and closes on her window)'),
    'phone':   dict(h=1.70, skin='#8E644E', hair='#2A2220', hair_style='curls', top='#A66E5E', bottom='#3E4250', shoe='#2E2A2A',
                    note='room 2: speaks into her phone (line 15)'),
    'lease':   dict(h=1.78, skin='#D2A68A', hair='#6B4A34', hair_style='short', top='#6E7A8E', bottom='#4A4440', shoe='#33302E',
                    note='room 3: reads a lease on a large monitor (line 16)'),
    'older':   dict(h=1.72, skin='#C49A7E', hair='#B8B4AE', hair_style='fringe', top='#8A7A5E', bottom='#4E4A46', shoe='#3A322C',
                    note='room 4: the older man with a handwritten postcard and his tablet (line 17)'),
    'mother':  dict(h=1.62, skin='#A9785C', hair='#3C2A22', hair_style='bob', top='#B08A5A', bottom='#4C4652', shoe='#3A302C',
                    note='the family at dinner: passes a dish on "live through it" (line 38)'),
    'father':  dict(h=1.80, skin='#A9785C', hair='#2E2622', hair_style='short', top='#5E7068', bottom='#45403E', shoe='#2E2A28',
                    note='the family at dinner (line 38)'),
    'son':     dict(h=1.50, skin='#B08262', hair='#2E2622', hair_style='short', top='#C9A15A', bottom='#4A5262', shoe='#3A3A40',
                    note='the son with his phone; it writes back (line 38)'),
}

POSES = ('standing', 'typing', 'phone_ear', 'postcard', 'dish', 'phone_hold', 'reading')


def joints(pose, h=1.65):
    """joint positions for a pose, scaled to height h (designed at 1.65 m)"""
    s = h/1.65
    J = {}
    seated = pose != 'standing'
    if seated:
        J.update(pelvis=(0.0, 0.0, 0.52), chest=(0.03, 0.0, 0.83), neck=(0.05, 0.0, 0.99), head=(0.07, 0.0, 1.09),
                 hip_l=(0.0, 0.09, 0.50), hip_r=(0.0, -0.09, 0.50), knee_l=(0.42, 0.10, 0.52), knee_r=(0.42, -0.10, 0.52),
                 ankle_l=(0.44, 0.10, 0.08), ankle_r=(0.44, -0.10, 0.08), sh_l=(0.03, 0.18, 0.94), sh_r=(0.03, -0.18, 0.94))
    else:
        J.update(pelvis=(0.0, 0.0, 0.93), chest=(0.0, 0.0, 1.24), neck=(0.0, 0.0, 1.40), head=(0.01, 0.0, 1.50),
                 hip_l=(0.0, 0.09, 0.91), hip_r=(0.0, -0.09, 0.91), knee_l=(0.02, 0.10, 0.49), knee_r=(0.02, -0.10, 0.49),
                 ankle_l=(0.0, 0.10, 0.08), ankle_r=(0.0, -0.10, 0.08), sh_l=(0.0, 0.18, 1.35), sh_r=(0.0, -0.18, 1.35))
    arms = {
        'standing': dict(el_l=(0.02, 0.22, 1.10), wr_l=(0.06, 0.21, 0.85), el_r=(0.02, -0.22, 1.10), wr_r=(0.06, -0.21, 0.85)),
        'typing': dict(el_l=(0.13, 0.21, 0.72), wr_l=(0.40, 0.13, 0.77), el_r=(0.13, -0.21, 0.72), wr_r=(0.40, -0.13, 0.77)),
        'phone_ear': dict(el_l=(0.13, 0.21, 0.72), wr_l=(0.40, 0.14, 0.77), el_r=(0.16, -0.24, 0.86), wr_r=(0.10, -0.12, 1.12)),
        'postcard': dict(el_l=(0.20, 0.20, 0.78), wr_l=(0.42, 0.10, 0.88), el_r=(0.20, -0.20, 0.78), wr_r=(0.42, -0.10, 0.88)),
        'dish': dict(el_l=(0.22, 0.21, 0.82), wr_l=(0.50, 0.14, 0.86), el_r=(0.22, -0.21, 0.82), wr_r=(0.50, -0.02, 0.86)),
        'phone_hold': dict(el_l=(0.14, 0.20, 0.72), wr_l=(0.33, 0.06, 0.86), el_r=(0.14, -0.20, 0.72), wr_r=(0.33, -0.06, 0.86)),
        'reading': dict(el_l=(0.14, 0.21, 0.72), wr_l=(0.40, 0.14, 0.77), el_r=(0.14, -0.21, 0.72), wr_r=(0.36, -0.10, 0.80)),
    }[pose]
    J.update(arms)
    return {k: np.array(v)*s for k, v in J.items()}


def _orient(a, b):
    """quaternion turning +x onto the direction a -> b"""
    from mathutils import Vector
    d = Vector(tuple(b-a))
    return Vector((1.0, 0.0, 0.0)).rotation_difference(d.normalized())


def _meta(name, mat, coll, res=0.012):
    mb = bpy.data.metaballs.new(name)
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.6
    ob = bpy.data.objects.new(name, mb)
    coll.objects.link(ob)
    mb.materials.append(mat)
    return ob, mb


def _cap(mb, a, b, r, stiff=2.0):
    e = mb.elements.new()
    e.type = 'CAPSULE'
    e.co = tuple((a+b)/2)
    e.size_x = max(1e-3, float(np.linalg.norm(b-a))/2)
    e.radius = r
    e.stiffness = stiff
    e.rotation = _orient(a, b)
    return e


def _ell(mb, c, sx, sy, sz, r=1.0, stiff=2.0, rot=None):
    e = mb.elements.new()
    e.type = 'ELLIPSOID'
    e.co = tuple(c)
    e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.radius = r
    e.stiffness = stiff
    if rot is not None:
        e.rotation = rot
    return e


def _ball(mb, c, r, stiff=2.0):
    e = mb.elements.new()
    e.type = 'BALL'
    e.co = tuple(c)
    e.radius = r
    e.stiffness = stiff
    return e


def person(key, pose, mats, origin=(0, 0, 0), yaw_deg=0.0, coll=None, tag=None):
    """one person from CAST[key] in a pose, placed at origin (the floor under the pelvis), turned by yaw_deg about z
    (0: facing +x, the window). mats: dict of materials skin, top, bottom, hair, shoe, eye. Returns the objects."""
    spec = CAST[key]
    h = spec['h']
    s = h/1.65
    coll = coll or bpy.context.scene.collection
    tag = tag or key
    J = joints(pose, h)
    obs = []
    # Blender's metaball surface sits at about 0.575 of an element's size at stiffness 2 and threshold 0.6
    # ((1 - d^2/R^2)^3 = 0.3), so every size below is the wanted surface size / 0.575; overlapping elements merge.
    K = 1.0/0.575
    # the clothes: one torso (chest and belly), the shoulders, sleeves to the wrist; trousers to the ankle
    ob, mb = _meta(f'{tag}_top', mats['top'], coll); obs.append(ob)
    _ell(mb, (J['chest']+J['pelvis'])/2+np.array([0, 0, 0.05*s]), 0.105*K*s, 0.16*K*s, 0.25*K*s, r=1.0, stiff=2.0)
    _ell(mb, J['chest']+np.array([0, 0, 0.07*s]), 0.095*K*s, 0.18*K*s, 0.07*K*s, r=1.0, stiff=2.0)        # the shoulders
    for side in 'lr':
        _cap(mb, J['sh_'+side], J['el_'+side], 0.05*K*s, stiff=2.0)
        _cap(mb, J['el_'+side], J['wr_'+side]*0.9+J['el_'+side]*0.1, 0.043*K*s, stiff=2.0)
    ob, mb = _meta(f'{tag}_bottom', mats['bottom'], coll); obs.append(ob)
    _ell(mb, J['pelvis']+np.array([0, 0, 0.02*s]), 0.11*K*s, 0.165*K*s, 0.10*K*s, r=1.0, stiff=2.0)
    for side in 'lr':
        _cap(mb, J['hip_'+side], J['knee_'+side], 0.075*K*s, stiff=2.0)
        _cap(mb, J['knee_'+side], J['ankle_'+side]+np.array([0, 0, 0.04*s]), 0.057*K*s, stiff=2.0)
    # skin: the head (a slightly tall oval), the neck, the hands (mitten shapes)
    ob, mb = _meta(f'{tag}_skin', mats['skin'], coll); obs.append(ob)
    hc = J['head']
    _ell(mb, hc, 0.10*K*s, 0.09*K*s, 0.115*K*s, r=1.0, stiff=2.0)
    _cap(mb, J['neck']-np.array([0, 0, 0.06*s]), J['neck']+np.array([0.0, 0, 0.03*s]), 0.05*K*s, stiff=2.0)
    for side in 'lr':
        d = J['wr_'+side]-J['el_'+side]; d = d/np.linalg.norm(d)
        _ell(mb, J['wr_'+side]+d*0.04*s, 0.048*K*s, 0.03*K*s, 0.042*K*s, r=1.0, stiff=2.0, rot=_orient(J['el_'+side], J['wr_'+side]))
    # shoes
    ob, mb = _meta(f'{tag}_shoe', mats['shoe'], coll); obs.append(ob)
    for side in 'lr':
        _ell(mb, J['ankle_'+side]+np.array([0.05*s, 0, -0.035*s]), 0.095*K*s, 0.045*K*s, 0.035*K*s, r=1.0, stiff=2.0)
    # hair: a simple mass whose silhouette tells the person apart
    ob, mb = _meta(f'{tag}_hair', mats['hair'], coll); obs.append(ob)
    st = spec['hair_style']
    cap_c = hc+np.array([-0.015*s, 0, 0.025*s])
    if st in ('bun', 'bob', 'short', 'curls_short'):
        _ell(mb, cap_c, 0.107*K*s, 0.10*K*s, 0.105*K*s, r=1.0, stiff=2.0)
    if st == 'bun':
        _ball(mb, hc+np.array([-0.115*s, 0, 0.115*s]), 0.05*K*s, stiff=2.0)
    if st == 'bob':
        for side in (-1, 1):
            _ell(mb, hc+np.array([-0.03*s, side*0.085*s, -0.05*s]), 0.05*K*s, 0.03*K*s, 0.08*K*s, r=1.0, stiff=2.0)
        _ell(mb, hc+np.array([-0.07*s, 0, -0.05*s]), 0.04*K*s, 0.08*K*s, 0.08*K*s, r=1.0, stiff=2.0)
    if st in ('curls', 'curls_short'):
        n = 14 if st == 'curls' else 9
        for i in range(n):
            a = 2*math.pi*i/n
            up = 0.05+0.06*math.sin(1.7*i)**2
            _ball(mb, hc+np.array([-0.03*s+0.07*s*math.cos(a)*0.6, 0.10*s*math.sin(a), up*s]),
                  (0.05 if st == 'curls' else 0.04)*K*s, stiff=2.0)
    if st == 'fringe':                                   # grey fringe round the back, bald crown
        for i in range(9):
            a = math.pi*(0.35+1.3*i/8)
            _ball(mb, hc+np.array([0.095*s*math.cos(a)-0.01*s, 0.095*s*math.sin(a), -0.005*s]), 0.032*K*s, stiff=2.0)
    # the face: two dark dot eyes and a small mouth line on the head's surface, toward the window
    skin_ob = obs[2]
    dg = bpy.context.evaluated_depsgraph_get()
    ev = skin_ob.evaluated_get(dg)
    me = ev.to_mesh()
    Vh = np.array([v.co[:] for v in me.vertices]) if len(me.vertices) else np.zeros((0, 3))
    ev.to_mesh_clear()

    def surf(dy, dz):
        if len(Vh) == 0:
            return hc[0]+0.1*s
        m_ = (np.abs(Vh[:, 1]-(hc[1]+dy)) < 0.012*s) & (np.abs(Vh[:, 2]-(hc[2]+dz)) < 0.012*s) & (Vh[:, 0] > hc[0])
        return float(Vh[m_, 0].max()) if m_.any() else hc[0]+0.1*s
    for side in (-1, 1):
        ex = surf(side*0.038*s, 0.02*s)
        e = L.mesh_obj(f'{tag}_eye_{side}', *_sphere(np.array([ex-0.004*s, hc[1]+side*0.038*s, hc[2]+0.02*s]), 0.0125*s), mat=mats['eye'], coll=coll)
        obs.append(e)
    mpts = []
    for y in np.linspace(-0.026, 0.026, 7):
        z = -0.048+2.6*y*y
        mpts.append((surf(y*s, z*s)+0.001*s, hc[1]+y*s, hc[2]+z*s))
    obs.append(L.stroke_obj(f'{tag}_mouth', np.array(mpts), 0.0075*s, mats['eye'], flat_n=(1.0, 0.0, 0.0), coll=coll))
    # place and turn
    from mathutils import Matrix
    M = Matrix.Translation(tuple(origin)) @ Matrix.Rotation(math.radians(yaw_deg), 4, 'Z')
    for o in obs:
        o.matrix_world = M @ o.matrix_world
    return obs, J


def _sphere(c, r, sub=2):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    V = np.array([v.co[:] for v in bm.verts])+np.array(c); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return V, F.astype(np.int32)


def materials(key, lamp=None, lamp_k=0.35, amb=0.82, tag=None):
    """pre-lit materials for one person (the room lamp's pool warms them)"""
    spec = CAST[key]
    t = tag or key
    P = L.mat_prelit
    return dict(skin=P(f'{t}_skin', spec['skin'], lamp=lamp, lamp_r=1.1, lamp_k=lamp_k*0.8, amb=amb, noise=0.0),
                top=P(f'{t}_top', spec['top'], lamp=lamp, lamp_r=1.1, lamp_k=lamp_k, amb=amb, noise=0.02),
                bottom=P(f'{t}_bottom', spec['bottom'], lamp=lamp, lamp_r=1.1, lamp_k=lamp_k, amb=amb, noise=0.02),
                hair=P(f'{t}_hair', spec['hair'], lamp=lamp, lamp_r=1.1, lamp_k=lamp_k*0.6, amb=amb+0.05, noise=0.03),
                shoe=P(f'{t}_shoe', spec['shoe'], amb=amb, noise=0.0),
                eye=L.mat_emit(f'{t}_eye', '#2A201C'))
