"""Build one character (or all) and save each as its own .blend (collection CH_<name>, armature <name>_rig).
Usage: MESA_SHADER_CACHE_DISABLE=true python3.13 cbuild.py [name ...]"""
import os
import sys
import math
import time
import numpy as np
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ccore
import chead
import chair
import cbody
import crig
import cmat
from cdesigns import CAST, ORDER

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BLEND = os.environ.get('P3_BLEND_OUT') or os.path.join(ROOT, 'blend')   # pass 3: iterate in a scratch folder, publish when clean


def build_glasses(d, hp, coll, W):
    g = d['glasses']
    ex, ey, ez, er = hp['eye']
    parts = []
    rr = er * 1.5
    for sx in (1, -1):
        c = np.array([sx * ex, ey - er * 1.25, ez + 0.005])
        a = np.linspace(0, 2 * math.pi, 49)
        e = 2.0 if g['shape'] == 'round' else 4.0
        ca, sa = np.cos(a), np.sin(a)
        x = np.sign(ca) * np.abs(ca) ** (2 / e) * rr * (1.0 if g['shape'] == 'round' else 1.12)
        z = np.sign(sa) * np.abs(sa) ** (2 / e) * rr * (1.0 if g['shape'] == 'round' else 0.82)
        P = np.stack([c[0] + x, np.full_like(x, c[1]) + 0.02 * (x * sx / rr) ** 2 * 0.0, c[2] + z], 1)
        P, s, L = ccore.resample(P, 0.012)
        V, F, U, par = ccore.loft(P, lambda s: (0.011, 0.011, 0.011, 2.0), n=6, front0=(0, -1, 0))
        parts.append((V, F, U))
        # temple arm: from the outer rim back to the ear
        p0 = c + np.array([sx * rr, 0, 0.01])
        p1 = np.array([sx * (hp['cran'][0] + 0.02), 0.06, ez - 0.01])
        P, s, L = ccore.resample(np.array([p0, p0 + np.array([sx * 0.04, 0.05, 0]), p1]), 0.02)
        V, F, U, par = ccore.loft(P, lambda s: (0.01, 0.007, 0.007, 2.0), n=6, front0=(0, 0, 1), cap1='round')
        parts.append((V, F, U))
    # bridge
    c0 = np.array([ex - rr, ey - er * 1.25, ez + 0.02]); c1 = c0 * np.array([-1, 1, 1])
    mid = np.array([0, ey - er * 1.25 - 0.01, ez + 0.05])
    P, s, L = ccore.resample(np.array([c0, mid, c1]), 0.01)
    V, F, U, par = ccore.loft(P, lambda s: (0.01, 0.01, 0.01, 2.0), n=6, front0=(0, 0, 1))
    parts.append((V, F, U))
    V, F, U = ccore.merge_geo(parts)
    return ccore.mesh_object(d['name'] + '_glasses', W(V), F, coll, uvs=U)


def build(name, save=True):
    t0 = time.time()
    d = CAST[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    coll = bpy.data.collections.new('CH_' + name)
    sc.collection.children.link(coll)
    J = cbody.skeleton(d)
    h = J['h']
    nt = J['neck_top']

    def W(p):
        return nt + h * (np.asarray(p) - chead.PIVOT)

    def W_inv(p):
        return (np.asarray(p) - nt) / h + chead.PIVOT
    hi = chead.build_head(d, coll, W)
    hi['W'] = W
    hair = chair.build_hair(d, hi['f_nosock'], hi['V'], hi['F'], coll, W)
    glasses = build_glasses(d, hi['hp'], coll, W) if d.get('glasses') else None
    top_parts = cbody.build_top(d, J, coll)
    bot_parts = cbody.build_bottom(d, J, coll)
    shoe_parts = cbody.build_shoes(d, J, coll)
    arm_parts = cbody.build_forearms(d, J, coll) if d['top'].get('sleeve') == 'rolled' else []
    hands, hbones, dors, tdors = cbody.build_hands(d, J, coll)
    rig = crig.build_armature(d, J, hi, (hbones, dors, tdors), coll)
    # ---- weights + bind
    for ob, tag in top_parts + bot_parts + shoe_parts + arm_parts + [(hands, 'hands')]:
        crig.weight_part(ob, tag, rig)
    crig.weight_part(hi['head'], 'head', rig, W_inv=W_inv)
    rigid_map = [(hair, 'head'), (hi['mouth'], 'head')] + [(e, 'head') for e in hi['ears']]
    if glasses:
        rigid_map.append((glasses, 'head'))
    for e in hi['eyes']:
        rigid_map.append((e['ob'], 'eye.' + e['side']))
        for c in e['catch']:
            rigid_map.append((c, 'eye.' + e['side']))
    for l in hi['lids']:
        rigid_map += [(l['up'], 'lidU.' + l['side']), (l['lo'], 'lidL.' + l['side'])]
    for b in hi['brows']:
        rigid_map.append((b['ob'], 'brow.' + b['side']))
    for ob, bn in rigid_map:
        crig.rigid(ob, bn)
    deform = [o for o in coll.objects if o.type == 'MESH']
    for ob in deform:
        crig.bind(ob, rig)
        lv = 1
        ccore.add_subsurf(ob, view=1, render=2 if not ob.name.endswith(('_buttons', '_strings')) else 1)
    # ---- materials
    hp = hi['hp']
    skin = cmat.skin_material(name + '_skin')
    t = d['top']
    top_m = cmat.cloth_material(name + '_top', t['col'], under_col=t.get('under_col'),
                                knit=t['kind'] in ('jumper', 'cardigan'), sheen=0.55 if t['kind'] != 'shirt' else 0.3,
                                stroke_scale=(28.0, 70.0) if t['kind'] != 'shirt' else (20.0, 40.0))
    under_m = cmat.cloth_material(name + '_under', t.get('under_col', '#F0EAE0'), knit=False, sheen=0.3, stroke_scale=(20, 40), val_j=0.08)
    bot_m = cmat.cloth_material(name + '_bottom', d['bottom']['col'], knit=False, sheen=0.35, stroke_scale=(18.0, 45.0), val_j=0.12)
    shoe_m = cmat.flat_material(name + '_shoe', d['shoes']['col'], rough=0.45, spec=0.4, attr_mix=('sole', '#2A2220'))
    hair_m = cmat.hair_material(name + '_hair', d['hair']['col'], d['hair']['hi'])
    brow_m = cmat.flat_material(name + '_brow', d.get('brow_col', d['hair']['col']), rough=0.8, spec=0.1)
    eye_m = cmat.eye_material(name + '_eye', hp['iris'], hp.get('iris_lo'))
    catch_m = cmat.emit_material(name + '_catch', '#FFF8EE', 1.6)   # pass 3: pre-lit scene, 1.6 reads white without a halo
    lid_m = cmat.lid_material(name + '_lid', hp['skin'], '#2A1A18')
    mouth_m = cmat.mouth_material(name + '_mouth')
    glass_m = cmat.flat_material(name + '_glasses', d['glasses']['col'], rough=0.3, metal=0.8) if glasses else None
    button_m = cmat.flat_material(name + '_button', '#E8DCC4' if t['kind'] == 'cardigan' else '#F4EEE4', rough=0.4)
    string_m = cmat.flat_material(name + '_string', '#F2ECE0', rough=0.8)
    for ob in deform:
        nm = ob.name[len(name) + 1:]
        part = ob.get('part')
        if nm in ('head', 'hands', 'shins', 'forearms') or nm.startswith('ear'):
            m = skin
        elif nm.startswith('eye'):
            m = eye_m
        elif nm.startswith('catch'):
            m = catch_m
        elif nm.startswith('lid'):
            m = lid_m
        elif nm.startswith('brow'):
            m = brow_m
        elif nm == 'mouth':
            m = mouth_m
        elif nm == 'hair':
            m = hair_m
        elif nm == 'glasses':
            m = glass_m
        elif nm == 'shoes':
            m = shoe_m
        elif nm in ('pelvis', 'trouser_legs', 'skirt'):
            m = bot_m
        elif nm == 'buttons':
            m = button_m
        elif nm == 'strings':
            m = string_m
        elif nm == 'shirtcollar':
            m = top_m if part == 'shirt' else under_m
        else:
            m = top_m
        ob.data.materials.append(m)
        cmat.bake_stroke_uv(ob)   # pass 3: strokes along the part's flow (CharPaint reads 'stroke_uv')
        if nm.startswith('catch'):
            ob.visible_shadow = False
            ob.visible_diffuse = False
            ob.visible_glossy = False
    rig['design'] = name
    rig['height'] = d['H']
    rig['hr'] = d['hr']   # pass 3: head ratio stored (adults 1:5, the child 1:4.2)
    info = dict(time=round(time.time() - t0, 1), faces=sum(len(o.data.polygons) for o in deform))
    if save:
        os.makedirs(BLEND, exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0
        path = os.path.join(BLEND, name + '.blend')
        tmp = path[:-6] + '_tmp.blend'
        bpy.ops.wm.save_as_mainfile(filepath=tmp, compress=True)
        os.replace(tmp, path)   # atomic: the layout worker links these files while we build
        info['size_mb'] = round(os.path.getsize(path) / 1e6, 1)
    print('BUILT', name, info, flush=True)
    return rig, coll


if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if not a.startswith('-')] or ORDER
    for n in names:
        build(n)
