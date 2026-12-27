#!/usr/bin/env python3
"""KIT-TEXT-FACING: declared label FONT -> Damped Track TRACK_Z to shot camera.

Plain Python (no Blender session; the in-session proof is build_unit
verify_facing at the next U6 GEN build). Judges asset_place.facing_plan /
apply_facing / facing_problems against the live Unit 6 declaration
(unit6-build/spec-pending/u6-facing.json) + layout/anim, and known-bads:
missing object, non-FONT, duplicate, wrong method, engraved census,
census label omitted, anim rotation also keyed, unknown key, empty list,
already-constrained, linked original, undeclared holder (engraved guard).
Units 1-5 declare no *-facing.json: facing_layer_name is None there, so
L6e_facing is a no-op and their specs build unchanged.
"""
import copy
import json
import os
import sys
import types

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)
import asset_place as ap  # noqa: E402

fails = []


def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name, str(detail)[:220])
    if not cond:
        fails.append(name)


def refused(name, decl, layout, anim, needle):
    try:
        ap.facing_plan(decl, layout, anim)
        check(name, False, 'accepted, expected refusal naming %r' % needle)
    except AssertionError as e:
        check(name, needle in str(e), str(e)[:220])


# ---- live Unit 6 declaration against live layout/anim
decl = json.load(open(os.path.join(ROOT, 'unit6-build/spec-pending/u6-facing.json')))
layout = json.load(open(os.path.join(ROOT, 'unit6-build/spec/layout.json')))['objects']
anim = json.load(open(os.path.join(ROOT, 'unit6-build/spec/anim.json')))
names = ap.facing_plan(decl, layout, anim)
labels = sorted(n for n, r in decl['census'].items() if r['kind'] == 'label')
engraved = sorted(n for n, r in decl['census'].items() if r['kind'] == 'engraved')
check('live U6 declaration: plan is exactly the census labels',
      sorted(names) == labels, names)
check('live U6 declaration: 11 labels, 31 engraved excluded',
      len(names) == 11 and len(engraved) == 31
      and not set(names) & set(engraved), (len(names), len(engraved)))
check('live U6 labels are FONT in layout, no anim rotation channels',
      all(layout[n]['type'] == 'FONT' for n in names)
      and not [c for c in anim['channels'] + anim['static']
               if c['owner'] in names and str(c['path']).startswith('rotation')])

# ---- Units 1-5: no declaration, no-op
for u in range(1, 6):
    d = os.path.join(ROOT, 'unit%d-build/spec' % u)
    check('unit%d spec declares no facing layer (L6e no-op)' % u,
          ap.facing_layer_name(d) is None)
check('unit6 spec declares no facing layer yet (pending overlay only)',
      ap.facing_layer_name(os.path.join(ROOT, 'unit6-build/spec')) is None)

# ---- known-bads, each refused by name
base = copy.deepcopy(decl)
d = copy.deepcopy(base); d['facing'] = d['facing'] + ['No such label']
refused('missing object refused by name', d, layout, anim, 'No such label')
non_font = next(n for n, o in layout.items() if o['type'] != 'FONT')
d = copy.deepcopy(base); d['facing'] = [non_font]; d.pop('census')
refused('non-FONT object refused by name', d, layout, anim, 'not FONT')
d = copy.deepcopy(base); d['facing'] = d['facing'] + [d['facing'][0]]
refused('duplicate object refused by name', d, layout, anim, 'duplicate')
d = copy.deepcopy(base); d['method'] = 'Track To TRACK_NEGATIVE_Z, rotation only'
refused('wrong method refused by name', d, layout, anim, 'wrong method')
d = copy.deepcopy(base); d['facing'] = [engraved[0]]
refused('engraved FONT refused by name (keyed, never constrained)',
        d, layout, anim, 'engraved')
d = copy.deepcopy(base); d['facing'] = d['facing'][:-1]
refused('census label omitted refused by name', d, layout, anim,
        'declared-but-missing')
d = copy.deepcopy(base); d['bogus_key'] = 1
refused('unknown key refused by name', d, layout, anim, 'bogus_key')
refused('empty facing list, no census refused', dict(
    layer='facing', method=ap.FACING_METHOD, facing=[]), layout, anim, 'empty')
refused('facing not a list refused', dict(
    layer='facing', method=ap.FACING_METHOD, facing='Voyage'), layout, anim,
    'not a list')
refused('unhashable name refused, no crash', dict(
    layer='facing', method=ap.FACING_METHOD, facing=[['Voyage']]),
    layout, anim, 'clean string')
rot_anim = copy.deepcopy(anim)
rot_anim['channels'] = rot_anim['channels'] + [dict(
    owner=names[0], owner_kind='OBJECT', path='rotation_quaternion', index=0)]
refused('anim rotation also keyed refused by name', base, layout, rot_anim,
        'double-drive')
# chunk-scoped shape: every label dropped, census labels dropped with them
d = copy.deepcopy(base)
d['facing'] = []
d['census'] = {n: r for n, r in base['census'].items() if r['kind'] == 'engraved'}
check('scoped-empty declaration (no labels left) accepted',
      ap.facing_plan(d, layout, anim) == [])

# ---- apply_facing / facing_problems on fake objects
class FakeConstraints(list):
    def new(self, type):
        c = types.SimpleNamespace(name=type, type=type, target=None,
                                  track_axis=None)
        self.append(c)
        return c


def fake_ob(name, type='FONT', library=None):
    return types.SimpleNamespace(
        name=name, type=type, library=library, override_library=None,
        constraints=FakeConstraints())


cam = types.SimpleNamespace(name='Camera • continuous')
ob = fake_ob(names[0])
con = ap.apply_facing(ob, cam)
check('apply_facing adds Damped Track TRACK_Z to camera, canonical name',
      con.type == 'DAMPED_TRACK' and con.track_axis == 'TRACK_Z'
      and con.target is cam and con.name == ap.FACING_CONSTRAINT)
check('facing_problems accepts the built label',
      ap.facing_problems([names[0]], {names[0]: ob}, cam.name,
                         all_objects=[ob]) == [])
try:
    ap.apply_facing(ob, cam)
    check('second apply_facing refused (no stacking)', False, 'accepted')
except AssertionError as e:
    check('second apply_facing refused (no stacking)',
          'already carries' in str(e), str(e)[:160])
try:
    ap.apply_facing(fake_ob('Mesh thing', type='MESH'), cam)
    check('apply_facing non-FONT refused', False, 'accepted')
except AssertionError as e:
    check('apply_facing non-FONT refused', 'not FONT' in str(e), str(e)[:160])
try:
    ap.apply_facing(fake_ob(names[1], library=object()), cam)
    check('apply_facing linked original refused', False, 'accepted')
except AssertionError as e:
    check('apply_facing linked original refused',
          'linked original' in str(e), str(e)[:160])
stray = fake_ob(engraved[0])
ap.apply_facing(stray, cam)
probs = ap.facing_problems([names[0]], {names[0]: ob}, cam.name,
                           all_objects=[ob, stray])
check('undeclared holder refused by name (engraved guard)',
      any(engraved[0] in p for p in probs), probs)
bare = fake_ob(names[1])
probs = ap.facing_problems([names[1]], {names[1]: bare}, cam.name)
check('declared label without constraint refused by name',
      any(names[1] in p for p in probs), probs)

print('TEXT FACING %s (%d failures)' % ('PASS' if not fails else 'FAIL', len(fails)))
sys.exit(0 if not fails else 1)
