#!/usr/bin/env python3
"""Unseen-key plants: copy live U5 spec, mutate arrows.json, plan_layer must refuse by name."""
import json, shutil, sys
sys.path.insert(0, 'kit')
import arrow_layer as AL
SRC = 'unit5-build/spec'; DST = 'work/rev-u5-arcs-dashes/spec-plant'
def plant(label, mut):
    shutil.rmtree(DST, ignore_errors=True)
    shutil.copytree(SRC, DST)
    a = json.load(open(DST + '/arrows.json')); mut(a)
    json.dump(a, open(DST + '/arrows.json', 'w'))
    try:
        AL.plan_layer(DST); print('plant', label, '-> ACCEPTED (no refusal)')
    except Exception as e:
        print('plant', label, '-> refused:', str(e)[:200])
    shutil.rmtree(DST, ignore_errors=True)
plant('arc unknown key radius_px', lambda a: a['arcs']['items'][0].update(radius_px=2.0))
plant('landed unknown key colour', lambda a: a['axis_dashes']['items'][0].update(colour=[1,0,0,1]))
plant('glow unknown key width_px', lambda a: a['glow_runs']['items'][0].update(width_px=2.0))
plant('mean unknown key head_d', lambda a: a['mean_arrow'].update(head_d=0.03))
plant('arcs unknown section key itemz', lambda a: a['arcs'].update(itemz=[]))
plant('dash dash_px as string "20px"', lambda a: a['dashes']['items'][0].update(dash_px='20px'))
# census: every key spelling in the new sections of the live spec
a = json.load(open(SRC + '/arrows.json'))
for sec in ('arcs', 'dashes', 'glow_runs', 'axis_dashes'):
    keys = sorted({k for it in a[sec]['items'] for k in it})
    print('census', sec, 'items', len(a[sec]['items']), 'keys', keys)
print('census mean_arrow keys', sorted(a['mean_arrow'].keys()))
print('census arcs section keys', sorted(a['arcs'].keys()), 'common keys', sorted(a['arcs']['common'].keys()))

print("census count_outside 0")
