import copy, json, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit2-build')
import roundtrip as R
P = R.P
L = lambda n: json.load(open(P('unit2-build/spec', n + '.json')))
layers = dict(anim=L('anim'), look=L('look'), layout=L('layout'), hide=L('u2-hide-render'),
              assets=L('assets'), camera=L('camera'), render=L('render'), sound=L('sound'),
              index=L('INDEX'), intended=L('intended-differences'))
inv = json.load(open(P('unit2-build/dump/dump-FIX1.json')))
keys = json.load(open(P('unit2-build/dump/keys-FIX1.json')))
audio = json.load(open(P('unit2-build/proof/u2-audio-kit.json')))
clear = {o['name'] for o in inv['objects'] if o['name'].startswith('Clear plate | ')}
# leftover approximated empty: baseline delta is what matters for render mutations
base = R.validate_spec(copy.deepcopy(layers), inv, keys, audio, clear, set())
print('baseline problems (leftover approx):', base)
def probe(label, fn):
    x = copy.deepcopy(layers); fn(x)
    probs = R.validate_spec(x, inv, keys, audio, clear, set())
    new = [p for p in probs if p not in base]
    print(label, '->', 'FAIL caught' if new else 'PASS (not caught)', new[:2])
probe('delete scene_props', lambda x: x['render'].pop('scene_props'))
probe('empty scene_props', lambda x: x['render'].update(scene_props={}))
probe('perturb lead_frames=99', lambda x: x['render']['scene_props'].update(lead_frames=99))
probe('string lead_frames', lambda x: x['render']['scene_props'].update(lead_frames='26'))
probe('extra prop', lambda x: x['render']['scene_props'].update(bogus=1))
probe('delete markers (L0 field)', lambda x: x['render'].pop('markers'))
probe('delete world.color (L0 field)', lambda x: x['render']['world'].pop('color'))
probe('float lead_frames=26.0', lambda x: x['render']['scene_props'].update(lead_frames=26.0))
