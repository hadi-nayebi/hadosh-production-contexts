import csv, json, re
from collections import Counter
coll=list(csv.DictReader(open('work/u4-collection-visibility-audit/collections.csv')))
objs=list(csv.DictReader(open('work/u4-collection-visibility-audit/objects.csv')))
print('coll rows',len(coll),'verdicts',dict(Counter(r['verdict'] for r in coll)),'counted_sum',sum(int(r['counted']) for r in coll),'declared_eq_counted',all(r['declared']==r['counted'] for r in coll))
print('obj rows',len(objs),'verdicts',dict(Counter(r['verdict'] for r in objs)),'classes',dict(Counter(r['class'] for r in objs)),'memberships',sum(int(r['n_memberships']) for r in objs),'unique_names',len({r['object'] for r in objs}),'root_only',sum(r['collections']=='Scene Collection' for r in objs),'coll_hidden',sum(r['collection_hidden']=='True' for r in objs))
mem=Counter()
for r in objs:
 for c in r['collections'].split(';'): mem[c]+=1
print('member_count_mismatch',[r['collection'] for r in coll if mem[r['collection']]!=int(r['counted'])])
print('drawn_any_mismatch',[r['collection'] for r in coll if sum(1 for o in objs if o['collections']==r['collection'] and int(o['drawn'])>0)!=int(r['drawn_any'])])
dump=json.load(open('unit4-build/dump/dump-v3.json'))
print('dump collections',len(dump['collections']),'objects',len(dump['objects']),'coll_fields',sorted({k for c in dump['collections'] for k in c}))
vlc=dump['scene']['view_layer_collections']
for layer,rows in vlc.items():
 print('layer',layer,'rows',len(rows),'excluded',[p for p,e,h in rows if e],'hide_true',[p for p,e,h in rows if h],'path_depths',dict(Counter(p.count('/') for p,e,h in rows)))
names=[c['name'] for c in dump['collections']]
syn=[n for n in names if re.search(r'scene|collection',n,re.I)]
print('synonym_census names_with_scene_or_collection',syn,'count_outside',len([n for n in syn if n!='Scene Collection']))
print('membership_lib_values',dict(Counter(m[1] for o in dump['objects'] for m in o['collections'])))
print('hide_render_types',dict(Counter(type(c['hide_render']).__name__ for c in dump['collections'])))
