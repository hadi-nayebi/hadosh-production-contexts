"""Independent REV-RD-SET-U2-4 probe.

Expected outcomes are derived here from kit/build_unit.py L1_sets
(lines 109-121) plus the check's stated boundary, not by calling the
check's own oracle:
  cname = v.get('collection') or v['how'].split("'")[1]   (key unused)
  root  = v['members'][0]; 'Instance | ' + root; layout[root]
  one collection instanced per entry; unknown cname cannot build.
  members must be a non-empty list of non-empty strings (spec format;
  asset_place.check_spec iterates every member).
Pass iff every entry is buildable in that sense AND base+movers draw
sign and tray exactly once each. Outside claim (expected pass here):
root naming a real object, duplicate roots, environment twice.
"""
import copy
import itertools
import json
import os
import sys

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'unit2-build'))
import check_set_link as chk

SPEC = json.load(open(os.path.join(ROOT, 'unit2-build/spec/sets.json')))
DRAWS = {'Workshop set': (1, 1), 'Workshop environment': (0, 0),
         'Back bench sign': (1, 0), 'Ceramic tray': (0, 1)}
MISS = object()


def expected(base, movers):
    if not isinstance(movers, dict):
        return False
    sign, tray = DRAWS[base]
    for v in movers.values():
        if not isinstance(v, dict):
            return False
        try:
            cname = v.get('collection') or v['how'].split("'")[1]
        except Exception:
            return False
        if not isinstance(cname, str) or cname not in DRAWS:
            return False
        mem = v.get('members')
        if (not isinstance(mem, list) or not mem
                or any(not isinstance(n, str) or not n for n in mem)):
            return False
        s, t = DRAWS[cname]
        sign += s
        tray += t
    return sign == 1 and tray == 1


def run(base, movers):
    spec = copy.deepcopy(SPEC)
    spec['library']['collection'] = base
    spec['groups']['rigid_movers'] = copy.deepcopy(movers)
    return chk.problems(spec) == []


collections = [MISS, None, '', 0, False, [], {}, 'Back bench sign',
               'Ceramic tray', 'Workshop set', 'Workshop environment',
               '05 terminal & keyboard', ' Back bench sign', 123, True,
               ['Back bench sign'], {'x': 1}]
hows = [MISS, None, 123, True, [], {}, '', "'", "''",
        "asset collection 'Back bench sign' linked",
        "asset collection 'Ceramic tray' linked",
        "asset collection 'Workshop set' linked",
        "asset collection 'Workshop environment' linked",
        "asset collection 'Nope' linked",
        "'Ceramic tray' plus 'Back bench sign'",
        "'Back bench sign' plus 'Ceramic tray'",
        'asset collection linked', "x '' y"]
members = [MISS, None, 123, True, [], {}, 'root', ['root'],
           ['root', 'child'], [' '], [''], [123], [None], [['root']],
           [{}], [True], [0], [False], ['root', 123], ['root', ''],
           ['root', None], ('root',)]

total = mism = 0
examples = []


def check(base, movers, label):
    global total, mism
    total += 1
    try:
        got = run(base, movers)
    except Exception as e:  # a crash is a fail, but record it separately
        got = 'CRASH %r' % (e,)
    exp = expected(base, movers)
    if got is not exp:
        mism += 1
        if len(examples) < 15:
            examples.append((label, base, movers, 'expected', exp, 'got', got))


# Single-mover full cross: base x collection x how x members.
for base in DRAWS:
    if base not in ('Workshop set', 'Workshop environment'):
        continue
    for coll, how, mem in itertools.product(collections, hows, members):
        e = {}
        if coll is not MISS:
            e['collection'] = copy.deepcopy(coll)
        if how is not MISS:
            e['how'] = copy.deepcopy(how)
        if mem is not MISS:
            e['members'] = copy.deepcopy(mem)
        check(base, {'m': e}, 'single')
    # Non-dict entries and non-dict containers.
    for entry in [None, 123, True, [], ['x'], 'Back bench sign', 0.5]:
        check(base, {'m': entry}, 'non-dict entry')
    for cont in [None, [], ['bench_sign'], 'bench_sign', 123, True, {}]:
        check(base, cont, 'container')
    # Extra fields / odd keys are ignored by the builder.
    check(base, {'bench_sign': {'collection': 'Back bench sign',
                                'members': ['root'], 'extra': [1, 2]},
                 'tray': {'collection': 'Ceramic tray',
                          'members': ['root2']}}, 'extra field')

# Multi-mover: pairs/triples of archetypes (duplicates, whole-set,
# mismatched, bad members, unknown, env mover).
def mv(coll=None, how=None, mem=('root',)):
    e = {'members': list(mem)}
    if coll is not None:
        e['collection'] = coll
    if how is not None:
        e['how'] = how
    return e

arch = [mv('Back bench sign'), mv('Ceramic tray'), mv('Workshop set'),
        mv('Workshop environment'), mv('Nope'),
        mv(how="'Back bench sign'"), mv(how="'Ceramic tray'"),
        {'collection': 'Back bench sign', 'members': 'root'},
        {'collection': 'Ceramic tray', 'members': [123]},
        {'members': ['root']}, 'junk', None]
for base in ('Workshop set', 'Workshop environment'):
    for n in (2, 3):
        for combo in itertools.product(range(len(arch)), repeat=n):
            movers = {'m%d' % i: copy.deepcopy(arch[j])
                      for i, j in enumerate(combo)}
            check(base, movers, 'multi%d' % n)

print('probe total=%d mismatches=%d' % (total, mism))
for ex in examples:
    print('MISMATCH', ex)
sys.exit(1 if mism else 0)
