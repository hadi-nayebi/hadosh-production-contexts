"""Unseen plants vs the builder's check_rows_a on the live merged spec (in memory only)."""
import sys,copy
sys.path.insert(0,'work/u4-c1-rows-a'); import rows_a_lib as L, check_rows_a as C
f,wf,COL,TAB=C.ctx_fill(); dm=L.dump(); s=C.load_spec()
# plant 1: Focus ring (pulse sibling) left on the old run -- the live state
print('PLANT1 live Focus ring runs', s['hide']['objects']['Focus ring']['runs'], 'ring', s['hide']['objects']['B037 | Radial light']['runs'], '-> check OG-4', C.check_og4(s,wf))
# plant 2: glow plateau -- second key at value 1.0 at the old peak f228 (peak held 39 f past the word)
g=copy.deepcopy(s)
for i in range(3):
    k=C.chan_keys(g['look']['params'],'Speed grid | Passing light 153','nodes["Glow"].inputs[0].default_value',i)
    top=max(k,key=lambda x:x['co'][1]); nk=copy.deepcopy(top)
    for h in('co','hl','hr'): nk[h][0]=228.0+(nk[h][0]-top['co'][0])
    k.append(nk); k.sort(key=lambda x:x['co'][0])
print('PLANT2 glow plateau to f228 -> check OG-4', C.check_og4(g,wf))
