import importlib.util,json,pathlib,base64,sys
s=importlib.util.spec_from_file_location('gh',str(pathlib.Path.home()/'workspace/custom-connectors/custom.github-pat/bin/gh.py'));gh=importlib.util.module_from_spec(s);s.loader.exec_module(gh)
R='/repos/hadi-nayebi/hadosh-production-contexts'; PRE='section-zero/muse-polish/'
def api(m,p,b=None):
    st,r=gh.call(m,R+p,b) if b is not None else gh.call(m,R+p)
    assert st in (200,201),(st,str(r)[:300]); return r
base=open('live.sha').read().strip()   # live version the overrides were built against
live=api('GET','/commits/muse/section-zero-polish')['sha']
override={'system/scenes/section-zero-b001-035.final.json':'wt2/system/scenes/section-zero-b001-035.final.json'}
for n in ['b083-086a','b086b-087','b088-092b','b093-094d','b094e-094j','b095-099','b102-107']: override[f'system/scenes/section-zero/{n}.json']=f'frag_new/{n}.json'
moved={f['filename'][len(PRE):] for f in api('GET',f'/compare/{base}...{live}')['files']}
bad=moved & (set(override)|{'system/scenes/section-zero/b082a-082d.json'})
if bad: sys.exit('live touched '+str(bad))
br=api('GET','/commits/muse/sz-b082a-b082d')['sha']
cmp=api('GET',f'/compare/{live}...{br}')
tree=[]
for rel,loc in override.items():
    b=api('POST','/git/blobs',{'content':base64.b64encode(open(loc,'rb').read()).decode(),'encoding':'base64'})
    tree.append({'path':PRE+rel,'mode':'100644','type':'blob','sha':b['sha']})
for f in cmp['files']:
    rel=f['filename'][len(PRE):]
    if rel in override: continue
    if f['status']=='removed' or ('b082' not in rel.lower()): sys.exit('unexpected '+rel+' '+f['status'])
    tree.append({'path':f['filename'],'mode':'100644','type':'blob','sha':f['sha']})
t=api('POST','/git/trees',{'base_tree':api('GET',f'/git/commits/{live}')['tree']['sha'],'tree':tree})
c=api('POST','/git/commits',{'message':f'J0125 sync live {live[:7]} into muse/sz-b082a-b082d (P110a voices kept; B083+ +3.943 s re-applied)','tree':t['sha'],'parents':[br,live]})
api('PATCH','/git/refs/heads/muse/sz-b082a-b082d',{'sha':c['sha'],'force':False}); print(c['sha'][:7])
