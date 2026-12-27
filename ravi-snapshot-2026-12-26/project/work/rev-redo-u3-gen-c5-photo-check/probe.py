import importlib.util, json, copy
spec=importlib.util.spec_from_file_location('c','unit3-build/check_photo_reexpose.py')
c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
man=json.load(open('work/u3-photo-reexpose/manifest.json'))
hdr=json.load(open('unit3-build/dump-gen-c05/gen.json'))
rec=json.load(open('unit3-build/Picture-03-GEN-c05.blend.photo-apply.json'))
def run(name,m,h,r,want_pass):
    p=c.blend_binding_problems(m,h,r)
    ok=(not p)==want_pass
    print(('PASS' if ok else 'FAIL'),name,p)
    return ok
res=[]
res.append(run('honest',man,hdr,rec,True))
# vacuous equalities: both sides missing/empty/non-sha
m=copy.deepcopy(man); del m['blend_sha256']
r=copy.deepcopy(rec); del r['blend_sha256_before']
res.append(run('both-before-missing',m,hdr,r,False))
m=copy.deepcopy(man); m['blend_sha256']=''
r=copy.deepcopy(rec); r['blend_sha256_before']=''
res.append(run('both-before-empty',m,hdr,r,False))
m=copy.deepcopy(man); m['blend_sha256']=7
r=copy.deepcopy(rec); r['blend_sha256_before']=7
res.append(run('both-before-int7',m,hdr,r,False))
m=copy.deepcopy(man); m['blend_sha256']=['x']
r=copy.deepcopy(rec); r['blend_sha256_before']=['x']
res.append(run('both-before-list',m,hdr,r,False))
# uppercase sha should fail (exact bytes binding)
r=copy.deepcopy(rec); r['blend_sha256_before']=r['blend_sha256_before'].upper()
res.append(run('uppercase-before',man,hdr,r,False))
# before==after==manifest, gen differs
r={'blend_sha256_before':man['blend_sha256'],'blend_sha256_after':man['blend_sha256']}
res.append(run('before-eq-after-eq-manifest',man,hdr,r,False))
# gen header non-dict / manifest non-dict
res.append(run('header-list',man,[],rec,False))
res.append(run('manifest-list',[],hdr,rec,False))
# apply_record unhashable shapes
res.append(run('record-set-like-list',man,hdr,[['blend_sha256_before']],False))
print('ALL PASS' if all(res) else 'FAILURES PRESENT', sum(res),'/',len(res))
