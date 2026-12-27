#!/usr/bin/env python3
"""U4-RENDER-SETTINGS-AUDIT: Unit 4 source render/colour/camera settings vs the
film contract (kit/render_preset.py PRESET + apply) and locked-unit dumps.
Read-only: existing dumps only, no Blender session.
Census universe: every flattened leaf of the dump scene dict + the scene
camera's data dict + contract keys absent from the dump (named unjudged).
Every leaf is judged against the contract or named unjudged with a reason;
an unknown/synonym leaf is named, never dropped.
"""
import csv, json, math, sys
from pathlib import Path

PROJ = Path(__file__).resolve().parents[2]
U4 = PROJ / 'unit4-build/dump/dump-v3.json'
REFS = {'U1-GEN': PROJ / 'unit1-inventory/recheck_gen/dump-GEN.json',
        'U2-FIX1': PROJ / 'unit2-build/dump/dump-FIX1.json',
        'U3-src': PROJ / 'unit3-build/dump/dump-v9.json'}

# Contract: kit/render_preset.py PRESET/apply (Cycles CPU samples 3, denoise 0,
# bounces 0, adaptive 0, 1280x720 100%, 30 fps, Blackman-Harris 1.5, Standard,
# motion blur off, DOF off, lens 35, threads 2, persistent data on).
# path -> (expected, verdict_if_diff). NAMED = contract silent, divergence named.
CONTRACT = {
    'scene/engine': ('CYCLES', 'FAIL'), 'scene/fps': (30, 'FAIL'),
    'scene/res_x': (1280, 'FAIL'), 'scene/res_y': (720, 'FAIL'),
    'scene/res_percent': (100, 'FAIL'),
    'scene/view_transform': ('Standard', 'FAIL'), 'scene/look': ('None', 'FAIL'),
    'scene/exposure': (0.0, 'FAIL'), 'scene/gamma': (1.0, 'FAIL'),
    'scene/motion_blur': (False, 'FAIL'), 'scene/film_transparent': (False, 'FAIL'),
    'scene/compositor': (True, 'NAMED'),
    'scene/cycles/samples': (3, 'FAIL'), 'scene/cycles/adaptive': (False, 'FAIL'),
    'scene/cycles/denoise': (False, 'FAIL'), 'scene/cycles/max_bounces': (0, 'FAIL'),
    'scene/cycles/transparent': (5, 'FAIL'), 'scene/cycles/device': ('CPU', 'FAIL'),
    'scene/cycles/persistent': (True, 'FAIL'), 'scene/cycles/filter': (1.5, 'FAIL'),
    'scene/cycles/light_tree': (None, 'NAMED'),
    'scene/render_post/use_compositing': (True, 'NAMED'),
    'scene/render_post/use_sequencer': (False, 'FAIL'),
    'scene/render_post/use_single_layer': (False, 'NAMED'),
    'camera/lens': (35.0, 'FAIL'), 'camera/sensor': (36.0, 'NAMED'),
    'camera/type': ('PERSP', 'FAIL'), 'camera/dof': (False, 'FAIL'),
}
# Contract keys the dump does not store: named unjudged, GEN must set/prove.
ABSENT = ['render/threads (contract 2)', 'cycles/pixel_filter_type (contract BLACKMAN_HARRIS)',
          'display/display_device (contract Rec709)', 'output/format+codec',
          'draft profile (every 3rd frame, 40%, samples 1; GEN applies, not in source)']
NEAR = ('eevee', 'workbench', 'filmic', 'agx', 'denois', 'render_engine', 'colour', 'color_space')

def flatten(d, prefix):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(flatten(v, f'{prefix}/{k}'))
    elif isinstance(d, list):
        out[prefix] = d
    else:
        out[prefix] = d
    return out

def rows_from(dump):
    scene = dump['scene']
    cam = next(o for o in dump['objects'] if o.get('type') == 'CAMERA'
               and o['name'] == scene.get('camera'))
    leaves = flatten(scene, 'scene')
    leaves.update(flatten({k: cam['data'].get(k) for k in
                           ('lens', 'sensor', 'type', 'dof', 'clip', 'shift')}, 'camera'))
    # expand the judged list leaves so each element is its own row
    res = leaves.pop('scene/res')
    for i, name in enumerate(('res_x', 'res_y', 'res_percent')):
        leaves[f'scene/{name}'] = res[i]
    return leaves, cam

def classify(path):
    if path in CONTRACT:
        return 'judged'
    if any(n in path.lower() for n in NEAR):
        return 'near-miss'
    return 'named'

def judge(path, value):
    exp, sev = CONTRACT[path]
    if isinstance(value, float) and not math.isfinite(value):
        return 'NONFINITE'
    if exp is None:
        return 'NAMED'
    if type(value) is not type(exp) and not (isinstance(value, (int, float))
                                            and isinstance(exp, (int, float))
                                            and not isinstance(value, bool)):
        return 'FAIL-TYPE'
    if isinstance(exp, float):
        ok = abs(value - exp) < 1e-6
    else:
        ok = value == exp
    return 'PASS' if ok else sev

def audit(dump):
    leaves, cam = rows_from(dump)
    rows = []
    for path in sorted(leaves):
        cls = classify(path)
        verdict = judge(path, leaves[path]) if cls == 'judged' else (
            'NEAR-MISS' if cls == 'near-miss' else 'NAMED-UNJUDGED')
        rows.append({'path': path, 'value': leaves[path], 'class': cls, 'verdict': verdict})
    for name in ABSENT:
        rows.append({'path': name, 'value': None, 'class': 'absent-contract',
                     'verdict': 'NAMED-UNJUDGED'})
    return rows, cam

def known_bad():
    plants = [
        ('scene/engine', 'BLENDER_EEVEE_NEXT', 'FAIL'),
        ('scene/engine', 'cycles', 'FAIL'),               # wrong case
        ('scene/view_transform', 'Filmic', 'FAIL'),
        ('scene/view_transform', 'AgX', 'FAIL'),
        ('scene/cycles/denoise', True, 'FAIL'),
        ('scene/cycles/samples', 1, 'FAIL'),              # draft samples in final
        ('scene/cycles/adaptive', True, 'FAIL'),
        ('scene/cycles/max_bounces', 4, 'FAIL'),
        ('scene/cycles/device', 'GPU', 'FAIL'),
        ('scene/cycles/filter', float('nan'), 'NONFINITE'),
        ('scene/cycles/filter', '1.5', 'FAIL-TYPE'),
        ('scene/res_percent', 40, 'FAIL'),                # draft percent in final
        ('scene/fps', 24, 'FAIL'),
        ('scene/motion_blur', True, 'FAIL'),
        ('camera/dof', True, 'FAIL'),
        ('camera/lens', 50.0, 'FAIL'),
        ('scene/engine', 'CYCLES', 'PASS'),
        ('scene/cycles/samples', 3, 'PASS'),
        ('camera/dof', False, 'PASS'),
    ]
    bad = 0
    for path, value, want in plants:
        got = judge(path, value) if classify(path) == 'judged' else 'UNJUDGED'
        ok = got == want
        bad += not ok
        print(f"plant {path}={value!r} -> {got} want {want} {'ok' if ok else 'WRONG'}")
    for path in ('scene/render_engine', 'scene/eevee/taa_samples', 'scene/colour_space'):
        cls = classify(path)
        ok = cls == 'near-miss'
        bad += not ok
        print(f"plant synonym {path} -> {cls} want near-miss {'ok' if ok else 'WRONG'}")
    for name, p in REFS.items():
        rows, _ = audit(json.load(open(p)))
        fails = [r for r in rows if r['verdict'].startswith('FAIL') or r['verdict'] == 'NONFINITE']
        print(f"reference {name}: judged {sum(r['class']=='judged' for r in rows)} "
              f"FAIL {len(fails)} {[r['path'] for r in fails]}")
        bad += bool(fails)
    print(f"KNOWN-BAD {'PASS' if not bad else 'FAIL'} plants {len(plants) + 3} refs {len(REFS)} wrong {bad}")
    return bad

def live():
    dump = json.load(open(U4))
    rows, cam = audit(dump)
    judged = [r for r in rows if r['class'] == 'judged']
    unjudged = [r for r in rows if r['class'] != 'judged']
    from collections import Counter
    vc = Counter(r['verdict'] for r in rows)
    print(f"source {dump['file']}")
    print(f"census source_count {len(rows)} = judged {len(judged)} + named_unjudged {len(unjudged)}"
          f" sum {len(judged) + len(unjudged)}")
    print('verdicts ' + ' '.join(f'{k} {vc[k]}' for k in sorted(vc)))
    for r in judged:
        print(f"judged {r['path']} = {r['value']!r} {r['verdict']}")
    # camera DOF animation detail
    anim = (cam['data'].get('anim') or {}).get('fcurves') or []
    for fc in anim:
        print(f"camera anim {fc['path']} keys {fc['nkeys']} span {fc['span']} "
              f"vmin {fc['vmin']} vmax {fc['vmax']} first {fc['v_first']} last {fc['v_last']}")
    # compositor detail
    cn = dump['scene'].get('compositor_nodes') or {}
    for n in cn.get('detail', {}).get('nodes', []):
        print(f"comp node {n['name']} {n['type']} layer {n.get('layer')} "
              f"inputs {[(i[0], i[3]) for i in n['inputs']]}")
    print(f"comp links {cn.get('detail', {}).get('links')}")
    print(f"view_layers {dump['scene'].get('view_layers')}")
    vlc = dump['scene'].get('view_layer_collections') or {}
    for layer, cols in vlc.items():
        excl = [c[0] for c in cols if c[1]]
        print(f"layer {layer} collections {len(cols)} excluded {excl}")
    print(f"sequencer strips {len(dump.get('sequencer') or [])} frames {dump['frames']}")
    for name, p in list(REFS.items()) + [('U4', U4)]:
        s = json.load(open(p))['scene']
        print(f"{name} light_tree {s['cycles']['light_tree']} compositor {s.get('compositor')} "
              f"view_layers {s.get('view_layers')}")
    out = Path(__file__).parent / 'settings.csv'
    with open(out, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['path', 'value', 'class', 'verdict'])
        for r in rows:
            w.writerow([r['path'], json.dumps(r['value']), r['class'], r['verdict']])
    print(f"absent contract keys named {len(ABSENT)}")
    for fc in anim:
        print(f"camera anim {fc['path']} vmin_rounded {round(fc['vmin'], 2)} vmax_rounded {round(fc['vmax'], 2)}")
    print(f"settings.csv rows {len(rows)}")
    return 0

if __name__ == '__main__':
    sys.exit(known_bad() if '--known-bad' in sys.argv else live())
