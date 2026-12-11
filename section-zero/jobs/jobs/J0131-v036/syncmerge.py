# syncmerge.py BRANCH STRETCH : make a 2-parent merge commit on BRANCH = live tree + the stretch's own files from BRANCH
# + live root with the stretch's $include lines added (additive). Fast-forward update (no force). J0131.
import sys,json,base64
from ghx import *
br,stretch=sys.argv[1],sys.argv[2]
ROOT='system/scenes/section-zero-b001-035.final.json'
live=head('muse/section-zero-polish'); bh=head(br)
lt=tree(live); bt=tree(bh)
own=[p for p in bt if p.startswith(P) and (f'/{stretch}' in p or f'{stretch}.json' in p or (stretch=='b036-040' and any(f'/B03{d}_voice' in p for d in '6789') or p.endswith('/B040_voice.wav')) or (stretch=='b041-045' and any(f'/B04{d}_voice' in p for d in '12345')))]
own=[p for p in own if bt[p]!=lt.get(p)]
print('own files',len(own)); [print(' ',p[len(P):]) for p in own]
r=json.loads(blob(lt[P+ROOT]))
inc={'b036-040':(['section-zero/b036-040.json#/audio_runs/audio-8'],['section-zero/b036-040.json#/nodes/in-film-8'],[]),
     'b041-045':(['section-zero/b041-045.json#/audio_runs/audio-b041'],['section-zero/b041-045.json#/nodes/in-film-b041'],['spaces','styles'])}[stretch]
have=lambda L,s: any(isinstance(x,dict) and x.get('$include')==s for x in L)
for s in inc[0]:
    if not have(r['audio'],s): r['audio'].append({'$include':s})
ch=r['root']['children']
for s in inc[1]:
    if not have(ch,s):
        idx=max(i for i,c in enumerate(ch) if isinstance(c,dict) and str(c.get('$include','')).startswith('section-zero/b0'))
        ch.insert(idx+1,{'$include':s})
for k in inc[2]:
    s=f'section-zero/{stretch}.json#/{k}'
    if k not in r: r[k]={'$include':[s]}
    elif s not in r[k].get('$include',[]): r[k]['$include'].append(s)
txt=json.dumps(r,indent=1,ensure_ascii=False)+'\n'
open(f'root_merged_{stretch}.json','w').write(txt)
if '--dry' in sys.argv: print([c.get('$include') for c in ch][-4:]); sys.exit()
rb=api('POST','/git/blobs',{'content':base64.b64encode(txt.encode()).decode(),'encoding':'base64'})['sha']
base_tree=api('GET',f'/commits/{live}')['commit']['tree']['sha']
entries=[{'path':p,'mode':'100644','type':'blob','sha':bt[p]} for p in own]+[{'path':P+ROOT,'mode':'100644','type':'blob','sha':rb}]
nt=api('POST','/git/trees',{'base_tree':base_tree,'tree':entries})['sha']
c=api('POST','/git/commits',{'message':f'J0131 sync {stretch}: merge live {live[:7]} into {br} (additive root includes, stretch files kept)','tree':nt,'parents':[bh,live]})['sha']
api('PATCH',f'/git/refs/heads/{br}',{'sha':c,'force':False})
print(json.dumps({'merge':c,'parents':[bh[:7],live[:7]]}))
