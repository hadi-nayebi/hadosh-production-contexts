"""REV-U2-SPEC-3 independent probe (06:03 EST): live validate_spec PASS;
delete each assets group / invent / rename group; perturb preset, library,
procedural, assets layer, render layer, dictionary library. Mutations on deep
copies of spec files as loaded; reference dump-FIX1 + keys-FIX1 + audio proof."""
import copy, json, os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build'))
import roundtrip as RT
P, L = RT.P, lambda n: json.load(open(RT.P('unit2-build/spec', n + '.json')))
inv = json.load(open(P('unit2-build/dump/dump-FIX1.json')))
keys = json.load(open(P('unit2-build/dump/keys-FIX1.json')))
audio = json.load(open(P('unit2-build/proof/u2-audio-kit.json')))
layers = dict(anim=L('anim'), look=L('look'), layout=L('layout'), hide=L('u2-hide-render'),
              assets=L('assets'), camera=L('camera'), render=L('render'), sound=L('sound'),
              index=L('INDEX'), intended=L('intended-differences'))
clear = {o['name'] for o in inv['objects'] if o['name'].startswith('Clear plate | ')}
leftover = {o['name'] for o in inv['objects']} - set(layers['layout']['objects']) - clear
print('counts objects/kept/clear/leftover', len(inv['objects']),
      len(layers['layout']['objects']), len(clear), len(leftover))
live = RT.validate_spec(layers, inv, keys, audio, clear, leftover)
print('LIVE problems', live)
assert live == []
def probe(label, mutate):
    bad = copy.deepcopy(layers); mutate(bad)
    probs = RT.validate_spec(bad, inv, keys, audio, clear, leftover)
    print(label, 'FAILs' if probs else '*** PASS (hole)', probs[:2])
    return probs
for g in sorted(layers['assets']['groups']):
    assert probe('delete group %r' % g, lambda x, g=g: x['assets']['groups'].pop(g))
assert probe('invent group', lambda x: x['assets']['groups'].update(
    {'u2_props:NOPE': dict(collection='U2 | NOPE', members=[], animated=0)}))
def rename(x):
    g = sorted(x['assets']['groups'])[0]
    x['assets']['groups']['u2_props:RENAMED'] = x['assets']['groups'].pop(g)
assert probe('rename group', rename)
assert probe('delete groups key', lambda x: x['assets'].pop('groups'))
assert probe('perturb preset', lambda x: x['render'].update(preset='NOPE'))
assert probe('perturb render layer', lambda x: x['render'].update(layer=9))
assert probe('perturb library', lambda x: x['assets'].update(library='unit2-build/assets/NOPE.blend'))
assert probe('perturb procedural', lambda x: x['assets'].update(procedural=[dict(spec='NOPE.json')]))
assert probe('perturb assets layer', lambda x: x['assets'].update(layer=9))
assert probe('perturb dictionary library',
             lambda x: x['assets']['dictionary'].update(library='kit/assets/NOPE.blend'))
assert probe('delete dictionary', lambda x: x['assets'].pop('dictionary'))
# flags only (builder-consumed group fields, outside REV-U2-SPEC-2 redo list):
g0 = sorted(layers['assets']['groups'])[0]
probe('FLAG perturb group collection', lambda x: x['assets']['groups'][g0].update(collection='U2 | NOPE'))
probe('FLAG perturb group animated', lambda x: x['assets']['groups'][g0].update(animated=0))
print('PROBE DONE')
