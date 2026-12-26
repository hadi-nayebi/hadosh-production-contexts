import bpy, json, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; cam = sc.camera
def proj(p):
    v = w2c(sc, cam, p); return [round(v.x*1280, 1), round((1-v.y)*720, 1)]
out = {}
print('FRAMES', sc.frame_start, sc.frame_end)
for b in ['longship', 'canoe', 'hovercraft', 'speedboat']:
    w = bpy.data.objects['Word | '+b]
    out[b] = dict(parent=w.parent.name if w.parent else None,
                  children=[(c.name, c.type, list(c.scale), list(c.location)) for c in w.children],
                  dscale=list(w.delta_scale), scale=list(w.scale), dloc=list(w.delta_location),
                  anim=bool(w.animation_data and w.animation_data.action),
                  fc=[(c.data_path, c.array_index, len(c.keyframe_points)) for c in (w.animation_data.action.fcurves if w.animation_data and w.animation_data.action else [])][:12])
    g = bpy.data.objects.get('Glaze | '+b); r = bpy.data.objects.get('Rim | '+b)
    out[b]['glaze_parent'] = g.parent.name if g and g.parent else None
    out[b]['rim_parent'] = r.parent.name if r and r.parent else None
    pp = w.parent
    chain = []
    while pp: chain.append(pp.name); pp = pp.parent
    out[b]['chain'] = chain
for f in (2680, 2903, 3331, 4084):
    sc.frame_set(f)
    row = {}
    for b in ['longship', 'canoe', 'hovercraft', 'speedboat', 'kayak', 'houseboat']:
        w = bpy.data.objects['Word | '+b]
        row[b] = dict(pos=proj(w.matrix_world.translation), ws=round(w.matrix_world.to_scale().y, 4))
    out['f%d' % f] = row
# heads candidates for item 19
out['W4b_mats'] = [m.name for m in bpy.data.materials if 'W4b' in m.name or 'glow W3' in m.name]
users = {}
for o in bpy.data.objects:
    for s in getattr(o, 'material_slots', []):
        if s.material and ('W4b' in s.material.name or 'glow W3' in s.material.name):
            users.setdefault(s.material.name, []).append(o.name)
out['W4b_users'] = users
for mn in out['W4b_mats']:
    m = bpy.data.materials[mn]
    nodes = [(n.name, n.type, [i.name for i in n.inputs][:3]) for n in m.node_tree.nodes]
    ad = m.node_tree.animation_data
    fcs = []
    if ad and ad.action:
        for c in ad.action.fcurves:
            fcs.append((c.data_path, c.array_index, [(round(k.co.x), round(k.co.y, 3)) for k in c.keyframe_points][:40]))
    out[mn] = dict(nodes=nodes, fcs=fcs)
ep = bpy.data.objects.get('B017 | Era ticket.001')
out['ticket'] = dict(dscale=list(ep.delta_scale), scale=list(ep.scale), dloc=list(ep.delta_location), children=[c.name for c in ep.children]) if ep else None
json.dump(out, open(sys.argv[-1], 'w'), indent=1, default=str)
def ppu_up(o):
    p = o.matrix_world.translation
    up = (o.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    a = w2c(sc, cam, p); b = w2c(sc, cam, p+up*0.01)
    return ((Vector(((b.x-a.x)*1280, (b.y-a.y)*720))).length)*100
def em_px(o): return ppu_up(o)*o.matrix_world.to_scale().y*o.data.size
res = {}
for f in (2680, 3331, 4084):
    sc.frame_set(f); row = {}
    for w in [o for o in bpy.data.objects if o.name.startswith('Word | ')]:
        inks = [c for c in w.children if c.type == 'FONT']
        if inks: row[w.name[7:]] = round(em_px(inks[0]), 2)
    res[f] = row
t = bpy.data.objects.get('B017 | Era ticket.001')
tk = {}
if t:
    fonts = [c for c in t.children_recursive if c.type == 'FONT']
    tk['fonts'] = [(c.name, c.data.body) for c in fonts]
    for f in range(250, 700, 10):
        sc.frame_set(f)
        tk[f] = [round(em_px(c), 2) for c in fonts] + [round(t.matrix_world.to_scale().x, 3), t.hide_render]
json.dump(dict(em=res, ticket=tk), open(sys.argv[-1]+'.em.json', 'w'), indent=0, default=str)
