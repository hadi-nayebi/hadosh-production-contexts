"""Census: every Unit 4 spec object belonging to the size/history axes (layout group 03.02 Size and history +
arrows.json history_axis rods as named by kit arrow_layer.arrow_names) vs the objects the NE-1 fill gives a lifetime."""
import json, sys, os
sys.path.insert(0, 'kit'); import arrow_layer as AL
sp='unit4-build/spec/'
L=json.load(open(sp+'layout.json'))['objects']; A=json.load(open(sp+'arrows.json'))
F=json.load(open('unit4-build/spec-rows-NE1-fill.json'))['entries']
grp={k for k,v in L.items() if 'Size and history' in (v.get('collection') or '') and not (v.get('collection') or '').startswith('04')}
rods=set()
for e in A.get('history_axis',[]):
    n=AL.arrow_names(e['id'],'history'); rods|=set(n.values())
covered={e['match']['object'] for e in F if e['op']=='replace_runs'} | {e['select']['owner'] for e in F if e['op']=='replace_channel'}
covered|={'Origin grid | Grid \u2022 size and history | axes'}
allobj=grp|rods
out=sorted(allobj-covered)
print('group objects', sorted(grp)); print('history rods', sorted(rods)); print('covered', sorted(covered))
print('outside fill:', out); print('COUNT_OUTSIDE', len(out))
