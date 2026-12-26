"""C3 · Unit 3 v2 contrast fix · speedboat-arrow shimmer on "perpendicular" (scene frames 3965..3987, peak 3976).
Run: blender -b <copy of opening/Picture-03-Ravi-v2.blend> -P apply.py   (edits that copy, saves in place; re-runnable).

Same mechanism, envelope and timing as W2b (24 shaft rings + arrowhead, per-ring weight w(f), keys 3965..3987
LINEAR). Only the target changes: instead of CREAM at strength 1.48 (band 252,229,167 = 0.99:1 on the cream
table, reads as a gap) the band becomes a hotter orange glint, peak pixel ~sRGB 228,72,12 (~3.2:1).
Renderer emission adds ~1:1 in linear, so with strength held at 0.36:
    GLINT = orig(3976) + (target_lin - rest_lin) / 0.36   (clamped >= 0)
    Bounce colour = orig(f) + w * (GLINT - orig(f)),  strength = 0.36 (keys kept on the same frames).
w is recovered from W2b's strength keys, w = (s - 0.36) / 1.12, and stored on each material ('c3_w') so a
second run reuses it. Writes before/after dump and proves nothing else changed.
"""
import bpy, json, os, sys

SRC = 'Map | speedboat | line'
NAMES = [f'{SRC} | sheen shaft {i:02d}' for i in range(1, 25)] + [f'{SRC} | sheen head']
LO, HI = 3965, 3987
S_BASE, S_PEAK_W2B = 0.36, 1.48
COL = 'nodes["Bounce"].inputs[0].default_value'
STR = 'nodes["Bounce"].inputs[1].default_value'
OUT = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '.'
# allow override of strength/target via argv after '--': target_r target_g target_b
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


REST = (190, 74, 35)                         # measured rest pixel (review pic3)
TARGET = tuple(int(a) for a in args[:3]) if len(args) >= 3 else (219, 66, 12)   # final (try 2); try 1 used 228,72,12


def dump():
    d = {}
    for m in bpy.data.materials:
        nt = m.node_tree
        if not nt:
            continue
        for n in nt.nodes:
            for i, s in enumerate(n.inputs):
                if hasattr(s, 'default_value'):
                    try:
                        v = list(s.default_value)
                    except TypeError:
                        v = s.default_value
                    d[f'M|{m.name}|{n.name}|{i}'] = v
        ad = nt.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for k in fc.keyframe_points:
                    d[f'K|{m.name}|{fc.data_path}|{fc.array_index}|{k.co[0]:.0f}'] = [round(k.co[1], 6), k.interpolation]
    for a in bpy.data.actions:
        if a.name in {n + ' | action' for n in NAMES}:
            continue          # covered key-by-key by the K| entries above
        for fc in a.fcurves:
            d[f'A|{a.name}|{fc.data_path}|{fc.array_index}'] = [[round(k.co[0], 3), round(k.co[1], 6), k.interpolation] for k in fc.keyframe_points]
    for o in bpy.data.objects:
        d[f'O|{o.name}'] = [[round(x, 6) for x in o.location], [m.material.name if m.material else None for m in o.material_slots]]
    return d


def touched(key):
    p = key.split('|')
    if p[0] == 'K' and '|'.join(p[1:-3]) in NAMES and p[-3] in (COL, STR) and LO <= int(p[-1]) <= HI:
        return True
    return False


def main():
    before = dump()
    src = bpy.data.materials[SRC]
    sfc = [src.node_tree.animation_data.action.fcurves.find(COL, index=i) for i in range(3)]
    orig = {f: [c.evaluate(f) for c in sfc] for f in range(LO, HI + 1)}
    r, t, o = [lin(v) for v in REST], [lin(v) for v in TARGET], orig[3976]
    glint = [max(0.0, o[i] + (t[i] - r[i]) / S_BASE) for i in range(3)]
    wpeak = {}
    for name in NAMES:
        m = bpy.data.materials[name]
        act = m.node_tree.animation_data.action
        st = act.fcurves.find(STR, index=0)
        col = [act.fcurves.find(COL, index=i) for i in range(3)]
        if 'c3_w' in m:
            w = {int(k): v for k, v in json.loads(m['c3_w']).items()}
        else:
            w = {f: (st.evaluate(f) - S_BASE) / (S_PEAK_W2B - S_BASE) for f in range(LO, HI + 1)}
            w = {f: min(1.0, max(0.0, round(v, 9))) for f, v in w.items()}
            m['c3_w'] = json.dumps(w)
        frames = sorted(int(k.co[0]) for k in st.keyframe_points if LO <= k.co[0] <= HI)
        assert frames == list(range(LO, HI + 1)), (name, frames)
        for k in st.keyframe_points:
            if LO <= k.co[0] <= HI:
                k.co[1] = S_BASE
                k.handle_left[1] = k.handle_right[1] = S_BASE
        for i in range(3):
            for k in col[i].keyframe_points:
                f = int(round(k.co[0]))
                if LO <= k.co[0] <= HI:
                    v = orig[f][i] + w[f] * (glint[i] - orig[f][i])
                    k.co[1] = v
                    k.handle_left[1] = k.handle_right[1] = v
        for fc in col + [st]:
            fc.update()
        m['c3_glint'] = json.dumps(glint)
        wpeak[name] = max(w.values())
    after = dump()
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    bad = [k for k in changed if not touched(k)]
    rep = {'target_srgb': TARGET, 'rest_srgb': REST, 'glint_lin': glint, 'orig_3976': o,
           'n_changed': len(changed), 'changed_outside_touch': bad, 'w_peak': wpeak}
    json.dump(rep, open(os.path.join(OUT, 'apply-check.json'), 'w'), indent=1)
    print('C3 applied; glint', [round(x, 4) for x in glint], 'changed', len(changed), 'outside', len(bad))
    assert not bad, bad[:10]


main()
if bpy.data.filepath:
    bpy.ops.wm.save_mainfile()
