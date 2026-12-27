import json, os, shutil, subprocess, sys, hashlib, time
P="/home/hatch/workspace/projects/section-zero-blender"
root="/tmp/rev-retime/proj"; shutil.rmtree(root,ignore_errors=True)
os.makedirs(root+"/draft/u4/c01"); os.makedirs(root+"/kit")
for s,d in [("draft/film_gate.py","draft/film_gate.py"),("draft/retime_record.py","draft/retime_record.py"),("kit/retime_scene.py","kit/retime_scene.py")]:
    shutil.copy(f"{P}/{s}",f"{root}/{d}")
src=root+"/gen.blend"; out=root+"/retimed.blend"; rp=root+"/retimed.retime.json"; rec=root+"/draft/u4/c01/retime.json"
def write(p,b,t=None):
    open(p,'wb').write(b)
    if t: os.utime(p,(t,t))
def report(pauses=[[119,-9],[1290,-3]],n0=1962,n1=1950,s=None,d=None,cm=0,t=2000):
    json.dump({'src':s or src,'dst':d or out,'pauses':pauses,'old_frames':n0,'new_frames':n1,'curve_mismatches':cm,
               'retime_property':{'orig_frames':n0,'pauses':pauses}},open(rp,'w')); os.utime(rp,(t,t))
def run(*a):
    if os.path.exists(rec): os.remove(rec)
    r=subprocess.run([sys.executable,root+"/draft/retime_record.py","u4","c01"]+list(a),capture_output=True,text=True)
    return r.returncode,(r.stdout+r.stderr).strip().splitlines()[-1] if (r.stdout+r.stderr).strip() else "",os.path.exists(rec)
def base():
    write(src,b'GEN unretimed 1962',1000); write(out,b'RETIMED 1950',3000); report()
base(); print("good expect1950",run('--src',src,'--out',out,'--expect','1950'))
# gate span checks on good record
sys.path.insert(0,root+"/draft"); import film_gate as fg
for s,e in [(1,671),(672,1286),(1287,1950)]:
    print("span",s,e,fg.source_span({'unit':'u4','chunk':'c01','start':s,'end':e}))
base(); print("wrong expect1949",run('--src',src,'--out',out,'--expect','1949'))
base(); print("swapped",run('--src',out,'--out',src,'--expect','1950'))
base(); print("missing src",run('--src',root+'/nope.blend','--out',out))
base(); os.remove(rp); print("unretimed/no report",run('--src',src,'--out',out,'--expect','1950'))
base(); write(out,b'UNRETIMED copy overwrote retimed path',4000); print("out replaced after report (unretimed bytes, newer mtime)",run('--src',src,'--out',out,'--expect','1950'))
base(); write(out,b'EDITED retimed blend, tweaked prop',4000); print("out edited after report",run('--src',src,'--out',out,'--expect','1950'))
base(); report(pauses=[[119,-12]]); print("wrong pauses same total [[119,-12]]",run('--src',src,'--out',out,'--expect','1950'))
base(); report(pauses=[[500,-9],[1290,-3]]); print("wrong pause point [[500,-9],..]",run('--src',src,'--out',out,'--expect','1950'))
# already-retimed src: report claims src is the 1950 retimed blend, pauses applied again ->1929? use -12 total 1938
write(src,b'ALREADY RETIMED 1950',1000); write(out,b'DOUBLE RETIMED',3000); report(pauses=[[119,-9],[1290,-3]],n0=1950,n1=1938)
print("already-retimed src, expect1938",run('--src',src,'--out',out,'--expect','1938'))
print("already-retimed src, expect1950 (u4 cmd)",run('--src',src,'--out',out,'--expect','1950'))
base(); write(src,b'GEN edited after retime',2500); print("src edited after report",run('--src',src,'--out',out,'--expect','1950'))
base(); write(src,b'DIFFERENT GEN, old mtime restored',500); print("src replaced old-mtime",run('--src',src,'--out',out,'--expect','1950'))
base(); report(pauses=[[119.0,-9],[1290,-3]]); print("float pause frame (unseen shape)",run('--src',src,'--out',out,'--expect','1950'))
base(); report(pauses=[[119,-9],[119,-3]]); print("duplicate pause frame [[119,-9],[119,-3]]",run('--src',src,'--out',out,'--expect','1950'))
base(); report(pauses=[[0,-9],[1290,-3]]); print("pause frame 0",run('--src',src,'--out',out,'--expect','1950'))
# hand-written record at gate: produced_by/report sha fake
base(); rc,msg,_=run('--src',src,'--out',out,'--expect','1950')
r=json.load(open(rec)); r['produced_by']='hand-written by reviewer'; r['retime_report_sha256']='e'*64; r['retime_report']='/nonexistent.json'; r['time']='whenever'
json.dump(r,open(rec,'w'))
m={'unit':'u4','chunk':'c01','start':1,'end':671,'blend':out,'blend_sha256':r['output_sha256']}
print("gate hand-written record retime_problem:",fg.retime_problem(m,r['source_sha256']))
print("gate unretimed manifest (blend=src, no record):", end=" ")
os.remove(rec); m2=dict(m,blend=src,blend_sha256=r['source_sha256']); print(fg.retime_problem(m2,r['source_sha256']))
