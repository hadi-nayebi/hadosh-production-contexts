"""Plain-Python check of the Unit 2 set-link spec (RD-SET-U2, Dec 25 2026).

Proves what can be proven without Blender: unit2-build/spec/sets.json links
kit/workshop_set.blend collection 'Workshop set' (link, never append, no
override, sign/sun in never_override), the sign and tray are each drawn
EXACTLY ONCE (at-least-once and at-most-once: 'Workshop set' already
carries their rest instances, so adding bench_sign/tray rigid_movers —
which kit/build_unit.py instances unconditionally — would draw them
twice; 'Workshop environment' carries neither, so it needs both movers),
the library file exists, and
kit/check_set.py links the same collection (so its pixel-match proof covers
exactly what Unit 2 will link). The .blend is zstd-compressed, so its
contents are NOT read here; contents (sign at rest scale, sun values, no
local set objects) are verified in the admitted Blender session, list in
unit2-build/SET-LINK.md. A missing/unreadable input FAILS, never passes.

The exactly-once oracle models the builder exactly (RD-SET-U2-4,
model-based testing: the model is the oracle and must predict the
system's actual behaviour, software-testing.tech/articles/
model-based-testing). Every field kit/build_unit.py L1_sets reads
from a rigid_movers entry (build_unit.py:109-121), and its failure
mode here: the entry key is iterated but never read; v.get(
'collection') — a truthy value wins as cname (a truthy non-string
is an unknown collection, fail closed), a falsy one (missing, None,
'', 0, False, []) falls through to v['how'].split("'")[1], the
FIRST quoted name in how (missing, non-string, or quoteless how
crashes the builder: unresolvable here; an empty quoted name is an
unknown collection); v['members'][0] is the root, then used as
'Instance | ' + root, layout['objects'][root] and a rest lookup by
o.name == root, so members must be a non-empty list of non-empty
strings (the spec format; kit/asset_place.check_spec also iterates
every member) or the entry FAILS closed — a bare string would make
root its first character, a non-string member crashes the concat.
Exactly ONE collection is instanced per entry. Each cname maps to
sign/tray draws ('Workshop set' -> sign+tray, 'Workshop
environment' -> neither, 'Back bench sign' / 'Ceramic tray' ->
themselves). An unknown cname, an entry the builder cannot resolve
or build (non-dict entry, bad collection/how/members shape), or a
non-dict rigid_movers FAILS closed — never counted as zero draws.
Outside the claim, covered by the admitted-session verify list:
whether root names a real layout object / collection member,
duplicate roots across entries (the builder instances both and
keeps the last handle), and environment drawn twice (e.g.
'Workshop set' plus a 'Workshop environment' mover).

Boundary: this check judges the spec decision, not the built scene.
Out of scope: dictionary/desk-words assets (U2-ASSETS), GEN contents
(U2-COMPARE / INV-U2-RECHECK), pixel match itself (kit/check_set.py).

Run: python3 unit2-build/check_set_link.py [--selftest]
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(ROOT, 'unit2-build', 'spec', 'sets.json')
CHECK_SET = os.path.join(ROOT, 'kit', 'check_set.py')
# Blender 4.x compressed .blend starts with the zstd magic; uncompressed
# starts with b'BLENDER'. Either is a real .blend header.
MAGICS = (b'BLENDER', b'(\xb5/\xfd')
# Sign/tray exactly-once accounting, modelled on the builder.
# kit/build_unit.py L1_sets links the base collection once, then
# instances exactly one collection per rigid_movers entry:
# cname = v.get('collection') or v['how'].split("'")[1] (the entry key
# is unused), after reading v['members'][0]. COLLECTION_DRAWS maps
# every collection the builder may instance here to the sign/tray
# draws it carries ('Workshop set' = environment + sign/tray rest
# instances, U1-SET-EXPOSE; 'Workshop environment' = neither). A cname
# outside this map fails closed: the check cannot prove what it draws.
COLLECTION_DRAWS = {
    'Workshop set': {'sign': 1, 'tray': 1},
    'Workshop environment': {'sign': 0, 'tray': 0},
    'Back bench sign': {'sign': 1, 'tray': 0},
    'Ceramic tray': {'sign': 0, 'tray': 1},
}
BASE_COLLECTIONS = ('Workshop set', 'Workshop environment')


def mover_draws(movers):
    """(sign/tray draw counts, problems) for rigid_movers, builder-exact.

    Resolution mirrors L1_sets literally, including its failure modes
    for every field it dereferences (collection, how, members): an
    entry it would crash on (non-dict entry, no collection and no
    quoted name in how, members not a non-empty list of non-empty
    strings) is a problem here, not zero draws; an unknown resolved
    collection fails closed.
    """
    counts = {'sign': 0, 'tray': 0}
    out = []
    if not isinstance(movers, dict):
        return counts, ['rigid_movers must be a dict of mover entries, '
                        'got %r (build_unit.py L1_sets iterates .items())'
                        % (movers,)]
    for key, val in movers.items():
        if not isinstance(val, dict):
            out.append('rigid_movers[%r] is not a dict entry: %r '
                       '(L1_sets reads v.get/v[..] on it)' % (key, val))
            continue
        try:
            cname = val.get('collection') or val['how'].split("'")[1]
        except (KeyError, IndexError, AttributeError, TypeError):
            out.append("rigid_movers[%r] unresolvable: L1_sets takes "
                       "v.get('collection') or the first quoted name in "
                       "v['how'], entry is %r" % (key, val))
            continue
        members = val.get('members')
        if (not isinstance(members, list) or not members
                or any(not isinstance(n, str) or not n for n in members)):
            # L1_sets: root = v['members'][0], then 'Instance | ' + root,
            # layout['objects'][root], rest lookup o.name == root. A bare
            # string makes root its first character; a non-string or
            # empty member crashes or names no object. Spec format is a
            # non-empty list of non-empty strings; anything else fails
            # closed, never counted as zero draws.
            out.append("rigid_movers[%r] members must be a non-empty "
                       "list of non-empty strings (L1_sets reads "
                       "members[0] as the root of %r), got %r"
                       % (key, cname, members))
            continue
        if not isinstance(cname, str) or cname not in COLLECTION_DRAWS:
            out.append('rigid_movers[%r] resolves to unknown collection '
                       '%r: fail closed, its sign/tray draws are '
                       'unproven' % (key, cname))
            continue
        for asset in counts:
            counts[asset] += COLLECTION_DRAWS[cname][asset]
    return counts, out


def problems(spec):
    """Every way the set-link spec can be wrong, as a list (empty = right)."""
    out = []
    lib = spec.get('library') or {}
    path = lib.get('path') or ''
    full = path if os.path.isabs(path) else os.path.join(ROOT, path)
    if not os.path.isfile(full):
        out.append('library file missing: %s' % path)
    else:
        with open(full, 'rb') as fh:
            head = fh.read(7)
        if not any(head.startswith(m) for m in MAGICS):
            out.append('library file is not a .blend: %s' % path)
    if os.path.basename(path) != 'workshop_set.blend':
        out.append('library is not kit/workshop_set.blend: %s' % path)
    how = (lib.get('how') or '').lower()
    if 'link, never append' not in how:
        out.append('how must state link, never append')
    if 'no override' not in how:
        out.append('how must state no override')
    coll = lib.get('collection')
    groups = spec.get('groups')
    movers = groups.get('rigid_movers') if isinstance(groups, dict) else None
    added, mover_problems = mover_draws(movers)
    out.extend(mover_problems)
    if coll in BASE_COLLECTIONS:
        # Exactly once, both directions, counted as the builder draws:
        # base collection once + one instanced collection per mover.
        # Missing (0 draws) and duplicate (2+ draws) both fail.
        for asset in ('sign', 'tray'):
            total = COLLECTION_DRAWS[coll][asset] + added[asset]
            if total == 0:
                out.append('%s missing: %r plus rigid_movers draws it '
                           '0 times — exactly once required'
                           % (asset, coll))
            elif total > 1:
                out.append('%s drawn %d times (twice or more): %r plus '
                           'rigid_movers — exactly once required'
                           % (asset, total, coll))
    else:
        out.append("collection must be 'Workshop set' (sign/tray rest "
                   "instances included) or 'Workshop environment' with "
                   "both movers, got %r" % coll)
    never = ' '.join(lib.get('never_override') or [])
    for need in ('Window wash', 'LANGUAGE MODELS'):
        if need not in never:
            out.append('never_override must name %s' % need)
    return out


def check():
    spec = json.load(open(SPEC))
    out = problems(spec)
    src = open(CHECK_SET).read()
    if "dst.collections = ['Workshop set']" not in src:
        out.append("kit/check_set.py no longer links 'Workshop set': its "
                   'pixel-match proof would not cover the Unit 2 link')
    return out


def selftest():
    """Reference passes; each known-bad mutation fails for its own reason."""
    spec = json.load(open(SPEC))
    assert problems(spec) == [], problems(spec)
    bad = []
    m = copy.deepcopy(spec); m['library']['collection'] = 'Workshop environment'
    bad.append(('environment alone (sign/tray missing)', m, 'missing'))
    m = copy.deepcopy(spec); m['library']['how'] = 'append the set; no override'
    bad.append(('append', m, 'never append'))
    m = copy.deepcopy(spec); m['library']['how'] = 'link, never append'
    bad.append(('override allowed', m, 'no override'))
    m = copy.deepcopy(spec); m['library']['path'] = 'kit/no_such_set.blend'
    bad.append(('missing library', m, 'missing'))
    m = copy.deepcopy(spec); m['library']['never_override'] = []
    bad.append(('sign/sun overridable', m, 'never_override'))
    m = copy.deepcopy(spec); m['library']['collection'] = 'Workshop'
    bad.append(('wrong collection', m, 'Workshop set'))
    for name, mut, needle in bad:
        got = problems(mut)
        assert any(needle in p for p in got), (name, got)
    # Exactly-once, whole class: enumerate base collection x mover-entry
    # shapes, each with the outcome the BUILDER produces (L1_sets:
    # cname = collection or first quoted name in how, key unused, one
    # collection instanced per entry). Expected pass/fail is stated per
    # shape from that model, never recomputed by the code under test.
    def mv(coll=None, how=None, members=('root',)):
        e = {'members': list(members)}
        if coll is not None:
            e['collection'] = coll
        if how is not None:
            e['how'] = how
        return e
    sign = mv('Back bench sign')
    tray = mv('Ceramic tray')
    whole = mv('Workshop set')
    whole_how = mv(how="asset collection 'Workshop set' linked")
    env_mv = mv('Workshop environment')
    both = {'bench_sign': sign, 'tray': tray}
    # (name, base collection, movers, passes, needle when it fails)
    shapes = [
        # Known-good both directions.
        ('set, no movers (U2 decision)', 'Workshop set', {}, True, None),
        ('env + both movers (U1 form)', 'Workshop environment',
         both, True, None),
        ('env + renamed both', 'Workshop environment',
         {'a': sign, 'b': tray}, True, None),
        ('env + whole-set mover', 'Workshop environment',
         {'set2': whole}, True, None),
        ('env + whole-set mover via how', 'Workshop environment',
         {'set2': whole_how}, True, None),
        ('set + env mover (env twice, outside claim)', 'Workshop set',
         {'env2': env_mv}, True, None),
        ('env + collection-over-how sign, tray mover',
         'Workshop environment',
         {'m': mv('Back bench sign', "asset collection 'Ceramic tray'"),
          'tray': tray}, True, None),
        ('env + collection-over-how tray, sign mover',
         'Workshop environment',
         {'m': mv('Ceramic tray', "asset collection 'Back bench sign'"),
          'bench_sign': sign}, True, None),
        ('env + empty collection falls to how sign, tray mover',
         'Workshop environment',
         {'m': mv('', "asset collection 'Back bench sign'"),
          'tray': tray}, True, None),
        # Missing: builder instances less than the hints suggest.
        ('env alone', 'Workshop environment', {}, False, 'missing'),
        ('env + sign only', 'Workshop environment',
         {'bench_sign': sign}, False, 'tray missing'),
        ('env + tray only (how)', 'Workshop environment',
         {'tray2': mv(how="asset collection 'Ceramic tray' linked")},
         False, 'sign missing'),
        ('env + key/collection mismatch (bench_sign key, tray coll)',
         'Workshop environment',
         {'bench_sign': mv('Ceramic tray')}, False, 'sign missing'),
        ('env + how quotes tray then sign (first wins)',
         'Workshop environment',
         {'m': mv(how="asset collection 'Ceramic tray' plus "
                      "'Back bench sign'")}, False, 'sign missing'),
        ('env + how quotes sign then tray (first wins)',
         'Workshop environment',
         {'m': mv(how="asset collection 'Back bench sign' plus "
                      "'Ceramic tray'")}, False, 'tray missing'),
        ('env + collection sign, how tray, no tray mover',
         'Workshop environment',
         {'m': mv('Back bench sign', "asset collection 'Ceramic tray'")},
         False, 'tray missing'),
        # Duplicate: builder instances more than the hints suggest.
        ('set + both movers', 'Workshop set', both, False, 'exactly once'),
        ('set + renamed sign mover', 'Workshop set',
         {'sign2': sign}, False, 'sign drawn 2'),
        ('set + renamed tray mover (how)', 'Workshop set',
         {'tray2': mv(how="asset collection 'Ceramic tray' linked")},
         False, 'tray drawn 2'),
        ('set + whole-set mover', 'Workshop set',
         {'set2': whole}, False, 'drawn 2'),
        ('set + whole-set mover via how', 'Workshop set',
         {'set2': whole_how}, False, 'drawn 2'),
        ('env + both + duplicate sign', 'Workshop environment',
         {'bench_sign': sign, 'sign2': sign, 'tray': tray},
         False, 'sign drawn 2'),
        ('env + both + duplicate tray', 'Workshop environment',
         {'bench_sign': sign, 'tray': tray, 'tray2': tray},
         False, 'tray drawn 2'),
        ('env + whole-set + sign mover', 'Workshop environment',
         {'set2': whole, 'bench_sign': sign}, False, 'sign drawn 2'),
        # Fail closed: unknown or unresolvable, even when sign/tray
        # would otherwise count exactly once.
        ('set + unknown collection mover', 'Workshop set',
         {'x': mv('05 terminal & keyboard')}, False, 'unknown collection'),
        ('env + both + unknown collection mover', 'Workshop environment',
         dict(both, x=mv('05 terminal & keyboard')),
         False, 'unknown collection'),
        ('env + bench_sign key, unknown collection, tray mover',
         'Workshop environment',
         {'bench_sign': mv('05 terminal & keyboard'), 'tray': tray},
         False, 'unknown collection'),
        ('env + both + unresolvable entry (no coll/how)',
         'Workshop environment', dict(both, x=mv()), False, 'unresolvable'),
        ('env + both + how without quotes', 'Workshop environment',
         dict(both, x=mv(how='asset collection linked')),
         False, 'unresolvable'),
        ('env + both + non-dict entry', 'Workshop environment',
         dict(both, x='Back bench sign'), False, 'not a dict'),
        ('env + both + entry without members', 'Workshop environment',
         dict(both, x={'collection': 'Workshop environment'}),
         False, 'members[0]'),
        ('env + both + entry empty members', 'Workshop environment',
         dict(both, x=mv('Workshop environment', members=())),
         False, 'members[0]'),
        ('set + non-dict rigid_movers', 'Workshop set',
         ['bench_sign'], False, 'must be a dict'),
        ('set + missing rigid_movers', 'Workshop set',
         None, False, 'must be a dict'),
    ]
    # Members shapes x collection (RD-SET-U2-4): every field L1_sets
    # dereferences, modelled. Bad members on an environment mover
    # (draws neither asset) under both base collections, so only the
    # members shape can fail it; and on the sign mover itself (the
    # reviewer's false-PASS class: env + both movers, builder crashes
    # on 'Instance | ' + root / layout[root] / rest lookup).
    bad_members = [
        'B007 | On the back bench',  # bare string: root = first char
        {'root': 'root'}, None, 123, True, [],
        [123], [None], [['root']], [{}], [True], [''], [0], [False],
        ['root', 123], ['root', ''], ['root', None], ['root', ['x']],
    ]
    for i, mem in enumerate(bad_members):
        for base in BASE_COLLECTIONS:
            shapes.append(
                ('%s + env mover bad members %r' % (base, mem), base,
                 {'x': {'collection': 'Workshop environment',
                        'members': copy.deepcopy(mem)}},
                 False, 'members must be'))
        shapes.append(
            ('env + sign bad members %r + tray' % (mem,),
             'Workshop environment',
             {'bench_sign': {'collection': 'Back bench sign',
                             'members': copy.deepcopy(mem)},
              'tray': tray},
             False, 'members must be'))
    # Known-good members: one root, root + children (spec format).
    shapes += [
        ('env + sign members root+child + tray', 'Workshop environment',
         {'bench_sign': mv('Back bench sign', members=('root', 'child')),
          'tray': tray}, True, None),
        ('set + env mover members root+child', 'Workshop set',
         {'x': mv('Workshop environment', members=('root', 'child'))},
         True, None),
    ]
    # The other fields L1_sets reads, every shape: collection falsy
    # falls to how, truthy non-string is unknown; how missing /
    # non-string / quoteless is unresolvable, empty quoted name is
    # unknown; non-dict entries of every JSON type fail closed.
    for falsy in (None, '', 0, False, [], {}):
        shapes.append(
            ('env + collection %r falls to how sign + tray' % (falsy,),
             'Workshop environment',
             {'m': {'collection': falsy,
                    'how': "asset collection 'Back bench sign'",
                    'members': ['root']},
              'tray': tray}, True, None))
    for truthy in (123, True, ['Back bench sign'], {'x': 1}):
        shapes.append(
            ('env + both + collection %r' % (truthy,),
             'Workshop environment',
             dict(both, x={'collection': truthy, 'members': ['root']}),
             False, 'unknown collection'))
    for how in (None, 123, True, [], {}):
        shapes.append(
            ('env + both + how %r' % (how,), 'Workshop environment',
             dict(both, x={'how': how, 'members': ['root']}),
             False, 'unresolvable'))
    for how in ("''", "'", "asset collection '' linked"):
        shapes.append(
            ('env + both + how %r empty name' % (how,),
             'Workshop environment',
             dict(both, x={'how': how, 'members': ['root']}),
             False, 'unknown collection'))
    for entry in (None, 123, True, [], ['Back bench sign']):
        shapes.append(
            ('env + both + entry %r' % (entry,), 'Workshop environment',
             dict(both, x=entry), False, 'not a dict'))
    for name, coll, movers, passes, needle in shapes:
        m = copy.deepcopy(spec)
        m['library']['collection'] = coll
        if movers is None:
            del m['groups']['rigid_movers']
        else:
            m['groups']['rigid_movers'] = copy.deepcopy(movers)
        got = problems(m)
        if passes:
            assert got == [], (name, got)
        else:
            assert any(needle in p for p in got), (name, got)
    print('check_set_link selftest PASS (reference + %d known-bad + '
          '%d collection x mover-entry shapes vs build model, %d passing)'
          % (len(bad), len(shapes),
             sum(1 for s in shapes if s[3])))


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        selftest()
    out = check()
    for p in out:
        print('FAIL', p)
    print('SET LINK SPEC', 'PASS' if not out else 'FAIL')
    sys.exit(0 if not out else 1)
