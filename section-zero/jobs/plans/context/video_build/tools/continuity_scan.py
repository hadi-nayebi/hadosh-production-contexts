#!/usr/bin/env python3
"""Run the object-continuity check (vb_gate G8) on every beat of a scene tree, without editing anything.

usage: continuity_scan.py [--tree <.../muse-polish>] [--units U01,U02,...] [--through B082.8] [--json out.json] [--usage usage.json]
Generic: reads the root scene + config (continuity_check.load_cfg); prints one line per failing beat.
"""
import argparse, copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import continuity_check as cc

HOME = os.path.expanduser('~')
ap = argparse.ArgumentParser()
ap.add_argument('--tree', default=f'{HOME}/workspace/section-zero/video_build/staging/section-zero/muse-polish')
ap.add_argument('--root', default='section-zero-b001-035.final.json')
ap.add_argument('--units', default='')
ap.add_argument('--json')
ap.add_argument('--usage')
ap.add_argument('--config')
ap.add_argument('--through', default='', help='scan beats in film order up to and including this beat id (unit labels may be stale)')
a = ap.parse_args()
SYS = os.path.join(a.tree, 'system')
sys.path.insert(0, os.path.join(SYS, 'capture'))
import scene_include, scene_sequence
spec = scene_include.load(os.path.join(SYS, 'scenes', a.root))
r = scene_sequence.resolve(copy.deepcopy(spec))
vis = cc.Visibility(r)
cfg = cc.load_cfg(a.config)
units = set(x for x in a.units.split(',') if x)
sets = {b['id']: vis.beat_assets(b) for b in r['beats']}
rows, prev = [], None
for b in r['beats']:
    bid = b['id']
    if a.through and rows and rows[-1]['beat'] == a.through:
        break
    if units and b.get('unit') not in units:
        prev = b; continue
    ok, f = cc.check_sets(bid, sets[bid], prev and prev['id'], sets[prev['id']] if prev else set(), vis.assets, cfg)
    rows.append({'beat': bid, 'unit': b.get('unit'), 'pass': ok, 'findings': f})
    prev = b
fails = [x for x in rows if not x['pass']]
for x in fails:
    print(f"FAIL {x['beat']} ({x['unit']}) {len(x['findings'])}: " + ' | '.join(x['findings'][:3]))
nwarn = sum(1 for x in rows if x['pass'] and x['findings'])
print(f"G8 scan: {len(rows)} beats, {len(fails)} fail, {nwarn} warn-only, objects={len(cfg.get('objects') or [])}")
if a.json:
    json.dump({'beats': len(rows), 'fail': len(fails), 'rows': rows}, open(a.json, 'w'), indent=1)
if a.usage:
    use = {}
    for bid, s in sets.items():
        for aid in s:
            use.setdefault(aid, []).append(bid)
    json.dump(use, open(a.usage, 'w'), indent=0, sort_keys=True)
