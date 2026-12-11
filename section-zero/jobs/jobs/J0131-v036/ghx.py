import os,importlib.util,base64,json,sys
spec=importlib.util.spec_from_file_location('gh',os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin/gh.py'));gh=importlib.util.module_from_spec(spec);spec.loader.exec_module(gh)
R='/repos/hadi-nayebi/hadosh-production-contexts'; P='section-zero/muse-polish/'
def api(m,p,b=None):
    st,d=gh.call(m,R+p,b)
    if st>=300: raise SystemExit(f'{m} {p} {st} {json.dumps(d)[:300]}')
    return d
def head(br): return api('GET',f'/branches/{br}')['commit']['sha']
def tree(c):
    t=api("GET",f"/commits/{c}")["commit"]["tree"]["sha"]
    return {e['path']:e['sha'] for e in api('GET',f'/git/trees/{t}?recursive=1')['tree'] if e['type']=='blob'}
def blob(sha): return base64.b64decode(api('GET',f'/git/blobs/{sha}')['content'])
def getfile(c,rel): return blob(tree(c)[P+rel])
