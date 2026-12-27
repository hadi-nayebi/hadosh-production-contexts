import copy, json, sys
sys.path.insert(0, 'kit')
import check_expect as X
import selftest_checks as ST

spec = 'unit3-build/spec'
S = ST._load(spec)
cam = S['camera']['object']
objs = S['layout']['objects']
types = {}
for v in objs.values():
    types[type(v).__name__] = types.get(type(v).__name__, 0) + 1
print('layout entries', len(objs), 'types', types,
      'count_outside_dict', len(objs) - types.get('dict', 0))
layers, censuses, cprobs = ST._resolution_layers_censuses(S)
paths = layers['library_paths']
base_p, base_c = X.placement_problems(S['assets'], S['layout'], S['anim'],
                                      censuses, paths, camera_object=cam)
print('live problems', len(base_p), 'exception',
      base_c.get('camera_parent_exception'), 'placement',
      base_c.get('placement'))

def plant(label, mutate=None, camera_object=None):
    lay = copy.deepcopy(S['layout'])
    if mutate:
        mutate(lay)
    try:
        p, c = X.placement_problems(S['assets'], lay, S['anim'], censuses,
                                    paths,
                                    camera_object=cam if camera_object is None
                                    else camera_object)
        named = [x for x in p if 'camera_object' in x or 'B033' in x
                 or 'Flash' in x]
        print(label, 'problems', len(p), 'exception',
              c.get('camera_parent_exception', 0), 'named', len(named))
        for x in named: print('   ', x)
    except Exception as e:
        print(label, 'RAISED', type(e).__name__, e)

# unseen shapes beyond probe (['x'], 'unit_camera', 42, 0, '', False, None)
for bad in [('tuple', ('x',)), ('set', {'x'}), ('float', 1.5),
            ('dict group list', {'group': ['unit_camera']}),
            ('dict group padded', {'group': 'unit_camera '}),
            ('dict group case', {'group': 'UNIT_CAMERA'}),
            ('dict no group', {})]:
    plant('camera entry %s' % bad[0],
          lambda lay, b=bad[1]: lay['objects'].__setitem__(cam, b))
plant('camera_object unhashable list', camera_object=['x'])
plant('camera_object dict', camera_object={'x': 1})
# parent-entry unseen shapes: child with a parent, entry replaced
child = next(n for n, o in objs.items()
             if isinstance(o, dict) and o.get('parent')
             and o['parent'] != cam)
par = objs[child]['parent']
print('parent plant child', child, 'parent', par)
for bad in [('tuple', ('x',)), ('dict group unhashable', {'group': ['a']}),
            ('int', 7)]:
    plant('parent entry %s' % bad[0],
          lambda lay, b=bad[1]: lay['objects'].__setitem__(par, b))
plant('parent unhashable list',
      lambda lay: lay['objects'][child].__setitem__('parent', ['x']))
