import json
h=json.load(open('unit4-build/spec/u4-hide-render.json'))
print('Focus ring runs',h['objects']['Focus ring']['runs'])
print('Focus ring.001 runs',h['objects']['Focus ring.001']['runs'])
print('B023 always_hidden count',len([x for x in h['always_hidden'] if 'B023' in x]))
a=json.load(open('unit4-build/spec/anim.json')); b=json.load(open('work/u4-spec-merge/spec-before/anim.json'))
def card(d): return [c for c in d['channels'] if 'speedboat' in c.get('owner','') and c.get('path')=='delta_location']
print('speedboat card delta_location channels',len(card(a)),'equal to spec-before',card(a)==card(b))
print('null action channels',sum(1 for c in a['channels'] if not c.get('action')))
