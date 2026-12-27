"""Plain-Python census check for unit5-build/assets/u5_props.blend.
No Blender session: kit/blend_census reads the file.

Proves against spec/assets.json + spec/layout.json:
- local objects are exactly the declared members, each once, nothing undeclared;
- animated root + group collections exist exactly once, members exactly per group;
- every member's parent is None (layout parent null for all);
- every font filepath resolves (packed/builtin exempt);
- no linked library (Unit 5 has no workshop set);
- materials named in layout + proof excluded_materials are present exactly once.
Self-probes mutate census dicts in memory only (known-bads must FAIL by name).
Run from PROJ: python3 unit5-build/check_u5_assets.py
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import blend_census

LIB = os.path.join(ROOT, 'unit5-build/assets/u5_props.blend')
PROOF = os.path.join(ROOT, 'unit5-build/proof/u5-props-extract.json')


def expected():
    A = json.load(open(os.path.join(ROOT, 'unit5-build/spec/assets.json')))
    lay = json.load(open(os.path.join(ROOT, 'unit5-build/spec/layout.json')))['objects']
    keep = {n for v in A['groups'].values() for n in v['members']}
    assert keep == set(lay)
    members = {v['collection']: sorted(v['members']) for v in A['groups'].values()}
    mats = {m for r in lay.values() for m in r['materials'] if m}
    mats |= set(json.load(open(PROOF))['excluded_materials'])
    return dict(keep=keep, members=members, root=A['animated_root']['collection'], mats=mats)


def problems(census, E, lib_path=LIB):
    bad = []
    local = [p['name'] for p in census['object_parents']]
    for n in sorted(set(local)):
        if local.count(n) > 1:
            bad.append('object %r in library %d times' % (n, local.count(n)))
    for n in sorted(E['keep'] - set(local)):
        bad.append('declared member missing from library: %r' % n)
    for n in sorted(set(local) - E['keep']):
        bad.append('undeclared local object in library: %r' % n)
    for c in [E['root']] + sorted(E['members']):
        if census['collections'].count(c) != 1:
            bad.append('collection %r count %d != 1' % (c, census['collections'].count(c)))
    cm = census.get('collection_members') or {}
    for c, mem in E['members'].items():
        if sorted(cm.get(c, [])) != mem:
            bad.append('collection %r members differ from spec/assets.json' % c)
    for p in census['object_parents']:
        if p.get('parent'):
            bad.append('member %r has parent %r, layout declares none' % (p['name'], p['parent']))
    lib_dir = os.path.dirname(os.path.abspath(lib_path))
    for f in census['fonts']:
        fp = f['filepath']
        if fp == '<builtin>' or f.get('packed'):
            continue
        path = os.path.join(lib_dir, fp[2:]) if fp.startswith('//') else fp
        if not os.path.isfile(os.path.normpath(path)):
            bad.append('font %r filepath does not resolve: %r' % (f['name'], fp))
    if census['libraries']:
        bad.append('linked libraries present, Unit 5 declares none: %r'
                   % [l['filepath'] for l in census['libraries']])
    for m in sorted(E['mats']):
        if census['materials'].count(m) != 1:
            bad.append('material %r count %d != 1' % (m, census['materials'].count(m)))
    return bad


def main():
    E = expected()
    census = blend_census.census(LIB)
    bad = problems(census, E)
    # known-bad self-probes (in-memory mutations only)
    probes = []
    c = copy.deepcopy(census); c['object_parents'] = c['object_parents'][1:]
    probes.append(('member dropped', problems(c, E)))
    c = copy.deepcopy(census)
    c['object_parents'].append(dict(c['object_parents'][0], name='Undeclared | probe'))
    probes.append(('undeclared object', problems(c, E)))
    c = copy.deepcopy(census)
    first = sorted(E['members'])[0]
    c['collection_members'][first] = c['collection_members'][first][1:]
    probes.append(('collection member dropped', problems(c, E)))
    c = copy.deepcopy(census)
    if c['fonts']:
        c['fonts'][0] = dict(c['fonts'][0], filepath='//fonts/does-not-exist.ttf', packed=False)
        probes.append(('dangling font', problems(c, E)))
    c = copy.deepcopy(census); c['materials'] = c['materials'] + [sorted(E['mats'])[0]]
    probes.append(('material duplicated', problems(c, E)))
    for name, got in probes:
        assert got, ('known-bad probe passed silently', name)
        print('probe %-24s FAILs by name: %s' % (name, got[0]))
    if bad:
        print('CHECK_U5_ASSETS FAIL')
        for b in bad:
            print(' -', b)
        return 1
    print('CHECK_U5_ASSETS PASS kept', len(E['keep']), 'groups', len(E['members']),
          'materials', len(E['mats']), 'fonts', len(census['fonts']), 'unjudged 0')
    return 0


if __name__ == '__main__':
    sys.exit(main())
