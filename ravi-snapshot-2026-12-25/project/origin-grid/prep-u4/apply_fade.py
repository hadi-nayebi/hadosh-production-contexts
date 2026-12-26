"""Unit 4 speed-reference grid: smooth fade to zero at the oval edge (Hadi, Dec 23 19:50:
"it has to disappear and fade out not sharply end").
Writes a per-vertex POINT float attribute 'fade' on the 36 'B037 | Parallel to ...' line meshes, using the
kit profile (kit/origin_grid.py fade_of_rho): rho = oval radius in Suspended-XY space (EX 3.36, EY 2.35),
fade = 1 - smoothstep((rho - 0.5) / 0.5). The fast tabletop renderer (opening/fast, patched) draws faded
meshes as a translucent overlay; for native Cycles the same attribute drives a Transparent/Glow mix.
Nothing else changes: no keys, no colours, no widths. Usage:
 blender -b IN.blend -t 1 --python-exit-code 1 -P apply_fade.py -- OUT.blend REPORT.json"""
import bpy, sys, json, hashlib, math
out, rep = sys.argv[sys.argv.index('--')+1:][:2]
EX, EY, FADE_START = 3.36, 2.35, .50
def ease(x): x = min(1., max(0., x)); return x*x*(3-2*x)
def fade_of_rho(r): return 1. - ease((r - FADE_START)/(1. - FADE_START))
def sig():
    h = hashlib.sha256(); n = k = 0
    for a in sorted(bpy.data.actions, key=lambda a: a.name):
        for c in sorted(a.fcurves, key=lambda c: (c.data_path, c.array_index)):
            n += 1; ts = [round(p.co[0], 4) for p in c.keyframe_points]; k += len(ts)
            h.update(f"{a.name}|{c.data_path}|{c.array_index}|{ts}".encode())
    return h.hexdigest(), n, k
def valsig():
    h = hashlib.sha256()
    for a in sorted(bpy.data.actions, key=lambda a: a.name):
        for c in sorted(a.fcurves, key=lambda c: (c.data_path, c.array_index)):
            h.update(str([(round(p.co[1], 6), round(p.handle_left[1], 6), round(p.handle_right[1], 6)) for p in c.keyframe_points]).encode())
    return h.hexdigest()
s0, v0 = sig(), valsig()
lines = sorted((o for o in bpy.data.objects if o.name.startswith('B037 | Parallel to ') and o.type == 'MESH'), key=lambda o: o.name)
assert len(lines) == 36, len(lines)
assert len({o.data.name for o in lines}) == 36, 'line meshes must not be shared'
info = {}
mats_done = set()
for o in lines:
    assert o.parent and o.parent.name == 'B037 | Suspended XY'
    hist = 'history' in o.name
    off = o.location.x if hist else o.location.y
    me = o.data
    if 'fade' in me.attributes: me.attributes.remove(me.attributes['fade'])
    at = me.attributes.new('fade', 'FLOAT', 'POINT')
    vals = []
    for v in me.vertices:
        px, py = (off, v.co.y) if hist else (v.co.x, off)
        r = math.hypot(px/EX, py/EY)
        vals.append(fade_of_rho(r))
    at.data.foreach_set('value', vals)
    # Width: the old taper took each ribbon to zero width at the oval edge. In the 2x2-sample tabletop pass a
    # ribbon thinner than the sample spacing drops out all at once: that drop-out IS the hard, jagged end.
    # So the taper now stops where the brightness fade starts (rho = FADE_START): width inside is unchanged,
    # beyond it the width holds and the brightness alone takes the line to exactly zero. (The kit grid does
    # the same: widths held on screen, alpha fades.)
    wi = 0 if hist else 2                      # ribbon width axis: history lines x, size lines z
    falls = []
    for v in me.vertices:
        px, py = (off, v.co.y) if hist else (v.co.x, off)
        falls.append(1 - (px/EX)**2 - (py/EY)**2)
    est = sorted(abs(v.co[wi]) / f**1.48 for v, f in zip(me.vertices, falls) if f > .3 and abs(v.co[wi]) > 1e-7)
    if not est:                                # outermost lines: taper base from the per-line maximum
        est = [max(abs(v.co[wi]) for v in me.vertices) / max(max(falls), 1e-3)**1.48]
    wbase = est[len(est)//2]
    hold = (1 - FADE_START**2)**1.48
    moved_inside = 0.
    for v, f in zip(me.vertices, falls):
        sgn = 1. if v.co[wi] >= 0 else -1.
        new = wbase * max(f, 1 - FADE_START**2)**1.48 if f > 0 else wbase * hold
        rho2 = 1 - f
        if rho2 < FADE_START**2: moved_inside = max(moved_inside, abs(abs(v.co[wi]) - new))
        co = v.co.copy(); co[wi] = sgn * new; v.co = co
    me.update()
    info[o.name] = {"wbase": round(wbase, 6), "max_width_change_inside_fade_start": moved_inside, "off": round(off, 4), "peak": round(max(vals), 4), "zero_verts": sum(1 for x in vals if x <= 1e-6)}
    m = o.active_material
    if m and m.name not in mats_done:       # native Cycles parity: Attribute 'fade' mixes Glow with Transparent
        nt = m.node_tree; N = nt.nodes
        glow, outn = N['Glow'], N['Material Output']
        if 'Fade mix' not in N:
            attr = N.new('ShaderNodeAttribute'); attr.name = 'Fade attr'; attr.attribute_name = 'fade'; attr.attribute_type = 'GEOMETRY'
            tr = N.new('ShaderNodeBsdfTransparent'); tr.name = 'Fade clear'
            mix = N.new('ShaderNodeMixShader'); mix.name = 'Fade mix'
            nt.links.new(attr.outputs['Fac'], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(glow.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], outn.inputs['Surface'])
        mats_done.add(m.name)
# The two principal axes (brighter main lines, children of 'B037 | History' / 'B037 | Size') are plain
# 2-ring tubes along local Z that stop inside the oval. Same profile on their own extent: rho = |z| / half
# length, fade over the outer 50% to exactly 0 at each end. They get 48 rings along the length (shape and
# radius unchanged) so the fade can vary along them.
import bmesh
for name in ('Principal measure', 'Principal measure.001'):
    o = bpy.data.objects[name]; me = o.data
    assert me.users == 1 and o.parent and o.parent.parent and o.parent.parent.name == 'B037 | Suspended XY', name
    bm = bmesh.new(); bm.from_mesh(me)
    zs = [v.co.z for v in bm.verts]; half = max(abs(z) for z in zs)
    if len(bm.verts) <= 40:     # not yet subdivided
        long = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > half]
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=47, use_grid_fill=False)
        bm.to_mesh(me); me.update()
    bm.free()
    if 'fade' in me.attributes: me.attributes.remove(me.attributes['fade'])
    at = me.attributes.new('fade', 'FLOAT', 'POINT')
    vals = [fade_of_rho(abs(v.co.z) / half) for v in me.vertices]
    at.data.foreach_set('value', vals)
    info[name] = {"half_length": round(half, 4), "verts": len(me.vertices), "rings": len({round(v.co.z, 5) for v in me.vertices})}
    m = o.active_material
    if m and m.name not in mats_done and 'Glow' in m.node_tree.nodes:
        nt = m.node_tree; N = nt.nodes; glow, outn = N['Glow'], N['Material Output']
        if 'Fade mix' not in N:
            attr = N.new('ShaderNodeAttribute'); attr.name = 'Fade attr'; attr.attribute_name = 'fade'; attr.attribute_type = 'GEOMETRY'
            tr = N.new('ShaderNodeBsdfTransparent'); tr.name = 'Fade clear'
            mix = N.new('ShaderNodeMixShader'); mix.name = 'Fade mix'
            nt.links.new(attr.outputs['Fac'], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(glow.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], outn.inputs['Surface'])
        mats_done.add(m.name)
s1, v1 = sig(), valsig()
assert s0 == s1, 'key-time signature changed'
assert v0 == v1, 'key values changed'
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=False)
json.dump({"lines": info, "materials": sorted(mats_done), "key_signature": {"sha": s0[0], "curves": s0[1], "keys": s0[2]},
           "values_unchanged": v0 == v1, "out": out}, open(rep, 'w'), indent=1)
print("FADE OK", len(lines), "lines", len(mats_done), "materials", s0[1], "curves", s0[2], "keys")
