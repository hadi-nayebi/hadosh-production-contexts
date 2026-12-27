"""U1-SET-EXPOSE pure-Python compare (no Blender): current set dump vs dump after set_expose.py.

  python3 unit1-build/set_expose_compare.py BEFORE_DUMP AFTER_DUMP APPLY_PROOF

PASS only if the ONLY differences are:
  * 2 new local empties 'Set rest | Back bench sign' / 'Set rest | Ceramic tray', each instancing its new collection
    at Translation(instance_offset), so the instanced sign/tray land on their old world matrices exactly;
  * the 12 mover objects changed collection (06 -> 'Back bench sign', 10 -> 'Ceramic tray') and nothing else;
  * new collections 'Back bench sign', 'Ceramic tray', 'Workshop environment'; 'Workshop set' children regrouped
    (environment + 06 + 10); collection '04 • English dictionary' and exactly its 39 objects removed (with the
    15 materials only they used, purged on save) -- the book is its own library kit/assets/dictionary.blend;
  * per exposed input (11, CRT materials): one Attribute node (View Layer, name = look prop) + one Math ADD node whose
    constant equals the old value, two new links ending in the old input; every other node value/link identical;
  * everything else (object fields, evaluated matrices, geometry hashes, visibility, colours, all other materials,
    scene props, libraries) identical.
"""
import json, sys

ENV = ['00  •  Camera & light', '01  •  Atelier', '02  •  Cherry workbench', '03  •  Brush jar',
       '05  •  Terminal & keyboard']
DICT = '04  •  B001–02   /   English dictionary'
OLD = {'bench_sign': ('06  •  B007   /   The idea', 'Back bench sign'),
       'tray': ('10  •  B008   /   Ceramic tray', 'Ceramic tray')}


def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def T(v):
    return [[1, 0, 0, v[0]], [0, 1, 0, v[1]], [0, 0, 1, v[2]], [0, 0, 0, 1]]


def maxdiff(A, B):
    return max(abs(a - b) for ra, rb in zip(A, B) for a, b in zip(ra, rb))


def compare(bd, ad, ap):
    fails = []
    F = lambda *m: fails.append(' '.join(map(str, m)))
    for k in ('scene_props', 'libraries'):
        if bd[k] != ad[k]:
            F(k, 'changed')
    movers = {n: g for g, v in ap['movers'].items() for n in v['members']}
    dic = set(ap['dictionary_removed']['objects'])
    if len(dic) != 39 or sorted(bd['collections'].get(DICT, {}).get('objects', [])) != sorted(dic):
        F('dictionary removal list is not the 04 collection', len(dic))
    dmats = {m for n in dic for m, _ in bd['objects'][n]['mats'] if m}
    shared = {m for n, o in bd['objects'].items() if n not in dic for m, _ in o['mats'] if m in dmats}
    gone_ok = dmats - shared   # materials only the dictionary used: purged on save, allowed to vanish
    rest = {v['rest_empty']: g for g, v in ap['movers'].items()}
    bo, ao = bd['objects'], ad['objects']
    if set(ao) != (set(bo) - dic) | set(rest):
        F('object set', 'added', sorted(set(ao) - set(bo)), 'removed', sorted(set(bo) - set(ao)))
    for n, o in bo.items():
        if n not in ao:
            continue
        if n in dic:
            F('dictionary object still in set', n); continue
        a = ao[n]
        for k in o:
            if k in ('collections', 'in_scene') and n in movers:
                continue
            if o[k] != a.get(k):
                F('object', n, k, o[k], '->', a.get(k))
        if n in movers:
            g = movers[n]
            if o['collections'] != [OLD[g][0]] or a['collections'] != [OLD[g][1]]:
                F('mover collections', n, o['collections'], a['collections'])
    for e, g in rest.items():
        a = ao.get(e, {})
        if a.get('type') != 'EMPTY' or a.get('collections') != [OLD[g][0]] or a.get('parent'):
            F('rest empty', e, a.get('type'), a.get('collections'), a.get('parent'))
    # evaluated per-frame state
    for f, bf in bd['per_frame'].items():
        af = ad['per_frame'][f]
        bpo, apo = bf['objects'], af['objects']
        for n, s in bpo.items():
            if n in dic:
                if n in apo:
                    F('dictionary object still evaluated', n)
                continue
            if n in movers:
                g = movers[n]
                v = ap['movers'][g]
                if maxdiff(v['matrix_world'][n], s['mw']) > 2e-6:      # proof matrices are the real ones
                    F('mover stored matrix != dumped world', n)
                emp = apo.get(v['rest_empty'])
                if emp is None:
                    F('rest empty not evaluated', v['rest_empty']); continue
                if maxdiff(emp['mw'], T(v['instance_offset'])) > 1e-6:
                    F('rest empty not at instance offset', v['rest_empty'])
                w = matmul(matmul(emp['mw'], T([-x for x in v['instance_offset']])), v['matrix_world'][n])
                if maxdiff(w, s['mw']) > 2e-6:
                    F('instanced world moved', n, maxdiff(w, s['mw']))
                if n in apo and apo[n] != s:
                    F('mover still in scene and changed', n)
                continue
            if apo.get(n) != s:
                F('evaluated state changed', n, f)
        for n in apo:
            if n not in bpo and n not in rest:
                F('new evaluated object', n)
        # materials
        exp = {}
        for x in ap['exposed']:
            exp.setdefault(x['material'], []).append(x)
        if set(af['materials']) - set(bf['materials']) or (set(bf['materials']) - set(af['materials'])) - gone_ok:
            F('material set changed', sorted(set(bf['materials']) ^ set(af['materials'])))
        for m, bm in bf['materials'].items():
            am = af['materials'].get(m)
            if am is None:
                continue
            if m in gone_ok:
                F('dictionary-only material kept with users?', m) if ad['materials'].get(m, {}).get('users') else None
                continue
            if m not in exp:
                if am != bm:
                    F('material changed', m)
                continue
            for k in bm:
                if k not in ('nodes', 'links') and bm[k] != am[k]:
                    F('material field', m, k)
            want_links = set(bm['links'])
            for x in exp[m]:
                key = '%d:%s' % (x['input'], x['socket'])
                bv = bm['nodes'][x['node']]['inputs'].get(key)
                if bv is None:
                    F('exposed input was linked before', m, key); continue
                if abs(bv - x['rest']) > 1e-6:
                    F('rest != old value', m, key, bv, x['rest'])
                an = am['nodes'][x['node']]['inputs']
                if key in an:
                    F('exposed input not linked after', m, key)
                att = [k for k, v in am['nodes'].items() if v['type'] == 'ShaderNodeAttribute' and v['attr'] == x['prop']]
                if len(att) != 1 or am['nodes'][att[0]]['attr_type'] != 'VIEW_LAYER':
                    F('attribute node', m, x['prop'], att); continue
                adds = [l.split('>')[1].rsplit('.', 1)[0] for l in am['links'] if l.split('>')[0].rsplit('.', 1)[0] == att[0]]
                if len(adds) != 1 or am['nodes'][adds[0]]['type'] != 'ShaderNodeMath':
                    F('attribute not feeding one math node', m, adds); continue
                addn = am['nodes'][adds[0]]
                if abs(addn['inputs'].get('1:Value', 1e9) - x['rest']) > 1e-6:
                    F('ADD constant != rest', m, addn['inputs'])
                outl = [l for l in am['links'] if l.split('>')[0].rsplit('.', 1)[0] == adds[0]]
                if len(outl) != 1 or outl[0].split('>')[1].rsplit('.', 1)[0] != x['node']:
                    F('ADD not feeding the exposed input', m, outl)
                want_links |= {l for l in am['links'] if l.split('>')[0].rsplit('.', 1)[0] == att[0]} | set(outl)
                del an  # noqa
            if set(am['links']) != want_links:
                F('unexpected link change', m, sorted(set(am['links']) ^ want_links)[:4])
            new_nodes = set(am['nodes']) - set(bm['nodes'])
            if len(new_nodes) != 2 * len(exp[m]) or set(bm['nodes']) - set(am['nodes']):
                F('node set', m, sorted(new_nodes), sorted(set(bm['nodes']) - set(am['nodes'])))
            for k, bn in bm['nodes'].items():
                an = dict(am['nodes'][k])
                bn2 = dict(bn)
                ins_a = dict(an['inputs']); ins_b = dict(bn2['inputs'])
                for x in exp[m]:
                    if x['node'] == k:
                        ins_b.pop('%d:%s' % (x['input'], x['socket']), None)
                if ins_a != ins_b or {q: an[q] for q in an if q != 'inputs'} != {q: bn2[q] for q in bn2 if q != 'inputs'}:
                    F('original node changed', m, k)
    # collections
    bc, ac = bd['collections'], ad['collections']
    for c in bc:
        if c not in ac and c != DICT:
            F('collection gone', c)
    if DICT in ac:
        F('dictionary collection still in set')
    if set(ac) - set(bc) != {'Back bench sign', 'Ceramic tray', 'Workshop environment'}:
        F('new collections', sorted(set(ac) - set(bc)))
    for c, v in bc.items():
        a = ac.get(c)
        if a is None:
            continue
        if c == 'Workshop set':
            if a['children'] != ['Workshop environment', OLD['bench_sign'][0], OLD['tray'][0]] or a['objects']:
                F('Workshop set children', a['children'])
        elif c in (OLD['bench_sign'][0], OLD['tray'][0]):
            g = 'bench_sign' if c == OLD['bench_sign'][0] else 'tray'
            if a['objects'] != [ap['movers'][g]['rest_empty']] or a['children']:
                F('old mover collection', c, a['objects'])
        elif a != v:
            F('collection changed', c)
    if ac.get('Workshop environment', {}).get('children') != ENV:
        F('environment children', ac.get('Workshop environment', {}).get('children'))
    for g, v in ap['movers'].items():
        if sorted(ac.get(v['collection'], {}).get('objects', [])) != sorted(v['members']):
            F('mover collection members', v['collection'])
    if len(ap['exposed']) != 11:
        F('exposed count', len(ap['exposed']))
    return fails


if __name__ == '__main__':
    bd, ad, ap = (json.load(open(p)) for p in sys.argv[1:4])
    fails = compare(bd, ad, ap)
    for f in fails[:40]:
        print('FAIL', f)
    print('SET EXPOSE COMPARE', 'PASS' if not fails else 'FAIL', 'n_fails', len(fails))
    sys.exit(0 if not fails else 1)
