"""Plain-Python census check for unit3-build/assets/u3_props.blend.

No Blender session: kit/blend_census reads the library file headers.
Proves, against spec/assets.json and the same exclusion rule the
extraction used (extract_u3_props.excluded_names):
- local objects are exactly the kept members, each once;
- no excluded v6 arrow/grid/leader/history object is present
  (known-bad: a v6 arrowhead in the library must FAIL by name);
- the animated root + group collections exist exactly once;
- set-parented props keep a linked-set parent (parent_library set),
  never parentless (U2-BUILDER-STATIC-PLACE);
- every font filepath resolves relative to the library file
  (U2 Oswald lesson), builtin excepted;
- the workshop set is the only linked library;
- every arrow/leader material name in
  work/arrow-layer-2/material-fill-v6.json is in the library exactly
  once (U3-ASSETS-ARROW-MATERIALS: 254 + 28 arrow-only = 282), and
  kit/arrow_layer.resolve_material accepts each against the census
  (known-bad: a renamed/duplicated fill material must FAIL by name).
Self-probes mutate census dicts in memory only, never live files.
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import blend_census
import extract_u3_props as X

LIB = os.path.join(ROOT, 'unit3-build/assets/u3_props.blend')
SPEC = os.path.join(ROOT, 'unit3-build/spec')
DUMP = os.path.join(ROOT, 'unit3-build/dump/dump-v6.json')
SET_PARENTED = {'B001 | LLM', 'B007 | Google', 'B007 | Amber spill'}
FILL = os.path.join(ROOT, 'work/arrow-layer-2/material-fill-v6.json')
# 254 extracted (U3-ASSETS) + 28 arrow-only carried in
# (U3-ASSETS-ARROW-MATERIALS); a change here must be declared there.
EXPECTED_MATERIALS = 282


def fill_names():
    fill = json.load(open(FILL))
    names = set()
    for sec in ('map_arrows', 'history_axis'):
        for v in fill[sec].values():
            for k in ('shaft', 'head'):
                x = v[k]
                names.update(x if isinstance(x, list) else [x])
    for v in fill['leaders'].values():
        names.update(v['material'])
    return sorted(names)


def expected():
    assets = json.load(open(os.path.join(SPEC, 'assets.json')))
    members = {n for v in assets['groups'].values() for n in v['members']}
    dump = json.load(open(DUMP))
    parents = {o['name']: o.get('parent') for o in dump['objects']}
    excl = X.excluded_names(members, parents)
    colls = [assets['animated_root']['collection']] + \
        [v['collection'] for v in assets['groups'].values()]
    return members - excl, excl, colls


def problems(census, keep, excl, colls, lib_path=LIB):
    bad = []
    objs = census['objects']
    # linked set objects are not in this file's local census as
    # duplicates of kept names; census lists every ID in the file,
    # linked ones included by name -- a kept name twice is a fault.
    for n in sorted(set(objs)):
        if objs.count(n) > 1 and n in keep:
            bad.append('object %r in library %d times' % (n, objs.count(n)))
    present = set(objs)
    for n in sorted(keep - present):
        bad.append('kept prop missing from library: %r' % n)
    for n in sorted(excl & present):
        bad.append('excluded v6 object in library: %r '
                   '(GEN builds it; arrow_layer refuses it carried in)' % n)
    for n in sorted(present - keep - excl):
        bad.append('undeclared object in library: %r' % n)
    for c in colls:
        if census['collections'].count(c) != 1:
            bad.append('collection %r count %d != 1'
                       % (c, census['collections'].count(c)))
    parents = {p['name']: p for p in census['object_parents']}
    for n in sorted(SET_PARENTED):
        p = parents.get(n)
        if p is None or not p.get('parent') or not p.get('parent_library'):
            bad.append('set-parented prop %r lost its linked-set parent: %r'
                       % (n, p))
    lib_dir = os.path.dirname(os.path.abspath(lib_path))
    for f in census['fonts']:
        fp = f['filepath']
        if fp == '<builtin>':
            continue
        path = os.path.join(lib_dir, fp[2:]) if fp.startswith('//') else fp
        if not os.path.isfile(os.path.normpath(path)):
            bad.append('font %r filepath %r does not resolve from library'
                       % (f['name'], fp))
    libs = [os.path.basename(l['filepath']) for l in census['libraries']]
    if libs != ['workshop_set.blend']:
        bad.append('linked libraries %r != [workshop_set.blend]' % libs)
    if not census['materials']:
        bad.append('no materials in library (empty evidence)')
    if len(census['materials']) != EXPECTED_MATERIALS:
        bad.append('library materials %d != declared %d'
                   % (len(census['materials']), EXPECTED_MATERIALS))
    for n in fill_names():
        if census['materials'].count(n) != 1:
            bad.append('arrow material %r in library %d times != 1 '
                       '(arrow_layer preflight refuses it by name)'
                       % (n, census['materials'].count(n)))
    return bad


def preflight(census):
    """kit/arrow_layer.resolve_material over the census names: the
    exact refusal GEN would hit, exercised in plain Python."""
    import arrow_layer

    class Mat:
        def __init__(self, name):
            self.name = name

    class Data:
        materials = [Mat(n) for n in census['materials']]

    class FakeBpy:
        data = Data()
    for n in fill_names():
        arrow_layer.resolve_material(FakeBpy, n, 'check_u3_assets')
    return len(fill_names())


def selftest():
    keep, excl, colls = expected()
    census = blend_census.census(LIB)
    base = problems(census, keep, excl, colls)
    assert not base, base[:8]
    probes = []

    def probe(label, mutate):
        c = copy.deepcopy(census)
        mutate(c)
        got = problems(c, keep, excl, colls)
        assert got, 'known-bad NOT caught: %s' % label
        probes.append((label, got[0]))

    probe('v6 arrowhead carried in',
          lambda c: c['objects'].append('Arrowhead.005'))
    probe('v6 grid carried in',
          lambda c: c['objects'].append('Grid • divisions'))
    probe('v6 leader carried in',
          lambda c: c['objects'].append('Leader | galleon'))
    probe('kept prop dropped',
          lambda c: c['objects'].remove(sorted(keep)[0]))
    probe('kept prop duplicated',
          lambda c: c['objects'].append(sorted(keep)[0]))
    probe('root collection dropped',
          lambda c: c['collections'].remove(colls[0]))
    probe('set parent lost',
          lambda c: [p.update(parent=None, parent_library=None)
                     for p in c['object_parents']
                     if p['name'] == 'B001 | LLM'])
    probe('font path dangling',
          lambda c: c['fonts'].append(
              dict(name='Fake', filepath='//nope.ttf', packed=False)))
    probe('extra library linked',
          lambda c: c['libraries'].append(
              dict(name='x', filepath='//other.blend')))
    probe('materials emptied',
          lambda c: c.update(materials=[]))
    def rename(c, old, new):
        c['materials'][c['materials'].index(old)] = new
    probe('arrow material renamed (same count)',
          lambda c: rename(c, 'Map | galleon | line | glow W3',
                           'Map | galleon | line | glow W3.001'))
    probe('arrow material duplicated (same count)',
          lambda c: rename(c, 'Map | kayak | line',
                           'Map | canoe | head honey W4b'))
    probe('leader material renamed (same count)',
          lambda c: rename(c, 'Inlay | #9C3D23.001', 'Inlay | #9C3D23'))
    return census, probes


if __name__ == '__main__':
    keep, excl, colls = expected()
    census, probes = selftest()
    n_pre = preflight(census)
    print('U3-ASSETS CHECK PASS kept', len(keep), 'excluded', len(excl),
          'library objects', len(census['objects']),
          'materials', len(census['materials']),
          'collections', len(census['collections']),
          'fonts', [(f['name'], f['filepath']) for f in census['fonts']],
          'libraries', census['libraries'],
          'arrow materials preflight', n_pre)
    for label, first in probes:
        print('  known-bad caught:', label, '->', first)
