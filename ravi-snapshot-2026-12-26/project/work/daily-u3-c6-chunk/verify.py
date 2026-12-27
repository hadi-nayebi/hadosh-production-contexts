import hashlib, json, subprocess, os, glob
Y = os.path.expanduser('~/workspace/your_files/unit3-c6/')
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
def sha(p):
    h = hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()
p = Y+'Unit-03-C6-draft.mp4'
o = subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0',
    '-show_entries','stream=width,height,nb_read_frames,duration','-of','json',p])
s = json.loads(o)['streams'][0]
a = subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
    '-show_entries','stream=duration','-of','csv=p=0',p]).decode().strip()
rep = json.load(open(P+'work/daily-u3-c6-chunk/Unit-03-C6-draft.mp4.report.json'))
row = dict(file=p, sha256=sha(p), report_out_sha256=rep['out_sha256'],
           width=s['width'], height=s['height'], frames=int(s['nb_read_frames']),
           expected_frames=623, video_s=float(s['duration']), audio_s=float(a))
stills = sorted(glob.glob(Y+'Unit-03-C6-still-f*.png'))
assert len(stills)==1, stills
still = stills[0]
o = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
    '-show_entries','stream=width,height','-of','json',still])
ss = json.loads(o)['streams'][0]
srow = dict(file=still, sha256=sha(still), width=ss['width'], height=ss['height'])
fc = json.load(open(P+'draft/u3/c06/film-checks.json'))
checks = {k:v['verdict'] for k,v in fc['checks'].items()}
ok = row['frames']==623 and row['sha256']==row['report_out_sha256'] \
     and abs(row['video_s']-row['audio_s'])<0.05 \
     and abs(row['video_s']-623/30)<0.05 \
     and srow['width']==1280 and srow['height']==720 \
     and checks.get('draft-frames')=='PASS' \
     and checks.get('every-frame-compare')=='PASS' \
     and checks.get('unit-gate')=='PASS'
print(json.dumps(dict(files=[row,srow], c06_film_checks=checks,
                      verdict='PASS' if ok else 'FAIL'), indent=1))
raise SystemExit(0 if ok else 1)
