"""Self-test of set_expose_compare.py: build the AFTER dump set_expose.py should produce (in plain Python, from the
current-set dump), check PASS, then 5 negative controls must FAIL. No Blender.
  python3 unit1-build/test_set_expose_compare.py
"""
import json, copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import set_expose_compare as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bd = json.load(open(os.path.join(ROOT, 'unit1-build/proof/dump-set-after-llm.json')))
sets = json.load(open(os.path.join(ROOT, 'unit1-build/spec/sets.json')))
look = json.load(open(os.path.join(ROOT, 'unit1-build/spec/look.json')))


def simulate():
    ad = copy.deepcopy(bd); ap = dict(movers={}, exposed=[])
    pf = ad['per_frame']['1']
    for g, (old, new) in C.OLD.items():
        mem = sets['groups']['rigid_movers'][g]['members']
        off = [bd['per_frame']['1']['objects'][mem[0]]['mw'][i][3] for i in range(3)]
        emp = 'Set rest | ' + new
        ap['movers'][g] = dict(collection=new, instance_offset=off, rest_empty=emp, members=mem,
                               matrix_world={n: bd['per_frame']['1']['objects'][n]['mw'] for n in mem})
        for n in mem:
            ad['objects'][n]['collections'] = [new]; ad['objects'][n]['in_scene'] = False
            pf['objects'].pop(n)
        ad['objects'][emp] = dict(lib='local', type='EMPTY', parent=None, collections=[old], in_scene=True)
        pf['objects'][emp] = dict(mw=C.T(off), hide=False, vis=True, geo=None, color=[1.0] * 4)
        ad['collections'][new] = dict(lib='local', objects=sorted(mem), children=[], hide_render=False)
        ad['collections'][old]['objects'] = [emp]
    ad['collections']['Workshop environment'] = dict(lib='local', objects=[], children=C.ENV, hide_render=False)
    ad['collections']['Workshop set']['children'] = ['Workshop environment', C.OLD['bench_sign'][0], C.OLD['tray'][0]]
    dm = sets['groups']['rigged_assets']['dictionary']['members']
    dmats = {m for n in dm for m, _ in bd['objects'][n]['mats'] if m}
    for n in dm:
        ad['objects'].pop(n); pf['objects'].pop(n, None)
    for m in dmats:
        pf['materials'].pop(m, None); ad['materials'].pop(m, None)
    ad['collections'].pop(C.DICT)
    ap['dictionary_removed'] = dict(collection=C.DICT, objects=dm, materials_used=sorted(dmats))
    for p in look['params']:
        if p.get('replaced_by') or p['owner'] not in pf['materials']:
            continue
        node, inp, _ = p['prop'].rsplit('|', 3)[1:]
        m = pf['materials'][p['owner']]
        key = [k for k in m['nodes'][node]['inputs'] if k.startswith(inp + ':')][0]
        rest = m['nodes'][node]['inputs'].pop(key)
        an, mn = 'Expose | %s | %s' % (node, inp), 'Expose ADD | %s | %s' % (node, inp)
        m['nodes'][an] = dict(type='ShaderNodeAttribute', attr=p['prop'], attr_type='VIEW_LAYER', inputs={})
        m['nodes'][mn] = dict(type='ShaderNodeMath', attr=None, attr_type=None, inputs={'1:Value': rest, '2:Value': 0.5})
        m['links'] = sorted(m['links'] + ['%s.Fac>%s.Value' % (an, mn), '%s.Value>%s.%s' % (mn, node, key.split(':')[1])])
        ap['exposed'].append(dict(material=p['owner'], node=node, input=int(inp), socket=key.split(':')[1], prop=p['prop'], rest=rest))
    return ad, ap


ad, ap = simulate()
res = {'clean': C.compare(bd, ad, ap)}
neg = {}
x, y = simulate(); x['per_frame']['1']['objects']['Set rest | Back bench sign']['mw'][0][3] += 0.01; neg['rest empty moved'] = (x, y)
x, y = simulate(); m = x['per_frame']['1']['materials']['CRT | Putty']; k = [k for k, v in m['nodes'].items() if v['type'] == 'ShaderNodeMath' and k.startswith('Expose')][0]; m['nodes'][k]['inputs']['1:Value'] = 0.1; neg['ADD constant wrong'] = (x, y)
x, y = simulate(); x['per_frame']['1']['materials']['Atelier • Burnt ochre']['diffuse'][0] += 0.01; neg['other material changed'] = (x, y)
x, y = simulate(); n0 = next(n for n in x['per_frame']['1']['objects'] if not n.startswith('Set rest')); x['per_frame']['1']['objects'][n0]['mw'][2][3] += 0.001; neg['static object moved'] = (x, y)
x, y = simulate(); x['collections']['Workshop environment']['children'] = C.ENV + [C.DICT]; neg['dictionary in environment'] = (x, y)
x, y = simulate(); k = next(iter(bd['objects'])); x['objects'].pop(k); x['per_frame']['1']['objects'].pop(k, None); neg['non-dictionary object removed'] = (x, y)
x, y = simulate(); x['per_frame']['1']['materials'].pop('Atelier • Burnt ochre'); neg['used material purged'] = (x, y)
x, y = simulate(); m = x['per_frame']['1']['materials']['CRT | Phosphor']; a = [k for k, v in m['nodes'].items() if v['type'] == 'ShaderNodeAttribute'][0]; m['nodes'][a]['attr_type'] = 'OBJECT'; neg['attribute type not View Layer'] = (x, y)
for k, (x, y) in neg.items():
    res[k] = C.compare(bd, x, y)
ok = not res['clean'] and all(res[k] for k in neg)
for k, v in res.items():
    print('%-32s %s %s' % (k, 'PASS' if not v else 'FAIL(%d)' % len(v), v[:1]))
print('SET EXPOSE COMPARE SELFTEST', 'PASS' if ok else 'FAIL')
json.dump({k: v[:5] for k, v in res.items()}, open(os.path.join(ROOT, 'unit1-build/proof/set-expose-compare-selftest.json'), 'w'), indent=1)
sys.exit(0 if ok else 1)
