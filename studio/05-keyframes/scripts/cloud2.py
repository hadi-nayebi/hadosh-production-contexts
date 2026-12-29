"""[05-keyframes copy of 04-style/bible/scripts/cloud2.py, round 3: _head_attrs reshapes every KD-tree query to (n, k), so
a distance band holding a single big head (k = 1 returns 1-D arrays) no longer fails (KF07); mat_cloud2 takes base_opaque
(R3-C2: a downward-facing base is opaque for the hero cloud); every other line is the bible's.]
Quadrillion style bible v2: the token cloud, one design (cloud TD pass, Dec 28).

Build (chosen by test, see style-bible.md section 5 and appendix G):
  1. heads are placed by design rules, never by noise: base masses at stated positions and sizes, then three
     generations of heads grown on each parent's exposed cap (a Fibonacci spiral on the cap, sizes from a fixed
     sequence), each generation half the size of its parent (1 : 0.5 : 0.25 : 0.125). Buried heads are culled.
  2. the heads (spheres) become one signed-distance grid (Geometry Nodes: Points to SDF Grid), whose union gives
     smooth domes meeting in crisp creases: the cauliflower read. One fillet pass rounds the creases a little.
  3. grid -> mesh, then (numpy) the whole cloud is squashed to 0.8 in height and cut flat at the condensation base;
     under each base mass the base sags in one soft hanging lobe.
  4. per-vertex design attributes, computed analytically from the heads (no ray casting): 'occ' = how far the point
     lies inside a crease between the BIG heads only (the value groups of the masses, never pits in small creases),
     'hgt' = height above the base (0..1 of the cloud's height), 'pool' = the honey glow pools on the underside.
  5. one painted material (mat_cloud2): three value groups (lit cream, soft lavender mid, calm mauve-grey base),
     no specular, no ray-traced occlusion, a soft alpha silhouette, honey only in the pools.
"""
import math
import time
import numpy as np
import bpy
from scipy.spatial import cKDTree
import blib
from blib import BP, L
from sflib import new_material

GA = math.pi*(3.0-math.sqrt(5.0))          # the golden angle: the spiral that places heads on a cap (a rule, not noise)
GENS = ((13, 0.50, 108.0), (9, 0.50, 92.0), (7, 0.50, 80.0))   # (children, size ratio, cap half-angle) per generation:
# enough children, over a wide enough cap, that they overlap and cover their parent (no smooth parent dome shows)
SIZE_SEQ = (1.0, 0.82, 0.93, 0.74, 0.88, 0.79, 0.97, 0.70)   # designed size rhythm of siblings (never an even row)

CLOUD2 = dict(
    top='#F8EADF', lit='#F2D3BE', mid='#C9A9B8', shade='#A48FAA', base='#4E4058', base_b='#6A5670',
    belly='#8C6A6C', belly_glow='#9A7468', base_thin='#8E7A92', rim='#FFE4C2', honey=BP['honey'], honey_hot='#F6C978',
    haze=BP['haze_dusk'], haze_D=7000.0, haze_max=0.72, edge=0.16, dab=0.0035,
)


# ------------------------------------------------------------------ heads (design rules)
def _cap_dirs(axis, n, theta_max, phase):
    """n directions on the cap of half-angle theta_max around axis, on a Fibonacci spiral (even, never in a row)"""
    a = np.asarray(axis, float); a /= np.linalg.norm(a)
    t = np.array([1.0, 0, 0]) if abs(a[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(a, t); u /= np.linalg.norm(u)
    v = np.cross(a, u)
    out = []
    for k in range(n):
        ct = 1.0 - (1.0-math.cos(theta_max))*(k+0.5)/n
        st = math.sqrt(max(0.0, 1.0-ct*ct))
        ph = phase + k*GA
        out.append(a*ct + (u*math.cos(ph)+v*math.sin(ph))*st)
    return out


def grow(masses, base, gens=GENS, centre=None, up_bias=0.70,
         crest_only_last=True, keep=None, sink=0.58):
    """masses: [(x, y, z, r)]. Returns heads [(x, y, z, r, level)]. Each generation: n children of ratio x the parent's
    radius on its exposed cap (half-angle in degrees), axis = up blended with the outward direction from the centre.
    keep(x, y, z, level) -> bool can drop heads outside the view (detail only where the camera sees it)."""
    H = [(x, y, z, r, 0) for (x, y, z, r) in masses]
    if centre is None:
        centre = np.mean(np.array([m[:3] for m in masses]), axis=0)
    centre = np.asarray(centre, float)
    gen = list(range(len(H)))
    for gi, (n, ratio, cap) in enumerate(gens):
        lvl = gi+1
        new = []
        for pi in gen:
            px, py, pz, pr, _ = H[pi]
            p = np.array([px, py, pz])
            out = p-centre
            out[2] = 0.0
            ln = np.linalg.norm(out)
            out = out/ln if ln > 1e-6 else np.zeros(3)
            if lvl >= 2:
                # keep growing away from the grandparent's side (outward and up)
                out = 0.5*out
            axis = np.array([0, 0, 1.0])*up_bias + out*(1.0-up_bias)
            if crest_only_last and lvl == len(gens):
                axis = np.array([0, 0, 1.0])*0.9 + out*0.1          # finest cauliflower only on the tops
            phase = (pi*GA*3.0 + lvl*1.3) % (2*math.pi)
            for k, d in enumerate(_cap_dirs(axis, n, math.radians(cap), phase)):
                rc = pr*ratio*SIZE_SEQ[(pi+k) % len(SIZE_SEQ)]
                c = p + d*(pr-sink*rc)
                if c[2]-0.25*rc < base:
                    continue
                if keep is not None and not keep(c[0], c[1], c[2], lvl):
                    continue
                new.append((c[0], c[1], c[2], rc, lvl, pi, d[0], d[1], d[2]))
        # cull buried heads: the child's outermost point lies inside another head (not its parent)
        allc = np.array([h[:3] for h in H]+[h[:3] for h in new])
        allr = np.array([h[3] for h in H]+[h[3] for h in new])
        tree = cKDTree(allc)
        kept = []
        for j, h in enumerate(new):
            c = np.array(h[:3]); rc = h[3]; par = h[5]; d = np.array(h[6:9])
            tip = c + d*rc*0.85            # the cap point that protrudes most, along its growth direction
            idx = tree.query_ball_point(tip, allr.max())
            buried = False
            for i in idx:
                if i == len(H)+j or i == par:
                    continue
                if np.linalg.norm(allc[i]-tip) < allr[i]*0.97:
                    buried = True
                    break
            if not buried:
                kept.append(h[:5])
        base_i = len(H)
        H += kept
        gen = list(range(base_i, len(H)))
    return H


def cell_masses(cx, cy, base, W, layout='bank'):
    """the base masses of one cumulus cell of width W (designed layouts, stated sizes)"""
    if layout == 'bank':           # a wide cell: a big central mass, a shoulder each side, one set back
        spec = ((-0.33, 0.04, 0.24), (0.0, -0.03, 0.31), (0.31, 0.06, 0.22), (0.12, 0.22, 0.20), (-0.15, 0.20, 0.19))
    elif layout == 'tower':        # a cell with one towering head
        spec = ((-0.26, 0.00, 0.22), (0.02, 0.02, 0.30), (0.28, -0.04, 0.21), (0.04, 0.05, 0.22))
    elif layout == 'seed':         # the newborn seed: flat-based, wider than tall, three heads
        spec = ((-0.24, 0.0, 0.26), (0.06, 0.02, 0.32), (0.30, -0.02, 0.22))
    else:
        raise ValueError(layout)
    out = []
    for i, (fx, fy, fr) in enumerate(spec):
        r = fr*W
        # the masses sit high on the condensation level, so the flat base is narrower than the cloud and the round
        # sides bulge out above it (a cumulus foot), never a plate under a dome
        lift = (0.58, 0.66, 0.56, 0.62, 0.60)[i % 5] if layout == 'bank' else (0.58, 0.64, 0.56, 1.10)[i % 4] if layout == 'tower' else (0.56, 0.62, 0.55)[i % 3]
        z = base + r*lift
        out.append((cx+fx*W, cy+fy*W, z, r))
    return out


# ------------------------------------------------------------------ mesh (Geometry Nodes SDF union)
def _gn_group(voxel, fillet, cut=None, mean_it=2):
    ng = bpy.data.node_groups.new('cloud_sdf', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'r'
    mp = N.new('GeometryNodeMeshToPoints')
    sd = N.new('GeometryNodePointsToSDFGrid')
    sd.inputs['Voxel Size'].default_value = voxel
    ng.links.new(gi.outputs[0], mp.inputs['Mesh'])
    ng.links.new(na.outputs[0], mp.inputs['Radius'])
    ng.links.new(mp.outputs[0], sd.inputs['Points'])
    na2 = N.new('GeometryNodeInputNamedAttribute'); na2.data_type = 'FLOAT'; na2.inputs['Name'].default_value = 'r'
    ng.links.new(na2.outputs[0], sd.inputs['Radius'])
    g = sd.outputs[0]
    if fillet > 0:
        fl = N.new('GeometryNodeSDFGridFillet')
        fl.inputs['Iterations'].default_value = fillet
        ng.links.new(g, fl.inputs['Grid'])
        g = fl.outputs[0]
    if mean_it > 0:      # measured: the mean and fillet filters open holes in the mesh (bright chips); off by default
        mn = N.new('GeometryNodeSDFGridMean')
        mn.inputs['Width'].default_value = 1
        mn.inputs['Iterations'].default_value = mean_it
        ng.links.new(g, mn.inputs['Grid'])
        g = mn.outputs[0]
    if cut is not None:
        # the condensation base: intersect with a half-space box (clean flat base, no folded clamp)
        (cx, cy, cz), (sx, sy, sz) = cut
        cb = N.new('GeometryNodeMeshCube')
        cb.inputs['Size'].default_value = (sx, sy, sz)
        tf = N.new('GeometryNodeTransform')
        tf.inputs['Translation'].default_value = (cx, cy, cz)
        ng.links.new(cb.outputs[0], tf.inputs['Geometry'])
        ms = N.new('GeometryNodeMeshToSDFGrid')
        ms.inputs['Voxel Size'].default_value = voxel
        ms.inputs['Band Width'].default_value = 3
        ng.links.new(tf.outputs[0], ms.inputs['Mesh'])
        bo = N.new('GeometryNodeSDFGridBoolean')
        bo.operation = 'INTERSECT'
        ng.links.new(g, bo.inputs[1])
        ng.links.new(ms.outputs[0], bo.inputs[1])
        g = bo.outputs[0]
    gm = N.new('GeometryNodeGridToMesh')
    gm.inputs['Threshold'].default_value = 0.0
    gm.inputs['Adaptivity'].default_value = 0.0
    ng.links.new(g, gm.inputs['Grid'])
    ng.links.new(gm.outputs[0], go.inputs[0])
    return ng


def _head_attrs(V, hd, lv, occ_d, squash):
    """per-vertex design attributes from the heads (smooth functions of position): lobe and big-form normals,
    crease occlusion between the big masses, the local head radius and the raw cleft"""
    n = len(V)
    from scipy.spatial import cKDTree
    big = hd[lv <= 1]
    tree = cKDTree(big[:, :3])
    # outward normal from the nearest head surface (the union's gradient)
    allt = cKDTree(hd[:, :3])
    k = min(16, len(hd))
    dist, idx = allt.query(V, k=k)
    # the nearest heads by centre can miss a big head whose surface is nearer: add the nearest big heads too
    big_i = np.nonzero(lv <= 1)[0]
    kbig = min(6, len(big_i))
    _, ibb = tree.query(V, k=kbig)
    ibb = big_i[np.atleast_2d(ibb).reshape(n, -1)]
    idx = np.concatenate([idx.reshape(n, -1), ibb], axis=1)
    dist = np.linalg.norm(V[:, None, :]-hd[idx, :3], axis=-1)
    sdf_all = dist - hd[idx, 3]
    Rk = hd[idx, 3]
    # the lobe normal: each head shades as its own sphere (a lit cap, a shaded underside), and neighbouring heads
    # meet in a crisp but soft value step (softmin over the nearest heads, width 6 % of each head's radius); every
    # attribute below is a smooth function of position (no nearest-owner switch, which drew stripes and flakes)
    wl = np.exp(-(sdf_all - sdf_all.min(axis=1, keepdims=True))/(0.06*Rk))
    R = np.sum(wl*Rk, axis=1)/np.sum(wl, axis=1)
    dl = (V[:, None, :]-hd[idx, :3])/np.maximum(dist[..., None], 1e-6)
    nl = np.sum(wl[..., None]*dl, axis=1)
    nrm = nl/np.maximum(np.linalg.norm(nl, axis=1, keepdims=True), 1e-6)
    dpush = np.maximum(occ_d*R*2.0, occ_d*big[:, 3].mean()*0.6)
    q = V + nrm*dpush[:, None]
    kb = min(10, len(big))
    db, ib = tree.query(q, k=kb)
    db, ib = np.reshape(db, (n, -1)), np.reshape(ib, (n, -1))
    sq = np.min(db - big[ib, 3], axis=1)
    occ = 1.0 - np.clip(sq/dpush, 0.0, 1.0)
    occ = np.clip((occ-0.15)/0.85, 0.0, 1.0)
    # the big-form normal: a smooth union of the base masses and the first generation only. The painted value
    # groups follow the big masses; the small heads only modulate them (a painter's simplification)
    kb2 = min(8, len(big))
    db2, ib2 = tree.query(V, k=kb2)
    db2, ib2 = np.reshape(db2, (n, -1)), np.reshape(ib2, (n, -1))
    Rb = big[ib2, 3]
    sd2 = (db2-Rb)/Rb
    w = np.exp(-6.0*(sd2-sd2.min(axis=1, keepdims=True)))
    dirs = (V[:, None, :]-big[ib2, :3])/np.maximum(db2[..., None], 1e-6)
    nb = np.sum(w[..., None]*dirs, axis=1)
    nb[:, 2] /= squash          # the squash flattens the form: its normals tilt up
    nb /= np.maximum(np.linalg.norm(nb, axis=1, keepdims=True), 1e-6)
    nl[:, 2] /= squash
    nl /= np.maximum(np.linalg.norm(nl, axis=1, keepdims=True), 1e-6)
    s2 = np.sort(sdf_all/Rk, axis=1)
    cleft = 1.0-np.clip((s2[:, 1]-s2[:, 0])/0.16, 0.0, 1.0)
    return nl, nb, occ, R, cleft


def cloud_mesh(name, heads, base, voxel=None, fillet=0, squash=0.80, lobe_sag=0.12, pools=(), coll=None,
               occ_d=0.30, height=None, tuck=0.55, base_band=0.16, mean_it=0):
    """heads -> one closed mesh with design attributes. pools: [(x, y, radius)] honey glow pools on the underside."""
    hd = np.array([h[:4] for h in heads], float)
    lv = np.array([h[4] for h in heads], int)
    rmin = hd[:, 3].min()
    voxel = voxel or rmin/3.5
    me = bpy.data.meshes.new(name+'_pts')
    me.from_pydata([tuple(p) for p in hd[:, :3]], [], [])
    a = me.attributes.new('r', 'FLOAT', 'POINT')
    a.data.foreach_set('value', hd[:, 3].astype(np.float32))
    ob = bpy.data.objects.new(name+'_src', me)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new('sdf', 'NODES')
    lo = hd[:, :3]-hd[:, 3:4]; hi = hd[:, :3]+hd[:, 3:4]
    lo = lo.min(axis=0)-20*voxel; hi = hi.max(axis=0)+20*voxel
    cut = (((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, (base+hi[2])/2), (hi[0]-lo[0], hi[1]-lo[1], hi[2]-base))
    mod.node_group = _gn_group(voxel, fillet, cut, mean_it)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    m2 = bpy.data.meshes.new_from_object(ev)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    m2.name = name
    n = len(m2.vertices)
    V = np.empty(n*3, np.float32); m2.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float)
    # analytic normal-free attributes need the unsquashed position: big-head crease occlusion
    CH = 250000
    parts = [_head_attrs(V[a0:a0+CH], hd, lv, occ_d, squash) for a0 in range(0, n, CH)]
    nl, nb, occ, R, cleft = (np.concatenate([p[k] for p in parts]) for k in range(5))
    del parts
    # squash about the base, then flatten it with a soft roll (softplus), so the edge rounds instead of a plate rim
    # squash about the base (the base plane itself stays)
    h = np.maximum(V[:, 2]-base, 0.0)*squash
    V[:, 2] = base + h
    # the base: normals turn smoothly to face down over a band above the condensation level (no hard rim: the
    # round heads roll into the flat base the way a cumulus foot does)
    hb = base_band*hd[lv == 0, 3].mean()
    wb = np.clip(1.0-h/hb, 0.0, 1.0)
    wb = wb*wb*(3.0-2.0*wb)
    down = np.array([0.0, 0.0, -1.0])
    nl = nl*(1.0-wb[:, None]) + down*wb[:, None]
    nb = nb*(1.0-wb[:, None]) + down*wb[:, None]
    nl /= np.maximum(np.linalg.norm(nl, axis=1, keepdims=True), 1e-6)
    nb /= np.maximum(np.linalg.norm(nb, axis=1, keepdims=True), 1e-6)
    under = h < 0.6*voxel
    # the painted cleft: where two heads meet, a thin soft line (the second-nearest head's surface is almost as
    # near as the owner's); small heads only, so it draws the cauliflower, never pits between the big masses
    cleft *= np.clip(1.0-wb*2.0, 0.0, 1.0)
    m0 = hd[lv == 0]
    m1 = hd[lv == 1]
    sag = np.zeros(n)
    for (x, y, z, r) in m0:      # one soft hanging pouch per base mass, summed smoothly (no disc edges)
        d2 = ((V[:, 0]-x)**2 + (V[:, 1]-y)**2)/(0.70*r)**2
        sag += np.exp(-2.0*d2) * r*lobe_sag
    for (x, y, z, r) in m1:      # smaller pouches under the first-generation heads that stand low on the masses
        if z-base > 1.2*r:
            continue
        d2 = ((V[:, 0]-x)**2 + (V[:, 1]-y)**2)/(0.80*r)**2
        sag += np.exp(-2.0*d2) * r*lobe_sag*0.8
    V[:, 2] -= sag*wb             # the whole foot band drops with its pouch: one soft surface, no step at the rim
    # height above the base, 0..1
    top = height or (V[:, 2].max()-base)
    hgt = np.clip((V[:, 2]-base)/max(top, 1.0), 0.0, 1.0)
    # column thickness over each point (0..1): the base is darker under the thick cores, lighter under thin edges
    from scipy.spatial import cKDTree as _KD
    t2 = _KD(hd[:, :2])
    rmax = hd[:, 3].max()
    thick = np.zeros(n)
    CH = 200000
    foot = np.nonzero(wb > 0.0)[0]          # only the foot band needs it (the base colour is used only there)
    thick[:] = np.inf
    big0 = hd[lv <= 1]
    t2 = _KD(big0[:, :2])
    rmax = big0[:, 3].max()
    for a0 in range(0, len(foot), CH):
        ids = foot[a0:a0+CH]
        Vc = V[ids, :2]
        lst = t2.query_ball_point(Vc, rmax)
        for ii, js in zip(ids, lst):
            if not js:
                thick[ii] = 0.0
                continue
            js = np.asarray(js)
            d2 = np.sum((big0[js, :2]-V[ii, :2])**2, axis=1)
            thick[ii] = np.max(big0[js, 2] + np.sqrt(np.maximum(big0[js, 3]**2-d2, 0.0)) - base)
    fin = np.isfinite(thick)
    thick[~fin] = np.percentile(thick[fin], 98) if fin.any() else 1.0
    thick = np.clip(thick/max(np.percentile(thick[fin], 98) if fin.any() else 1.0, 1.0), 0.0, 1.0)
    pool = np.zeros(n)
    for (x, y, r) in pools:
        d2 = ((V[:, 0]-x)**2 + (V[:, 1]-y)**2)/r**2
        pool = np.maximum(pool, np.exp(-1.6*d2))
    pool *= np.clip(1.0-(V[:, 2]-base+sag)/(0.25*top), 0.0, 1.0)
    m2.vertices.foreach_set('co', V.astype(np.float32).ravel())
    # drop enclosed voids and specks: connected components under 1.5 % of the vertices
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    ev = np.empty(len(m2.edges)*2, np.int32); m2.edges.foreach_get('vertices', ev); ev = ev.reshape(-1, 2)
    ncomp, lab = connected_components(coo_matrix((np.ones(len(ev)), (ev[:, 0], ev[:, 1])), shape=(n, n)), directed=False)
    cnt = np.bincount(lab)
    bad = cnt[lab] < 0.015*n
    if bad.any():
        import bmesh
        bm = bmesh.new(); bm.from_mesh(m2)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(bad)[0]], context='VERTS')
        bm.to_mesh(m2); bm.free()
        keep = ~bad
        occ, hgt, pool, nl, nb, cleft, thick = occ[keep], hgt[keep], pool[keep], nl[keep], nb[keep], cleft[keep], thick[keep]
    o_dropped = int(bad.sum())
    at = m2.attributes.new('nlobe', 'FLOAT_VECTOR', 'POINT')
    at.data.foreach_set('vector', nl.astype(np.float32).ravel())
    at = m2.attributes.new('nbig', 'FLOAT_VECTOR', 'POINT')
    at.data.foreach_set('vector', nb.astype(np.float32).ravel())
    for nm, arr in (('occ', occ), ('hgt', hgt), ('pool', pool), ('cleft', cleft), ('thick', thick)):
        at = m2.attributes.new(nm, 'FLOAT', 'POINT')
        at.data.foreach_set('value', arr.astype(np.float32))
    m2.materials.clear()
    m2.update()
    m2.shade_smooth()
    o2 = bpy.data.objects.new(name, m2)
    (coll or bpy.context.scene.collection).objects.link(o2)
    o2['heads'] = len(heads)
    o2['voxel'] = voxel
    o2['dropped_verts'] = o_dropped
    le = np.empty(len(m2.loops), np.int32); m2.loops.foreach_get('edge_index', le)
    o2['boundary_edges'] = int(np.sum(np.bincount(le, minlength=len(m2.edges)) == 1))   # 0 = closed (no chips)
    return o2


# ------------------------------------------------------------------ the one cloud material
def mat_cloud2(name, look=blib.LOOK_DUSK, c=None, glow=0.0, scale=1.0, opaque=False):
    """the painted cloud (one material for every view). A painter's model of a sunlit cumulus at dusk:
    - the light value comes from the BIG form (nbig), so a whole mass is one lit plane and one shade plane, not a
      ball gradient per head; the small heads only add a soft modulation and a painted cleft line where they meet
      (the cauliflower), never dark pits;
    - three value groups through one ramp: lit cream tops, a soft lavender mid, a calm mauve-grey base; the step
      from mid to lit is a soft painted edge, broken by the dab field (no speckle, no specular);
    - shade is luminous (cloud scatters light): the shaded side never falls below the mid lavender except toward
      the base, which goes mauve-grey by height and by facing down;
    - thin edges glow: a silver lining on silhouettes that face away from the key, a faint light rim everywhere;
    - honey only in the glow pools under the base (where words enter) and, for the seed and film, from within."""
    c = dict(CLOUD2, **(c or {}))
    import acts as _acts
    c.update(_acts.CLOUD_ACT.get(_acts.act(), {}))
    import os as _os, json as _js
    if _os.environ.get('CLOUD_C'):
        c.update(_js.loads(_os.environ['CLOUD_C']))
    if _os.environ.get('CLOUD_OPAQUE'):
        opaque = True
    m, b = new_material(name)
    geo = b.geo()
    tc = b.node('ShaderNodeTexCoord')
    oc = tc.outputs['Object']
    bf = blib.brush_field(b, b.vmath('SCALE', oc, scale=1.0/scale), scale=c['dab'], aniso=(1.0, 1.0, 1.6), seed=3.0, detail=1.0, fine=0.0)
    N = geo.outputs['Normal']
    Nb = b.attr('nbig', 'GEOMETRY').outputs['Vector']
    Nl = b.attr('nlobe', 'GEOMETRY').outputs['Vector']
    det = c.get('detail', 0.12)
    Ns = b.vmath('NORMALIZE', b.vmath('ADD', b.vmath('SCALE', Nb, scale=1.0-det), b.vmath('SCALE', Nl, scale=det)))
    Lk = b.vmath('NORMALIZE', b.vec(look['key_dir']))
    occ = b.attr('occ', 'GEOMETRY').outputs['Fac']
    hgt = b.attr('hgt', 'GEOMETRY').outputs['Fac']
    pool = b.attr('pool', 'GEOMETRY').outputs['Fac']
    cleft = b.attr('cleft', 'GEOMETRY').outputs['Fac']
    nk = b.dot(Ns, Lk)
    nz = b.sep(Ns)[2]
    nzl = b.sep(Nl)[2]
    keyw = b.clamp01(b.add(0.42, b.mul(0.58, nk)))           # wrapped key: scattering lights past the terminator
    skyw = b.clamp01(b.add(0.40, b.mul(0.60, nz)))           # the sky dome from above
    v = b.add(b.mul(keyw, c.get('key_w', 0.72)), b.mul(skyw, c.get('sky_w', 0.28)))
    v = b.mul(v, b.sub(1.0, b.mul(occ, c.get('occ_k', 0.30))))          # the big masses' value groups only
    v = b.mul(v, b.add(0.62, b.mul(0.38, b.smooth(0.0, 0.50, hgt))))      # darker toward the foot
    v = b.mul(v, b.add(0.80, b.mul(0.20, b.smooth(-0.70, 0.05, nz))))   # undersides turn to shade (big form only)
    v = b.sub(v, b.mul(cleft, c.get('cleft_k', 0.045)))                 # the painted cleft between small heads
    dcam = b.camdist()
    dabk = b.mul(c.get('dab_k', 0.045), b.sub(1.0, b.smooth(c.get('dab_far0', 1500.0), c.get('dab_far1', 4000.0), dcam)))
    v = b.add(v, b.mul(dabk, b.sub(bf, 0.5)))                         # the dabs fade before they alias
    rn = b.node('ShaderNodeValToRGB')
    cr = rn.color_ramp
    cr.interpolation = 'LINEAR'
    stops = c.get('stops') or [(0.0, c['base']), (0.22, c['base_b']), (0.36, c['shade']), (0.48, c['mid']),
                               (0.55, c['mid']), (0.70, c['lit']), (0.84, c['top']), (1.0, c['top'])]
    cr.elements[0].position = 0.0; cr.elements[0].color = L(stops[0][1])
    cr.elements[1].position = 1.0; cr.elements[1].color = L(stops[-1][1])
    for (pp, hx) in stops[1:-1]:
        e = cr.elements.new(pp); e.color = L(hx)
    b._set(rn.inputs['Fac'], v)
    col = rn.outputs['Color']
    # the base itself (normals down): calm mauve-grey, lighter on the lobes' bellies toward the afterglow
    und = b.mul(b.smooth(-0.10, -0.85, nz), b.sub(1.0, b.smooth(0.05, 0.30, hgt)))   # the foot only, by the big form;
    # a wide blend, so the lit side rolls into the dark base with no drawn line
    Lb = b.vmath('NORMALIZE', b.vec((look['key_dir'][0], look['key_dir'][1], -0.05)))
    bl = b.smooth(0.56, 0.95, b.add(0.5, b.mul(0.5, b.dot(Ns, Lb))))
    ucol = b.mix(b.mul(bl, 0.85), b.rgb(c['base']), b.rgb(c['belly']))    # only the pouches' flanks toward the afterglow
    ucol = b.mix(b.smooth(0.0, 0.45, b.sub(1.0, b.smooth(-0.98, -0.6, nz))), ucol, b.rgb(c['base_b']))   # lighter at the rim
    thick = b.attr('thick', 'GEOMETRY').outputs['Fac']
    ucol = b.mix(b.mul(0.55, b.smooth(0.85, 0.25, thick)), ucol, b.rgb(c['base_thin']))     # thin edges let light through
    col = b.mix(und, col, ucol)
    # honey pools (where words enter): a soft round glow from within the base
    pk = b.smooth(0.0, 1.0, pool)
    warm = b.mix(b.smooth(0.25, 0.9, pool), b.rgb(c['belly_glow']), b.rgb(c['honey']))
    warm = b.mix(b.mul(0.6, b.smooth(0.85, 1.0, pool)), warm, b.rgb(c['honey_hot']))
    col = b.mix(b.mul(pk, c.get('pool_k', 0.72)), col, warm)
    if glow > 0:
        col = b.mix(glow, col, b.cadd(b.cscale(col, 0.55), b.cscale(b.rgb(c['honey']), 0.6)))
    # thin edges glow: silver lining where the silhouette faces away from the key, a faint light rim elsewhere
    I = geo.outputs['Incoming']
    facing = b.math('ABSOLUTE', b.dot(N, I))
    facing_b = b.math('ABSOLUTE', b.dot(Nb, I))          # the big form's silhouette only (no ring round every head)
    back = b.clamp01(b.mul(b.dot(I, Lk), -1.0))
    edge = b.mul(b.smooth(0.30, 0.0, facing), b.smooth(0.65, 0.25, facing_b))
    rim = b.mul(edge, b.add(c.get('rim_base', 0.25), b.mul(0.75, back)))
    rim = b.mul(rim, b.smooth(-0.3, 0.3, nz))
    col = b.mix(b.mul(rim, c.get('rim_k', 0.65)), col, b.rgb(c['rim']))
    d = b.camdist()
    f = b.mul(b.sub(1.0, b.math('EXPONENT', b.math('DIVIDE', b.mul(d, -1.0), c['haze_D']))), c['haze_max'])
    col = b.mix(f, col, b.rgb(c['haze']))
    if opaque:
        alpha = 1.0
    else:
        e = c['edge']
        alpha = b.smooth(0.0, b.add(e*0.4, b.mul(e*0.6, bf)), facing)
        if c.get('base_opaque'):
            # [05-keyframes R3-C2] the base seen nearly edge-on (the hero cloud from the sea or the street) is opaque:
            # the soft silhouette alpha let the warm sky through the whole underside, a lighter slab under the cloud
            alpha = b.math('MAXIMUM', alpha, b.smooth(-0.25, -0.65, nz))
    b.out_emission(col, alpha=alpha)
    return m


# ------------------------------------------------------------------ the deck: rows of cells, built in distance bands
CELL_W = (760.0, 640.0, 820.0, 700.0, 590.0, 780.0)      # designed width rhythm along a row
LAYOUTS = ('bank', 'tower', 'bank', 'bank', 'tower', 'bank')


def deck_cells(x0, x1, y0, y1, base=600.0, row_pitch=640.0, overlap=0.90, row_shift=0.5, angle_deg=28.0):
    """cells of the deck: rows of overlapping cells, the rows closer than a cell is deep, so the bases merge into one
    continuous ceiling (a stratocumulus deck) with only small sky openings where two cells of a row part. The rows run
    at angle_deg to the x axis (never parallel to a street or the frame), alternate rows shifted by half a cell.
    Every width, layout and offset comes from the designed sequences above (no noise). The region [x0,x1]x[y0,y1]
    is covered in the rotated frame."""
    ca, sa = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    us = [x*ca+y*sa for (x, y) in corners]
    vs = [-x*sa+y*ca for (x, y) in corners]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    cells = []
    r = 0
    v = v0
    while v < v1:
        u = u0 - (row_shift*CELL_W[r % len(CELL_W)] if r % 2 else 0.0)
        k = r*2
        while u < u1:
            Wc = CELL_W[k % len(CELL_W)]
            lay = LAYOUTS[(k+r) % len(LAYOUTS)]
            uc, vc = u+Wc/2, v + (0.06 if k % 2 else -0.05)*row_pitch
            x, y = uc*ca - vc*sa, uc*sa + vc*ca
            if x0 <= x <= x1 and y0 <= y <= y1:
                cells.append((x, y, Wc, lay, angle_deg))
            u += Wc*overlap
            k += 1
        v += row_pitch
        r += 1
    return cells


def deck_heads(cells, base, cam, band, px_rad=0.0024, gens=None, rmin_abs=0.0):
    """heads of the cells whose centres lie in the camera-distance band [d0, d1); a head is kept only where it is a
    few pixels across from cam (px_rad = its angular radius threshold) and at least rmin_abs (a few voxels)"""
    gens = gens or GENS
    d0, d1 = band
    cam = np.asarray(cam, float)
    H = []
    for cell in cells:
        cx, cy, Wc, lay = cell[:4]
        ang = math.radians(cell[4]) if len(cell) > 4 else 0.0
        dc = np.linalg.norm(np.array([cx, cy, base+200.0])-cam)
        if not (d0 <= dc < d1):
            continue
        ms0 = cell_masses(0.0, 0.0, base, Wc, lay)
        ca, sa = math.cos(ang), math.sin(ang)
        ms = [(cx + x*ca - y*sa, cy + x*sa + y*ca, z, r) for (x, y, z, r) in ms0]
        ng = len(gens)
        while ng > 0 and min(m[3] for m in ms)*0.5**ng < max(px_rad*dc, rmin_abs)*0.8:
            ng -= 1
        hs = grow(ms, base, gens=gens[:ng]) if ng > 0 else [(x, y, z, r, 0) for (x, y, z, r) in ms]
        hs = [h for h in hs if h[3] >= max(px_rad*np.linalg.norm(np.array(h[:3])-cam), rmin_abs)]
        H += hs
    return H


def build_deck(cam, x0, x1, y0, y1, base=600.0, bands=((0.0, 1300.0, 3.2), (1300.0, 2700.0, 6.0), (2700.0, 6000.0, 12.0), (6000.0, 15000.0, 26.0)), far=None,
               look=blib.LOOK_DUSK, pools_at=(), coll=None, name='deck', px_rad=0.0028, mat_c=None):
    """the token deck as seen from cam: the cells of deck_cells over [x0, x1] x [y0, y1], one mesh per distance band
    (voxel per band: detail only where a head is a few pixels across). pools_at: [(x, y, r)] honey pools in the
    base where words enter (near cells only). Returns the objects and stats."""
    cells = deck_cells(x0, x1, y0, y1, base=base)
    mat = mat_cloud2(name, look, c=mat_c)
    obs, st = [], []
    for bi, (d0, d1, vox) in enumerate(bands):
        H = deck_heads(cells, base, cam, (d0, d1), px_rad=px_rad, rmin_abs=2.6*vox)
        if not H:
            continue
        rmin = min(h[3] for h in H)
        vx = max(vox, rmin/3.2)
        pl = [p for p in pools_at if d0 <= np.hypot(p[0]-cam[0], p[1]-cam[1]) < d1]
        t0 = time.time()
        ob = cloud_mesh(f'{name}_b{bi}', H, base, voxel=vx, pools=pl, coll=coll)
        ob.data.materials.append(mat)
        obs.append(ob)
        st.append(dict(band=(d0, d1), heads=len(H), voxel=round(vx, 2), verts=len(ob.data.vertices), boundary_edges=ob['boundary_edges'], build_s=round(time.time()-t0, 1)))
        print('DECK band', st[-1], flush=True)
    if far:
        t0 = time.time()
        ob = far_ceiling(f'{name}_far', cam, base, far[0], far[1], coll=coll)
        ob.data.materials.append(mat)
        obs.append(ob)
        st.append(dict(band=far, verts=len(ob.data.vertices), build_s=round(time.time()-t0, 1)))
        print('DECK far', st[-1], flush=True)
    return obs, st


def far_ceiling(name, cam, base, d0, d1, angle_deg=28.0, lam=(700.0, 430.0), sag=34.0, smooth_from=2000.0,
                smooth_to=4200.0, step=40.0, coll=None):
    """the deck beyond the near cells, seen from below: one continuous base (nothing above a closed base shows from
    under it) with rows of soft hanging pouches on the deck's own row grid (the cells' width and row pitch, rotated
    like the rows), easing into a smooth gradient with distance (R83-1). Its near edge sits a few metres above the
    near cells' base, hidden behind their pouches."""
    cam = np.asarray(cam, float)
    n = int(2*d1/step)+1
    xs = cam[0] + np.linspace(-d1, d1, n)
    ys = cam[1] + np.linspace(-d1, d1, n)
    X, Y = np.meshgrid(xs, ys)
    D = np.hypot(X-cam[0], Y-cam[1])
    ca, sa = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    U = X*ca + Y*sa
    Vv = -X*sa + Y*ca
    # two incommensurate row grids (the cells' widths 700 and 590 m along a row), so the pouches never form a moire
    p = (0.5+0.5*np.cos(2*math.pi*U/lam[0])) * (0.5+0.5*np.cos(2*math.pi*Vv/lam[1]))
    p = 0.65*p + 0.35*(0.5+0.5*np.cos(2*math.pi*(U+0.31*Vv)/590.0))*(0.5+0.5*np.cos(2*math.pi*(Vv-0.2*U)/510.0))
    p = p**1.6                                   # pouches round below, creases between them
    ease = np.clip((D-smooth_from)/(smooth_to-smooth_from), 0.0, 1.0)
    ease = ease*ease*(3-2*ease)
    Z = base + 5.0 - sag*p*(1.0-ease) - sag*0.35*ease
    # normals of the surface (pointing down)
    dzdx = np.gradient(Z, xs, axis=1)
    dzdy = np.gradient(Z, ys, axis=0)
    Nn = np.stack([dzdx, dzdy, -np.ones_like(Z)], axis=-1)
    Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True)
    V = np.stack([X, Y, Z], axis=-1).reshape(-1, 3)
    idx = np.arange(n*n).reshape(n, n)
    q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], axis=-1).reshape(-1, 4)
    qc = D[:-1, :-1].ravel()
    q = q[(qc >= d0) & (qc <= d1)]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(len(q)*4); me.loops.foreach_set('vertex_index', q.astype(np.int32).ravel())
    me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, len(q)*4, 4, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(q), 4, np.int32))
    me.update(); me.validate()
    Nf = Nn.reshape(-1, 3)
    for nm in ('nlobe', 'nbig'):
        at = me.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', Nf.astype(np.float32).ravel())
    for nm in ('occ', 'hgt', 'pool', 'cleft', 'thick'):
        at = me.attributes.new(nm, 'FLOAT', 'POINT'); at.data.foreach_set('value', np.zeros(len(V), np.float32))
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    # drop unused vertices
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free()
    return ob
