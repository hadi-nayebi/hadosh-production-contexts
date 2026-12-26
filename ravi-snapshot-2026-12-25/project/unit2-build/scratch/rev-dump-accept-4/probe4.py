"""REV-U2-DUMP-ACCEPT-4 probe: list sources S1-S8 only, one field changed on the live inventory dump."""
import json, sys, copy, os, math
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build'))
import check_dump as C
iv0 = json.load(open(os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/dump/dump-FIX1.json')))
h = json.load(open(os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/dump/fix1.json')))
ne = h['not_evaluated']
def fac(iv): return [f for f in iv['scene']['compositor_nodes']['anim']['fcurves'] if f['path'] == C.FAC_PATH][0]
cases = []
def case(name, expect_fail, fn):
    iv = copy.deepcopy(iv0); fn(iv); cases.append((name, expect_fail, C.clear_copy_fails(ne, 297, iv)))
case('control', False, lambda iv: None)
case('S1 scene anim action w/o fcurves', True, lambda iv: iv['scene'].__setitem__('anim', {'action': 'A'}))
case('S1 scene anim empty dict', False, lambda iv: iv['scene'].__setitem__('anim', {}))
case('S1 scene anim key missing', True, lambda iv: iv['scene'].pop('anim'))
case('S3 vmax NaN', True, lambda iv: fac(iv).__setitem__('vmax', float('nan')))
case('S3 vmax inf', True, lambda iv: fac(iv).__setitem__('vmax', float('inf')))
case('S3 v_first True', True, lambda iv: fac(iv).__setitem__('v_first', True))
case('S3 v_first string', True, lambda iv: fac(iv).__setitem__('v_first', '0'))
case('S4 layer use 1 (int not bool)', True, lambda iv: iv['scene'].__setitem__('view_layers', [['ViewLayer', 1], ['Under the prints', True]]))
case('S5 compositor 1 (int)', True, lambda iv: iv['scene'].__setitem__('compositor', 1))
case('S6 CompositorNodeGroup type added', True, lambda iv: iv['scene']['compositor_nodes']['types'].append('CompositorNodeGroup'))
case('S6 CompositorNodeTime replaces nothing (extra)', True, lambda iv: iv['scene']['compositor_nodes']['types'].append('CompositorNodeTime'))
case('S7 handlers dict missing', True, lambda iv: iv['scene'].pop('handlers'))
case('S7 render_post missing key', True, lambda iv: iv['scene']['handlers'].pop('render_post'))
case('S7 frame_change_post has fn', True, lambda iv: iv['scene']['handlers'].__setitem__('frame_change_post', ['f']))
case('S8 sound + image strip', True, lambda iv: iv.__setitem__('sequencer', [{'name': 's', 'type': 'SOUND'}, {'name': 'i', 'type': 'IMAGE'}]))
case('S8 sequencer missing', True, lambda iv: iv.pop('sequencer'))
case('S8 strip not dict', True, lambda iv: iv.__setitem__('sequencer', ['x']))
miss = 0
for n, e, f in cases:
    ok = bool(f) == e; miss += not ok
    print('%-4s %-45s fails=%d %s' % ('OK' if ok else 'MISS', n, len(f), f[:1]))
print('MISSES %d of %d' % (miss, len(cases)))
