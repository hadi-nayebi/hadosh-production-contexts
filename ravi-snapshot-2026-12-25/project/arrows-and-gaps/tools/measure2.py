import bpy, re, json, sys, math
import numpy as np
argv = sys.argv[sys.argv.index('--')+1:]
out = argv[0]; step = int(argv[1]) if len(argv) > 1 else 4
sc = bpy.context.scene
W, H = sc.render.resolution_x, sc.render.resolution_y
unit = sc.get('unit')
dg = bpy.context.evaluated_depsgraph_get()
import os
PAT = re.compile(os.environ.get('APAT') or r'arrow|head|shaft|vector|cone|pointer|step|\barc\b|^arc |trial|heading|lift line|bend|mean|axis|curl|curly|spindle|keyline|traveller|ray', re.I)
EXCL = re.compile(os.environ.get('AEXCL') or r'label|word|tag|text|caption|plate|letter|title|pill|enamel|notch|grid|division|readout|leaf|pencil|sheen|light on', re.I)

def lesson(o):
    p = o
    while p:
        if 'lesson' in p.keys():
            return p['lesson']
        p = p.parent
    return None

def chain(o):
    names = []
    p = o
    while p:
        names.append(p.name); p = p.parent
    return names

scene_objs = set(o.name for o in sc.objects)
cands = []
for o in sc.objects:
    if o.type not in ('MESH', 'CURVE'):
        continue
    ch = chain(o)
    hit = any(PAT.search(n) for n in ch[:3]) or (o.data and PAT.search(o.data.name or ''))
    if not hit:
        continue
    if EXCL.search(o.name) or (o.data and EXCL.search(o.data.name or '')):
        continue
    L = lesson(o)
    if unit is not None and L is not None and L != unit:
        continue
    cands.append(o)

extra=[]
names=set(o.name for o in cands)
for o in list(cands):
    if o.parent is not None and ('head' in o.name.lower()):
        root=o.parent.parent if o.parent.parent is not None and 'head' in o.parent.name.lower() else o.parent
        for c in root.children_recursive:
            if c.type in ('MESH','CURVE') and c.name not in names and not EXCL.search(c.name):
                cands.append(c); names.add(c.name)
def role(o):
    n = (o.name + ' ' + (o.data.name if o.data else '')).lower()
    if 'head' in n or 'cone' in n or n.startswith('arrowhead') or ' tip' in n: return 'head'
    if 'shaft' in n or 'rod' in n or n.startswith('arc ') or 'run' in n or 'stroke' in n or 'line' in n: return 'shaft'
    return 'other'

local = {}
for o in cands:
    if o.type == 'MESH':
        me = o.data
        v = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', v)
        local[o.name] = v.reshape(-1, 3).astype('f8')
    else:
        ev = o.evaluated_get(dg)
        try:
            me = ev.to_mesh()
            v = np.array([vv.co[:] for vv in me.vertices], 'f8'); ev.to_mesh_clear()
        except Exception:
            v = np.zeros((0, 3))
        local[o.name] = v

def proj_matrix():
    cam = sc.camera
    P = cam.calc_matrix_camera(dg, x=W, y=H, scale_x=sc.render.pixel_aspect_x, scale_y=sc.render.pixel_aspect_y)
    V = cam.matrix_world.inverted()
    return np.array(P @ V)

def project(M, pts):
    h = np.c_[pts, np.ones(len(pts))] @ M.T
    w = h[:, 3:4]
    ndc = h[:, :3]/np.where(np.abs(w) < 1e-9, 1e-9, w)
    x = (ndc[:, 0]*.5+.5)*W; y = (1-(ndc[:, 1]*.5+.5))*H
    return np.c_[x, y], w[:, 0]

def visible_alpha(o):
    a = 1.0
    try: a = float(o.color[3])
    except Exception: pass
    return a

def measure(o, M):
    if o.hide_render: return None
    mw = np.array(o.matrix_world)
    if abs(np.linalg.det(mw[:3, :3])) < 1e-12: return None
    a = visible_alpha(o)
    if a < .02: return None
    lv = local[o.name]
    if len(lv) < 2: return None
    wv = np.c_[lv, np.ones(len(lv))] @ mw.T
    xy, w = project(M, wv[:, :3])
    if (w <= 0).any(): return None
    if xy[:, 0].max() < 0 or xy[:, 0].min() > W or xy[:, 1].max() < 0 or xy[:, 1].min() > H: return None
    # axis: local Z if mesh is elongated along z (cones/lathes/rods), else PCA
    zr = np.ptp(lv[:, 2]); xr = max(np.ptp(lv[:, 0]), np.ptp(lv[:, 1]))
    if zr > 0 and lv[:, 2].argmax() is not None and o.type == 'MESH' and (zr >= .3*xr):
        zmin, zmax = lv[:, 2].min(), lv[:, 2].max()
        ends = np.array([[0, 0, zmin, 1], [0, 0, zmax, 1]]) @ mw.T
        exy, _ = project(M, ends[:, :3])
        ax = exy[1]-exy[0]
    else:
        c = xy-xy.mean(0)
        u, s, vt = np.linalg.svd(c, full_matrices=False)
        ax = vt[0]*np.ptp(c @ vt[0])
    n = np.linalg.norm(ax)
    if n < 1e-6:
        d = np.array([1., 0.]); length = 0.
    else:
        d = ax/n
    perp = np.array([-d[1], d[0]])
    length = float(np.ptp(xy @ d)); width = float(np.ptp(xy @ perp))
    # depth ratio: 3D world length vs projected (foreshortening), and near/far width
    return dict(len=round(length, 1), wid=round(width, 1), cx=round(float(xy[:, 0].mean()), 1), cy=round(float(xy[:, 1].mean()), 1),
                bb=[round(float(xy[:, 0].min())), round(float(xy[:, 1].min())), round(float(xy[:, 0].max())), round(float(xy[:, 1].max()))], a=round(a, 2))

recs = {o.name: dict(role=role(o), type=o.type, data=o.data.name if o.data else None, parent=chain(o)[1:4], nverts=len(local[o.name]),
                     mat=(o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else None),
                     bevel=(float(o.data.bevel_depth) if o.type == 'CURVE' else None), vis=[], ins=[], best=None) for o in cands}
frames = list(range(sc.frame_start, sc.frame_end+1, step))
for f in frames:
    sc.frame_set(f)
    M = proj_matrix()
    for o in cands:
        m = measure(o, M)
        if m is None: continue
        r = recs[o.name]; r['vis'].append(f)
        inside = m['bb'][0]>=8 and m['bb'][1]>=8 and m['bb'][2]<=W-8 and m['bb'][3]<=H-8
        m['inside']=inside
        if inside: r['ins'].append((m['len'],m['wid']))
        key = (inside, m['len']*max(m['wid'], .1))
        if r['best'] is None or key > (r['best'][1]['inside'], r['best'][1]['len']*max(r['best'][1]['wid'], .1)):
            r['best'] = (f, m)
# compress visibility into spans
for r in recs.values():
    v = r.pop('vis'); spans = []
    for f in v:
        if spans and f-spans[-1][1] <= step: spans[-1][1] = f
        else: spans.append([f, f])
    r['spans'] = spans
    ins=r.pop('ins')
    if ins:
        a=np.array(ins); r['med']=[round(float(np.median(a[:,0])),1),round(float(np.median(a[:,1])),1)]; r['nins']=len(ins)
    else: r['med']=None; r['nins']=0
recs = {k: v for k, v in recs.items() if v['spans']}
json.dump(dict(scene=sc.name, unit=unit, range=[sc.frame_start, sc.frame_end], step=step, file=bpy.data.filepath, n=len(recs), objs=recs), open(out, 'w'))
print('DONE', len(cands), 'candidates', len(recs), 'visible')
