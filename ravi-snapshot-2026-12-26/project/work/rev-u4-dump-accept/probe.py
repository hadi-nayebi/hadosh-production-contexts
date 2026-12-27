#!/usr/bin/env python3
"""REV-U4-DUMP-ACCEPT own plants. Mutates in-memory copies only; synthetic ch.f32 in TemporaryDirectory."""
import array, copy, json, math, os, sys, tempfile
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'unit2-build'))
import check_dump as cd

iv0 = json.load(open(os.path.join(PROJ, 'unit4-build/dump/dump-v3.json')))
h0 = json.load(open(os.path.join(PROJ, 'unit4-build/dump/v3.json')))
ne = h0['not_evaluated']
res = []
def plant(name, mut, expect_fail=True):
    iv = copy.deepcopy(iv0)
    if mut: mut(iv)
    f = cd.clear_copy_fails(list(ne), 45, iv)
    ok = bool(f) if expect_fail else not f
    res.append((name, ok, f[:1]))
    print(('PASS' if ok else 'FAIL'), name, '->', f[:1])

def mix(iv):
    return [n for n in iv['scene']['compositor_nodes']['detail']['nodes']
            if n['type'] == 'CompositorNodeMixRGB'][0]
def cn(iv): return iv['scene']['compositor_nodes']

plant('honest live inventory', None, expect_fail=False)
plant('Fac default 0.5', lambda iv: mix(iv)['inputs'][0].__setitem__(3, 0.5))
plant('Fac default True', lambda iv: mix(iv)['inputs'][0].__setitem__(3, True))
plant('Fac default NaN', lambda iv: mix(iv)['inputs'][0].__setitem__(3, float('nan')))
plant('Fac socket linked', lambda iv: mix(iv)['inputs'][0].__setitem__(2, True))
plant('Fac keyed (fcurve added)', lambda iv: cn(iv).__setitem__('anim',
      {'fcurves': [{'path': cd.FAC_PATH, 'intervals': [[10, 20]], 'vmax': 1.0, 'vmin': 0.0,
                    'v_first': 0.0, 'v_last': 0.0, 'mods': []}]}))
plant('Fac driver on tree', lambda iv: cn(iv).__setitem__('anim',
      {'fcurves': [], 'drivers': [{'path': cd.FAC_PATH}]}))
plant('scene-level driver', lambda iv: iv['scene'].__setitem__('anim',
      {'drivers': [{'path': 'node_tree.nodes["Mix"].inputs[0].default_value'}]}))
def swap(iv):
    for l in cn(iv)['detail']['links']:
        if l[3] in (1, 2) and l[2] == mix(iv)['name']: l[3] = 3 - l[3]
plant('Image 1/2 wiring swapped', swap)
plant('extra compositor node', lambda iv: cn(iv)['detail']['nodes'].append(
      dict(cn(iv)['detail']['nodes'][0], name='Extra')))
plant('Mix muted', lambda iv: mix(iv).__setitem__('mute', True))
plant('Mix blend ADD', lambda iv: mix(iv).__setitem__('blend_type', 'ADD'))
plant('Mix use_alpha True', lambda iv: mix(iv).__setitem__('use_alpha', True))
plant('detail record deleted', lambda iv: cn(iv).pop('detail'))
plant('use_compositing False', lambda iv: iv['scene']['render_post'].__setitem__('use_compositing', False))
plant('use_single_layer True', lambda iv: iv['scene']['render_post'].__setitem__('use_single_layer', True))
def unexclude(iv):
    for r in iv['scene']['view_layer_collections']['ViewLayer']:
        if 'Dissolve' in r[0]: r[1] = False
plant('ViewLayer stops excluding Dissolve', unexclude)
def lesson_gone(iv):
    for o in iv['objects']:
        if o['name'].startswith('Clear plate'): o['custom_props'].pop('lesson', None)
plant('lesson prop removed', lesson_gone)
# Archive candidates: record actual behaviour, do not assert
for name, mut in [
    ('background prop value False (string)', lambda iv: [o['custom_props'].__setitem__('background', 'False')
        for o in iv['objects'] if o['name'].startswith('Clear plate')]),
    ('contradictory duplicate vlc row', lambda iv: iv['scene']['view_layer_collections']['ViewLayer'].append(
        ['Scene Collection/Dissolve | linked surfaces', False, False])),
]:
    iv = copy.deepcopy(iv0); mut(iv)
    f = cd.clear_copy_fails(list(ne), 45, iv)
    print('OBSERVE', name, '->', 'refused' if f else 'ADMITTED', f[:1])

# Unreadable: synthetic 4 frames x 2 channels
def unread(name, vals, unreadable, allow, expect_fail=True):
    with tempfile.TemporaryDirectory() as d:
        a = array.array('f', vals)
        open(os.path.join(d, 't.ch.f32'), 'wb').write(a.tobytes())
        h = {'channels': ['A|x', 'B|y'], 'shapes': {'ch.f32': [4, 2]}}
        if unreadable != 'MISSING': h['unreadable'] = unreadable
        f = cd.unreadable_fails(h, d, 't', 4, allow)
    ok = bool(f) if expect_fail else not f
    res.append((name, ok, f[:1]))
    print(('PASS' if ok else 'FAIL'), name, '->', f[:1])

nan, inf = float('nan'), float('inf')
honest = [1, 2, 3, 4, nan, 6, nan, 8]          # A|x NaN from f3
decl = {'A|x': "KeyError@f3: 'A'"}
unread('honest declared NaN + waiver 1', honest, decl, 1, expect_fail=False)
unread('declared NaN, no waiver', honest, decl, None)
unread('declared NaN, waiver count 2', honest, decl, 2)
unread('undeclared NaN in B|y', [1, nan, 3, 4, nan, 6, nan, 8], decl, 1)
unread('inf in declared channel', [1, 2, 3, 4, inf, 6, nan, 8], decl, 1)
unread('NaN before declared f3', [nan, 2, 3, 4, nan, 6, nan, 8], decl, 1)
unread('finite again after f3', [1, 2, 3, 4, nan, 6, 7, 8], decl, 1)
unread('error names wrong object', honest, {'A|x': "KeyError@f3: 'B'"}, 1)
unread('declared channel not in header', honest, {'C|z': "KeyError@f3: 'C'"}, 1)
unread('unreadable field missing', honest, 'MISSING', None)
unread('first bad frame 1', [nan, 2, nan, 4, nan, 6, nan, 8], {'A|x': "KeyError@f1: 'A'"}, 1)
unread('clean dump, empty unreadable, no waiver', [1, 2, 3, 4, 5, 6, 7, 8], {}, None, expect_fail=False)

bad = [r for r in res if not r[1]]
print('PLANTS %d/%d PASS' % (len(res) - len(bad), len(res)))
sys.exit(1 if bad else 0)
