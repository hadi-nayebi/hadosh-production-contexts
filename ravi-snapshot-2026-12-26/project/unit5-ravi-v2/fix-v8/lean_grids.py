# U5-APPLY lean grids (exec'd inside apply_u5.py after its helpers; uses world_at, fcurves, sparse, set_keys, O, FAR, FAR_OLD).
# Root cause of the 4.5 GB scene: g3_build_u5v7 bakes every grid as 2 x 10,564 segment objects (own mesh + action each)
# under ~110 per-frame-keyed line empties per grid, plus per-frame-keyed ring/Z pieces. Replace each grid by:
#   '<grid> | line Px'  empty parented to its Hub (identity rotation), scale = L*g keyed sparse (event size / grow)
#   '<grid> | line Py'  empty child of Px, local X = world Y (reader reads grid Y from it)
#   '<grid> | lean mesh' ONE mesh child of Px: every segment's tube in Px-local (L) units, per-vertex colour = the
#                        segment's designed rgb + peak alpha (fade/cap); object alpha = envelope E(f) keyed sparse.
# Positions verified against the baked objects on sampled in-window frames (<=1e-4 u centre lines), alpha <=0.01.
import statistics
LEAN = {}
def _grid_objs(g):
    return [o for o in bpy.data.objects if o.name.startswith(g + ' | ')]
def _lean_material():
    m = bpy.data.materials.get('Origin grid • lean emission')
    if m: return m
    m = bpy.data.materials.new('Origin grid • lean emission'); m.use_nodes = True
    n = m.node_tree.nodes; n.clear(); L_ = m.node_tree.links.new
    out = n.new('ShaderNodeOutputMaterial'); info = n.new('ShaderNodeObjectInfo')
    att = n.new('ShaderNodeVertexColor'); att.layer_name = 'grid'
    mulc = n.new('ShaderNodeMix'); mulc.data_type = 'RGBA'; mulc.blend_type = 'MULTIPLY'; mulc.inputs[0].default_value = 1.0
    mula = n.new('ShaderNodeMath'); mula.operation = 'MULTIPLY'
    e = n.new('ShaderNodeEmission'); tr = n.new('ShaderNodeBsdfTransparent'); mix = n.new('ShaderNodeMixShader')
    L_(att.outputs['Color'], mulc.inputs[6]); L_(info.outputs['Color'], mulc.inputs[7]); L_(mulc.outputs[2], e.inputs[0])
    L_(att.outputs['Alpha'], mula.inputs[0]); L_(info.outputs['Alpha'], mula.inputs[1])
    L_(tr.outputs[0], mix.inputs[1]); L_(e.outputs[0], mix.inputs[2]); L_(mula.outputs[0], mix.inputs[0]); L_(mix.outputs[0], out.inputs[0])
    return m

def lean_grid(g, hub_name, hub_new, hub_old, windows):
    obs = _grid_objs(g)
    px_old = bpy.data.objects[g + ' | line Px']
    lineparents = [o for o in obs if o.type == 'EMPTY' and ' | line ' in o.name and ' | seg ' not in o.name]
    segs = [o for o in obs if ' | seg ' in o.name]
    others = [o for o in obs if o not in lineparents and o not in segs]     # ring / Z / Z head
    # reference frame: middle of the longest window, grown (Px scale at its window max)
    wa, wb = max(windows, key=lambda w: w[1] - w[0])
    fref = (wa + wb) // 2
    Mpx = world_at(px_old, fref); Lref = Mpx.to_scale().x; org = Mpx.translation.copy()
    assert abs((org - hub_old).length) < 2e-3, (g, 'old Px origin not at old hub', org, hub_old)
    # per-segment peak alpha and rgb (J6: envelope 0 / peak / peak / 0 per window)
    peak, rgb = {}, {}
    for s in segs:
        fc = fcurves(s).get(('color', 3))
        peak[s.name] = max(k.co[1] for k in fc.keyframe_points) if fc else s.color[3]
        rgb[s.name] = [fcurves(s)[('color', i)].evaluate(fref) if ('color', i) in fcurves(s) else s.color[i] for i in range(3)]
    ref = max(segs, key=lambda s: peak[s.name])
    fcr = fcurves(ref)[('color', 3)]
    E = {int(round(k.co[0])): (k.co[1] / peak[ref.name] if peak[ref.name] > 0 else 0.) for k in fcr.keyframe_points}
    # geometry in Px-local L units relative to the old origin (grid axes are world after FA-J2)
    verts, faces, vcol = [], [], []
    halfs = []
    for lp in lineparents:
        Mlp = world_at(lp, fref)
        halfs.append(Mlp.to_scale().y)
        for s in [c for c in segs if c.parent is lp]:
            base = len(verts)
            me = s.data
            for v in me.vertices:
                w = Mlp @ (s.matrix_basis @ v.co)
                verts.append(tuple((w - org) / Lref))
                vcol.append((*rgb[s.name], peak[s.name]))
            for p in me.polygons:
                faces.append(tuple(base + i for i in p.vertices))
    mesh = bpy.data.meshes.new(g + ' | lean mesh')
    mesh.from_pydata(verts, [], faces); mesh.update()
    ca = mesh.color_attributes.new('grid', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', [c for t in vcol for c in t])
    mesh.materials.append(_lean_material())
    hub = FF.hub(hub_name, location=tuple(hub_new))
    coll = px_old.users_collection[0]
    # scale track of the old Px (event size L, grow g), sparse
    sc_keys = sparse({f: (abs(world_at(px_old, f).to_scale().x),) * 3 for f in FR}, 1e-7)
    LEAN[g] = dict(old=[o for o in lineparents + segs], others=others, sc_keys=sc_keys, E=E, mesh=mesh, coll=coll,
                   hub=hub, hub_new=hub_new.copy(), hub_old=hub_old.copy(), fref=fref, Lref=Lref, org=org,
                   halfs=(min(halfs), max(halfs)), nseg=len(segs), nverts=len(verts))
    return LEAN[g]

def lean_verify(g, frames):
    """Old baked centre lines / alpha vs the lean mesh, BEFORE the old objects are removed."""
    d = LEAN[g]; shift = d['hub_new'] - d['hub_old']
    segs = [o for o in d['old'] if ' | seg ' in o.name]
    worst_p, worst_a, worst_w = 0., 0., 0.
    pk = {}
    for s in segs:
        fc = fcurves(s).get(('color', 3)); pk[s.name] = max(k.co[1] for k in fc.keyframe_points) if fc else s.color[3]
    efc = d['E']; ef = sorted(efc)
    def E_at(f):
        if f <= ef[0]: return efc[ef[0]]
        if f >= ef[-1]: return efc[ef[-1]]
        for a, b in zip(ef, ef[1:]):
            if a <= f <= b: return efc[a] + (efc[b] - efc[a]) * (f - a) / (b - a)
    sk = d['sc_keys']; sf = sorted(sk)
    def S_at(f):
        if f <= sf[0]: return sk[sf[0]][0]
        if f >= sf[-1]: return sk[sf[-1]][0]
        for a, b in zip(sf, sf[1:]):
            if a <= f <= b: return sk[a][0] + (sk[b][0] - sk[a][0]) * (f - a) / (b - a)
    sample = segs[::37]
    for f in frames:
        S = S_at(f)
        for s in sample:
            lp = s.parent; Mlp = world_at(lp, f)
            xs = [v.co.x for v in s.data.vertices]
            for x in (min(xs), max(xs)):
                old_w = Mlp @ Vector((x, 0, 0)) + shift
                # same point in the lean mesh: reference-frame mapping, then current scale
                Mref = world_at(lp, d['fref'])
                p = (Mref @ Vector((x, 0, 0)) - d['org']) / d['Lref']
                new_w = d['hub_new'] + p * S
                worst_p = max(worst_p, (old_w - new_w).length)
            fc = fcurves(s).get(('color', 3))
            olda = fc.evaluate(f) if fc else s.color[3]
            worst_a = max(worst_a, abs(olda - pk[s.name] * E_at(f)))
    return dict(worst_pos_u=worst_p, worst_alpha=worst_a, frames=len(frames), segs_sampled=len(sample))

def lean_commit(g):
    d = LEAN[g]
    hub = d['hub']
    px = bpy.data.objects.new(g + ' | line Px.lean', None); d['coll'].objects.link(px)
    px.parent = hub; px.matrix_parent_inverse.identity(); px.empty_display_size = .01; px.hide_render = True
    py = bpy.data.objects.new(g + ' | line Py.lean', None); d['coll'].objects.link(py)
    py.parent = px; py.matrix_parent_inverse.identity(); py.rotation_mode = 'XYZ'; py.rotation_euler = (0, 0, math.pi / 2); py.hide_render = True
    lm = bpy.data.objects.new(g + ' | lean mesh', d['mesh']); d['coll'].objects.link(lm)
    lm.parent = px; lm.matrix_parent_inverse.identity(); lm.visible_shadow = False; lm['flat'] = True; lm['bloom'] = .04
    set_keys(px, 'scale', d['sc_keys'])
    lm.color = (1, 1, 1, 0)
    set_keys(lm, 'color', {f: (1., 1., 1., e) for f, e in d['E'].items()})
    # ring / Z / Z head pieces: keep, move with the grid to the new hub, decimate their per-frame keys
    shift = d['hub_new'] - d['hub_old']
    moved = 0
    for o in d['others']:
        inv3 = (o.parent.matrix_world.to_3x3().inverted() if o.parent else Matrix.Identity(3))
        dl = inv3 @ shift
        fc = fcurves(o)
        for i in range(3):
            c = fc.get(('location', i))
            if c:
                for k in c.keyframe_points:
                    k.co[1] += dl[i]; k.handle_left[1] += dl[i]; k.handle_right[1] += dl[i]
            else:
                o.location[i] += dl[i]
        moved += 1
    # remove old objects (meshes and actions with them), then rename the lean empties to the reader names
    old = d['old']
    meshes = {o.data for o in old if o.type == 'MESH' and o.data}
    acts = {o.animation_data.action for o in old if o.animation_data and o.animation_data.action}
    bpy.data.batch_remove(list(old)); bpy.data.batch_remove([m for m in meshes if m.users == 0]); bpy.data.batch_remove([a for a in acts if a.users == 0])
    _FC.clear()
    px.name = g + ' | line Px'; py.name = g + ' | line Py'
    return dict(moved_others=moved, removed_objects=len(old), removed_meshes=len(meshes), removed_actions=len(acts))
