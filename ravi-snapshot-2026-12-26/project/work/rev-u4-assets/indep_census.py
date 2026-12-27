# REV-U4-ASSETS independent census from the v3 dump (cwd PROJ). Read-only.
import json,collections,re
d=json.load(open('unit4-build/dump/dump-v3.json')); O={o['name']:o for o in d['objects']}
c=json.load(open('unit4-build/assets/u4-props-census.json'))['rows']
g=json.load(open('unit4-build/assets/groups.json'))
print('dump',len(O),'census',len(c),'names equal',set(O)==set(c))
B=collections.Counter(r['group'].split(':')[0] for r in c.values()); print(dict(B))
# lib origin independent: linked set objects vs static_set
libobj={n for n,o in O.items() if o['lib']!='local'}
ss={n for n,r in c.items() if r['group']=='static_set'}
print('dump linked objs',len(libobj),'static_set',len(ss),'static_set==linked',ss==libobj, 'linked libs',collections.Counter(O[n]['lib'] for n in libobj))
# kept = groups members
mem=set()
for grp in (g['groups'] if isinstance(g['groups'],list) else g['groups'].values()):
    m=grp.get('members') or grp.get('objects') or []
    mem|=set(m)
kept={n for n,r in c.items() if r['group'].startswith('u4_props')}
print('groups members',len(mem),'== census kept',mem==kept, 'root', g.get('animated_root'))
# never-visible kept / visible dropped
vis=lambda n:c[n].get('visible_frames') or 0
print('kept never visible',sorted(n for n in kept if vis(n)==0)[:20], sum(1 for n in kept if vis(n)==0))
for b in ('deleted','excluded','unit_camera','rigged_assets'):
    vv=sorted((n,vis(n)) for n,r in c.items() if r['group'].startswith(b) and vis(n)>0)
    print(b,'visible>0:',len(vv), vv[:40])
# Z axis / kit-built name pattern census over kept (broad, case-insensitive)
pat=re.compile(r'axis|spindle|\bz\b|grid|arrow|shaft|leader|filament|tether|vector|thread',re.I)
hits=sorted(n for n in kept if pat.search(n)); print('kept matching kit/axis pattern',len(hits)); [print('  ',n,'|',c[n]['parent'],'|',c[n].get('first_visible'),vis(n)) for n in hits]
