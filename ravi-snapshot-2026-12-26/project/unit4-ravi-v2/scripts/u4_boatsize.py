# Unit 4 v3 step 1: boat names to a true 20 px ascender (review/JOIN34.md: RENDER_GLYPH 0.82 was calibrated
# on ink incl. descender, so names render 17-18 px). Scale every boat-name ink and its card by K about the
# card centre; card border width in px kept. Key times untouched (no keyed props are edited).
# blender -b IN.blend -P u4_boatsize.py -- inspect|apply OUT.blend K
import bpy, sys, json, hashlib
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]
mode, out = A[0], A[1]; K = float(A[2]) if len(A) > 2 else 1.14

def key_signature():
    rows = sorted([a.name, c.data_path, c.array_index, [round(k.co.x, 3) for k in c.keyframe_points]]
                  for a in bpy.data.actions for c in a.fcurves)
    return [hashlib.sha256(json.dumps(rows).encode()).hexdigest(), len(rows), sum(len(r[3]) for r in rows)]
def packed():
    return {im.name: hashlib.sha256(im.packed_file.data).hexdigest()[:16] for im in bpy.data.images if im.packed_file}
def keyed_paths(idb):
    ad = getattr(idb, 'animation_data', None)
    return sorted({c.data_path for c in ad.action.fcurves}) if ad and ad.action else []

sig0 = key_signature(); rep = dict(mode=mode, K=K, sig_before=sig0, packed_before=packed(), boats={})
boats = sorted(o.name.split('| ')[1] for o in bpy.data.objects if o.name.startswith('Word | '))
done_mesh = set()
for b in boats:
    root = bpy.data.objects['Word | ' + b]
    inks = [c for c in root.children if c.type == 'FONT']
    glazes = [bpy.data.objects['Glaze | ' + b]] + [o for o in root.children if o.name == 'Clear plate | Glaze | ' + b]
    rims = [bpy.data.objects['Rim | ' + b]] + [o for o in root.children if o.name == 'Clear plate | Rim | ' + b]
    info = dict(inks=[(i.name, i.data.align_x, i.data.align_y, list(i.location), list(i.scale), keyed_paths(i), keyed_paths(i.data)) for i in inks],
                glaze=[(g.name, g.data.name, g.parent.name if g.parent else None, list(g.location), keyed_paths(g)) for g in glazes],
                rim=[(r.name, r.data.name, r.parent.name if r.parent else None, list(r.location), keyed_paths(r)) for r in rims])
    rep['boats'][b] = info
    if mode != 'apply': continue
    for i in inks:
        assert not any('scale' in p for p in keyed_paths(i)), i.name
        i.scale = tuple(v * K for v in i.scale)
    def dims(me):
        xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
        return max(xs) - min(xs), max(ys) - min(ys)
    gw, gh = dims(glazes[0].data)
    for objs, is_rim in ((glazes, False), (rims, True)):
        for o in objs:
            me = o.data
            if me.name in done_mesh: continue
            done_mesh.add(me.name)
            w, h = dims(me)
            tw, th = (gw * K + (w - gw), gh * K + (h - gh)) if is_rim else (w * K, h * K)
            dw, dh = (tw - w) / 2, (th - h) / 2
            for v in me.vertices:
                v.co.x += dw if v.co.x > 1e-6 else (-dw if v.co.x < -1e-6 else 0)
                v.co.y += dh if v.co.y > 1e-6 else (-dh if v.co.y < -1e-6 else 0)
            me.update()
sig1 = key_signature(); rep['sig_after'] = sig1; rep['packed_after'] = packed()
rep['frames'] = [bpy.context.scene.frame_start, bpy.context.scene.frame_end]; rep['objects'] = len(bpy.data.objects)
json.dump(rep, open(out + '.boatsize.json', 'w'), indent=1, default=str)
print('SIG', sig0, sig1, 'SAME' if sig0 == sig1 else 'DIFF')
if mode == 'apply':
    assert sig0 == sig1
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=True)
print('BOATSIZE DONE', mode)
