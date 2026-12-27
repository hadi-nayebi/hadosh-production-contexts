import json, os, shutil, subprocess, sys
P=os.path.expanduser('~/workspace/projects/section-zero-blender/')
S=P+'work/rev-daily-u3-c6-chunk/scratch/'
shutil.rmtree(S, ignore_errors=True); os.makedirs(S)
src=P+'work/daily-u3-c6-chunk/Unit-03-C6-draft.mp4'
rep=json.load(open(src+'.report.json'))
def plant(name, mutate):
    d=S+name+'/'; os.makedirs(d)
    shutil.copyfile(src, d+'x.mp4')  # real copy, inode differs
    assert os.stat(src).st_ino != os.stat(d+'x.mp4').st_ino
    r=dict(rep); mutate(r)
    json.dump(r, open(d+'x.mp4.report.json','w'))
    p=subprocess.run([sys.executable,'draft/film_gate.py','deliver',d+'x.mp4.report.json',d+'dest.mp4'],
                     cwd=P, capture_output=True, text=True)
    print(name,'rc',p.returncode,'dest_exists',os.path.exists(d+'dest.mp4'))
    print((p.stderr or p.stdout).strip()[:300])
    return p.returncode, os.path.exists(d+'dest.mp4')
# bogus: report judges different bytes than assembled
a=plant('bogus', lambda r: r.update(out_sha256='0'*64))
# stale: report bound to an older/other blend than frames drawn from
b=plant('stale-blend', lambda r: r.update(blend_sha256='1'*64))
# missing assembled draft beside report
d=S+'missing/'; os.makedirs(d); json.dump(rep, open(d+'x.mp4.report.json','w'))
p=subprocess.run([sys.executable,'draft/film_gate.py','deliver',d+'x.mp4.report.json',d+'dest.mp4'],
                 cwd=P, capture_output=True, text=True)
print('missing rc',p.returncode,'dest_exists',os.path.exists(d+'dest.mp4'))
print((p.stderr or p.stdout).strip()[:300])
ok = a==(4,False) and b==(4,False) and p.returncode==4 and not os.path.exists(d+'dest.mp4')
print('PLANTS', 'PASS 3/3 refused by name, nothing copied' if ok else 'FAIL')
shutil.rmtree(S)
raise SystemExit(0 if ok else 1)
