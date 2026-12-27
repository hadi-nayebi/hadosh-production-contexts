import json, os, shutil, struct, subprocess, sys
P='/home/hatch/workspace/projects/section-zero-blender'
SRC=P+'/unit3-build/dump-gen-c06'
h=json.load(open(SRC+'/gen.json')); keys=h['keys']; f0=h['frames'][0]
def plant(name, mutate):
    d=P+'/work/rev-u3-gen-c6/plant-'+name
    if os.path.exists(d): shutil.rmtree(d)
    os.makedirs(d)
    for fn in os.listdir(SRC):
        shutil.copyfile(SRC+'/'+fn, d+'/'+fn)
        assert os.stat(d+'/'+fn).st_ino != os.stat(SRC+'/'+fn).st_ino, fn
    mutate(d)
    r=subprocess.run([sys.executable,'unit3-build/compare_gen_u3.py',d,'--gen','gen','--ref','v6','--out',d+'/out.json'],cwd=P,capture_output=True,text=True)
    print(name,'rc',r.returncode,(r.stdout+r.stderr).strip().splitlines()[-1][:220])
    shutil.rmtree(d)
    return r.returncode
def pres_off(obj,frame):
    def m(d):
        i=keys.index(obj); p=d+'/gen.pres.u8'; b=bytearray(open(p,'rb').read())
        b[(frame-f0)*len(keys)+i]=0; open(p,'wb').write(b)
    return m
def nan_mw(obj,frame):
    def m(d):
        i=keys.index(obj); p=d+'/gen.mw.f32'; b=bytearray(open(p,'rb').read())
        struct.pack_into('<f',b,((frame-f0)*len(keys)+i)*48+12,float('nan')); open(p,'wb').write(b)
    return m
rcs=[plant('bead-off',pres_off('Shimmer bead | speedboat | rim',3930)),
     plant('nan-matrix',nan_mw('Word | speedboat',3800)),
     plant('leader-off',pres_off('Leader thread | houseboat',3800))]
print('PLANTS', 'ALL FAIL AS REQUIRED' if all(r!=0 for r in rcs) else 'HOLE %s'%rcs)
