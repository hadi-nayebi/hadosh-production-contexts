#!/usr/bin/env python3
"""Reviewer census for REV-U4-ANIMATION-CHANNEL-AUDIT: whole-JSON
anim-block walk vs builder census, live path/interp spelling
census vs PATH_OK/INTERP_OK, CSV re-derivation, reviewer plants.
Run from PROJ: python3 work/rev-u4-animation-channel-audit/census.py
"""
import csv, json, sys
from collections import Counter
sys.path.insert(0, 'work/rev-u4-animation-channel-audit')
import audit

inv = json.load(open('unit4-build/dump/dump-v3.json'))
found = []
def walk(x, path):
    if isinstance(x, dict):
        if 'fcurves' in x and isinstance(x['fcurves'], list):
            found.append((path, len(x['fcurves'])))
        for k, v in x.items():
            walk(v, path + '/' + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            walk(v, path + '[%d]' % i)
walk(inv, '')
print('whole-json anim dicts', len(found),
      'fcurves total', sum(n for _, n in found))
blocks = audit.anim_blocks(inv)
print('builder anim_blocks', len(blocks),
      'fcurves', sum(len(b[3]['fcurves']) for b in blocks))

paths, interps, mods = Counter(), Counter(), Counter()
for kind, owner, otype, anim in blocks:
    for fc in anim['fcurves']:
        paths[fc['path']] += 1
        for i in fc['interp']:
            interps[i] += 1
        for m in fc['mods']:
            mods[m] += 1
outside = [p for p in paths if not audit.PATH_OK.match(p)]
print('distinct paths', len(paths), 'count_outside PATH_OK',
      sum(paths[p] for p in outside), outside)
print('interp values', dict(interps), 'outside INTERP_OK',
      sum(n for i, n in interps.items() if i not in audit.INTERP_OK))
print('mods', dict(mods))
print('alpha-word/color paths',
      [(p, paths[p]) for p in paths
       if 'alpha' in p.lower() or 'opacity' in p.lower()
       or p == 'color'])

rows = list(csv.DictReader(
    open('work/u4-animation-channel-audit/channels.csv')))
print('csv rows', len(rows), 'verdicts',
      Counter(r['verdict'] for r in rows))
print('dof rows', [(r['owner'], r['path'], r['drawn_frames'],
                     r['verdict']) for r in rows
                    if r['path'].startswith('dof')])
print('near-miss rows', sum(1 for r in rows if r['cls'] == 'near-miss'))
ev = list(csv.DictReader(
    open('work/u4-animation-channel-audit/evaluated.csv')))
print('eval rows', len(ev), 'kinds', Counter(r['kind'] for r in ev),
      'verdicts', Counter(r['verdict'] for r in ev))

def plant(label, **kw):
    row = audit.base_row(**kw)
    cls = audit.classify(row)
    try:
        v, flags, _ = audit.judge(row, cls)
        print('plant', label, 'cls', cls, 'verdict', v, 'flags', flags)
    except Exception as e:
        print('plant', label, 'cls', cls, 'RAISES',
              type(e).__name__, e)

plant('capital Scale path', path='Scale', interp=['LINEAR'])
plant('trailing-space location', path='location ', interp=['LINEAR'])
plant('object color alpha bezier', path='color', idx=3,
      vmin=0.0, vmax=1.0, v_first=0.0, v_last=1.0)
plant('delta_rotation_euler', path='delta_rotation_euler',
      interp=['LINEAR'])
plant('hide_select bezier', path='hide_select',
      vmin=0.0, vmax=1.0, v_first=1.0, v_last=0.0)
plant('single-quote node path',
      path="nodes['Body'].inputs[0].default_value", idx=3,
      vmin=0.0, vmax=1.0, v_first=0.0, v_last=1.0)
plant('inputs[1] alpha idx3', kind='material', owner='M',
      owner_type='MATERIAL',
      path='nodes["Mix"].inputs[1].default_value', idx=3,
      vmin=0.0, vmax=1.0, v_first=0.0, v_last=1.0)
plant('intervals string entry', path='location',
      interp=['LINEAR'], intervals=[['x', 5]])
plant('intervals not list', path='location',
      interp=['LINEAR'], intervals='abc')
plant('span bool', path='location', interp=['LINEAR'],
      span=[True, 40])
plant('nkeys bool', path='location', interp=['LINEAR'], nkeys=True)
plant('interp lowercase bezier', interp=['bezier'])
plant('vmin>vmax inverted', path='location', interp=['LINEAR'],
      vmin=2.0, vmax=1.0, v_first=2.0, v_last=1.0)
