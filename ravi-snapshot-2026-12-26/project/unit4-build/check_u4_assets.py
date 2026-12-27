"""Plain-Python census check for unit4-build/assets/u4_props.blend (port of
unit3-build/check_u3_assets.py). No Blender session: kit/blend_census reads the file.

Proves against groups.json + u4-props-census.json (written from the accepted v3 dump):
- local objects are exactly the kept members, each once; nothing undeclared;
- no kit-built v3 object (boat arrow rigs, v3 grid, leaders) is present (known-bad: a v3
  arrowhead / grid division / leader in the library must FAIL by name);
- no linked-set object (e.g. the LANGUAGE MODELS sign) copied locally;
- the animated root + group collections exist exactly once, members exactly per group;
- set-parented props keep a linked-set parent (U2-BUILDER-STATIC-PLACE);
- every font filepath resolves; the workshop set is the only linked library;
- every arrow/leader material the extraction carried is in the library exactly once and
  kit/arrow_layer.resolve_material accepts it (known-bad: a renamed/duplicated one FAILS).
Self-probes mutate census dicts in memory only.
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import blend_census

ADIR = os.path.join(ROOT, 'unit4-build/assets')
LIB = os.path.join(ADIR, 'u4_props.blend')
PROOF = os.path.join(ROOT, 'unit4-build/proof/u4-assets-extract.json')


def expected():
    G = json.load(open(os.path.join(ADIR, 'groups.json')))
    C = json.load(open(os.path.join(ADIR, 'u4-props-census.json')))
    rows = C['rows']
    keep = {n for n, r in rows.items() if r['group'].startswith('u4_props:')}
    assert keep == {n for v in G['groups'].values() for n in v['members']}
    excl = {n for n, r in rows.items() if r['group'] == 'excluded:kit_built'}
    setobjs = {n for n, r in rows.items() if r['group'] == 'static_set'}
    set_parented = {n for n in keep if rows[n]['parent'] and rows[rows[n]['parent']]['group'] == 'static_set'}
    members = {v['collection']: sorted(v['members']) for v in G['groups'].values()}
    root = G['animated_root']['collection']
    arrow_mats = json.load(open(PROOF))['arrow_leader_materials']
    return dict(keep=keep, excl=excl, setobjs=setobjs, set_parented=set_parented, members=members,
                root=root, arrow_mats=arrow_mats, objects_total=len(rows))


def problems(census, E, lib_path=LIB):
    bad = []
    objs = census['objects']
    local = [p['name'] for p in census['object_parents']]   # object_parents lists LOCAL objects
    for n in sorted(set(local)):
        if local.count(n) > 1:
            bad.append('object %r in library %d times' % (n, local.count(n)))
    present = set(objs) | set(local)
    for n in sorted(E['keep'] - present):
        bad.append('kept prop missing from library: %r' % n)
    for n in sorted(E['excl'] & present):
        bad.append('kit-built v3 object in library: %r (GEN builds it; arrow_layer refuses it carried in)' % n)
    for n in sorted(E['setobjs'] & set(local)):
        bad.append('linked-set object copied locally: %r (set is linked, never copied)' % n)
    for n in sorted(set(local) - E['keep']):
        bad.append('undeclared local object in library: %r' % n)
    for c in [E['root']] + sorted(E['members']):
        if census['collections'].count(c) != 1:
            bad.append('collection %r count %d != 1' % (c, census['collections'].count(c)))
    cm = census.get('collection_members') or {}
    for c, mem in E['members'].items():
        if sorted(cm.get(c, [])) != mem:
            bad.append('collection %r members differ from groups.json' % c)
    parents = {p['name']: p for p in census['object_parents']}
    for n in sorted(E['set_parented']):
        p = parents.get(n)
        if p is None or not p.get('parent') or not p.get('parent_library'):
            bad.append('set-parented prop %r lost its linked-set parent: %r' % (n, p and p.get('parent')))
    lib_dir = os.path.dirname(os.path.abspath(lib_path))
    for f in census['fonts']:
        fp = f['filepath']
        if fp == '<builtin>':
            continue
        path = os.path.join(lib_dir, fp[2:]) if fp.startswith('//') else fp
        if not os.path.isfile(os.path.normpath(path)):
            bad.append('font %r filepath %r does not resolve from library' % (f['name'], fp))
    libs = [os.path.basename(l['filepath']) for l in census['libraries']]
    if libs != ['workshop_set.blend']:
        bad.append('linked libraries %r != [workshop_set.blend]' % libs)
    if not census['materials']:
        bad.append('no materials in library (empty evidence)')
    for n in E['arrow_mats']:
        if census['materials'].count(n) != 1:
            bad.append('arrow/leader material %r in library %d times != 1' % (n, census['materials'].count(n)))
    return bad


def preflight(census, E):
    import arrow_layer

    class Mat:
        def __init__(self, name):
            self.name = name

    class Data:
        materials = [Mat(n) for n in census['materials']]

    class FakeBpy:
        data = Data()
    for n in E['arrow_mats']:
        arrow_layer.resolve_material(FakeBpy, n, 'check_u4_assets')
    return len(E['arrow_mats'])


def selftest(E):
    census = blend_census.census(LIB)
    base = problems(census, E)
    assert not base, base[:8]
    probes = []

    def probe(label, mutate):
        c = copy.deepcopy(census)
        mutate(c)
        got = problems(c, E)
        assert got, 'known-bad NOT caught: %s' % label
        probes.append((label, got[0]))

    def add_local(c, n, parent=None):
        c['objects'].append(n)
        c['object_parents'].append(dict(name=n, parent=parent, parent_library=None))

    def rename(c, old, new):
        c['materials'][c['materials'].index(old)] = new

    probe('v3 arrowhead carried in', lambda c: add_local(c, 'Arrowhead.005'))
    probe('v3 boat shaft carried in', lambda c: add_local(c, 'Shaft | cutter'))
    probe('v3 grid carried in', lambda c: add_local(c, 'Grid \u2022 divisions'))
    probe('v3 leader carried in', lambda c: add_local(c, 'B039 | Fine leader canoe'))
    probe('sign copied locally', lambda c: add_local(c, 'B007 | LANGUAGE MODELS'))
    probe('kept prop dropped', lambda c: (c['objects'].remove(sorted(E['keep'])[0]),
                                          c['object_parents'].pop(0)))
    probe('kept prop duplicated', lambda c: c['object_parents'].append(dict(c['object_parents'][0])))
    probe('root collection dropped', lambda c: c['collections'].remove(E['root']))
    probe('member in wrong collection', lambda c: c['collection_members']['U4 | Printed surfaces'].pop())
    probe('set parent lost', lambda c: [p.update(parent=None, parent_library=None)
                                        for p in c['object_parents'] if p['name'] == 'B001 | LLM'])
    probe('font path dangling', lambda c: c['fonts'].append(dict(name='Fake', filepath='//nope.ttf', packed=False)))
    probe('extra library linked', lambda c: c['libraries'].append(dict(name='x', filepath='//other.blend')))
    probe('materials emptied', lambda c: c.update(materials=[]))
    probe('arrow material renamed', lambda c: rename(c, E['arrow_mats'][0], E['arrow_mats'][0] + '.001'))
    probe('arrow material duplicated', lambda c: c['materials'].append(E['arrow_mats'][-1]))
    return census, probes


if __name__ == '__main__':
    E = expected()
    census, probes = selftest(E)
    n_pre = preflight(census, E)
    print('U4-ASSETS CHECK PASS kept', len(E['keep']), 'excluded', len(E['excl']),
          'library local objects', len(census['object_parents']), 'materials', len(census['materials']),
          'collections', len(census['collections']), 'libraries',
          [os.path.basename(l['filepath']) for l in census['libraries']],
          'set-parented', len(E['set_parented']), 'arrow materials preflight', n_pre)
    for label, first in probes:
        print('  known-bad caught:', label, '->', first)
