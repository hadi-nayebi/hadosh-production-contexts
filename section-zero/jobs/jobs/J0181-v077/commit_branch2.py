import importlib.util,pathlib,base64,sys
s=importlib.util.spec_from_file_location('gh',str(pathlib.Path.home()/'workspace/custom-connectors/custom.github-pat/bin/gh.py'));gh=importlib.util.module_from_spec(s);s.loader.exec_module(gh)
R='/repos/hadi-nayebi/hadosh-production-contexts'; PRE='section-zero/muse-polish/'
def api(m,p,b=None):
    st,r=gh.call(m,R+p,b) if b is not None else gh.call(m,R+p); assert st in (200,201),(st,str(r)[:300]); return r
BASE='b56a5e2'
live=api('GET','/commits/muse/section-zero-polish')['sha']
if not live.startswith(BASE): sys.exit('live moved to '+live[:7]+' — re-merge')
br=api('GET','/commits/muse/sz-b078-082')['sha']
files=['system/scenes/section-zero-b001-035.final.json','system/scenes/section-zero/b078-082.json','system/scenes/section-zero/slates.json']
files+=['system/scenes/assets/opening/muse/b078-082/'+p.name for p in sorted(pathlib.Path('wt2/system/scenes/assets/opening/muse/b078-082').iterdir())]
tree=[]
for rel in files:
    b=api('POST','/git/blobs',{'content':base64.b64encode(open('wt2/'+rel,'rb').read()).decode(),'encoding':'base64'})
    tree.append({'path':PRE+rel,'mode':'100644','type':'blob','sha':b['sha']})
for bt in ['B078','B079','B079a','B080','B081','B082']:
    tree.append({'path':PRE+f'system/scenes/assets/slates/slate-{bt}.png','mode':'100644','type':'blob','sha':None})
t=api('POST','/git/trees',{'base_tree':api('GET',f'/git/commits/{live}')['tree']['sha'],'tree':tree})
c=api('POST','/git/commits',{'message':f'V077 (J0181) resume: sync live {live[:7]} into muse/sz-b078-082; root slots re-merged additively; slates B078-B082 dropped; s078 camera blended into s082 for the ball handover; two branch captions moved clear of arrows','tree':t['sha'],'parents':[br,live]})
api('PATCH','/git/refs/heads/muse/sz-b078-082',{'sha':c['sha'],'force':False}); print(c['sha'])
