"""Known-bad catalogue probe for the constant-Fac clear-copy check (U4-DUMP-ACCEPT).
Run from PROJ: python3 work/u4-dump-accept/probe_catalogue.py"""
import sys
sys.path.insert(0, 'unit2-build')
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import check_dump as C
from known_bad_shapes import assert_all_fail, probe

CLEAR = C.CLEAR_COLLECTION
copy = {'name': 'Clear plate | Widget', 'collections': [[CLEAR, 'local']], 'visible': False,
        'data': {'name': 'Widget', 'users': 2},
        'custom_props': {'background': 'True', 'lesson': '4'}}

def node(name, typ, **kw):
    r = {'name': name, 'type': typ, 'mute': False, 'blend_type': None, 'use_alpha': None,
         'use_clamp': None, 'layer': None, 'scene': None, 'inputs': [], 'outputs': [['Image', 'RGBA']]}
    r.update(kw); return r

scene = {'name': 'Scene', 'anim': None, 'compositor': True,
         'handlers': {'frame_change_pre': [], 'frame_change_post': [], 'render_pre': [], 'render_post': []},
         'view_layers': [list(x) for x in C.LAYERS],
         'render_post': {'use_compositing': True, 'use_sequencer': False, 'use_single_layer': False},
         'view_layer_collections': {
             'ViewLayer': [['Scene Collection', False, False], ['Scene Collection/' + CLEAR, True, False]],
             'Under the prints': [['Scene Collection', False, False],
                                  ['Scene Collection/Printed surfaces', True, False]]},
         'compositor_nodes': {'types': list(C.COMP_TYPES), 'groups': [],
                              'anim': {'action': 'A', 'fcurves': []},
                              'detail': {'nodes': [
                                  node('Render Layers', 'CompositorNodeRLayers', layer='ViewLayer', scene='Scene'),
                                  node('Render Layers.001', 'CompositorNodeRLayers',
                                       layer='Under the prints', scene='Scene'),
                                  node('Mix', 'CompositorNodeMixRGB', blend_type='MIX', use_alpha=False,
                                       use_clamp=False,
                                       inputs=[['Fac', 'VALUE', False, 0.0], ['Image', 'RGBA', True, None],
                                               ['Image', 'RGBA', True, None]]),
                                  node('Composite', 'CompositorNodeComposite', use_alpha=True,
                                       inputs=[['Image', 'RGBA', True, None],
                                               ['Alpha', 'VALUE', False, 1.0]], outputs=[])],
                                  'links': [['Render Layers', 0, 'Mix', 1],
                                            ['Render Layers.001', 0, 'Mix', 2],
                                            ['Mix', 0, 'Composite', 0]]}}}
base = {'frames': [1, 1356], 'objects': [{'name': 'Widget'}, copy], 'scene': scene, 'sequencer': []}

def check(iv):
    return not C.clear_copy_fails(['Clear plate | Widget'], 1, iv)

assert check(base), C.clear_copy_fails(['Clear plate | Widget'], 1, base)
rep = probe(check, base)
print('catalogue report keys:', {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in rep.items()})
try:
    assert_all_fail(check, base)
    print('CATALOGUE PASS: every mutant killed')
except AssertionError as e:
    print('CATALOGUE SURVIVORS/CRASHES:')
    print(e)
