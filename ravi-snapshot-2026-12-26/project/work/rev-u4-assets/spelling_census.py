# REV-U4-ASSETS: dump names near rig/leader/grid prefixes outside classify_u4_props regexes and not excluded. cwd PROJ
import json,re
d=json.load(open('unit4-build/dump/dump-v3.json'));c=json.load(open('unit4-build/assets/u4-props-census.json'))['rows']
A=re.compile(r'^(Vector|Length|Head|Shaft) \| ');H=re.compile(r'^(History vector|History length|History head|Rod) \| ');L=re.compile(r'^(Leader \| |B039 \| Fine leader |B035 \| Tether$)')
near=re.compile(r'(vector|length|head|shaft|rod|leader|tether|grid|filament|thread)',re.I)
out=[(o['name'],c[o['name']]['group']) for o in d['objects'] if near.search(o['name']) and not(A.match(o['name']) or H.match(o['name']) or L.match(o['name'])) and not c[o['name']]['group'].startswith('excluded')]
print('count_outside',len(out))
for x in out: print(' ',x)
