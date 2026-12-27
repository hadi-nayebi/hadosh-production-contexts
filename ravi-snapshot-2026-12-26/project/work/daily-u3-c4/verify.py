import hashlib, json, subprocess, os, glob, collections
Y = os.path.expanduser('~/workspace/your_files/unit3-c4/')
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
def sha(p):
    h = hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()
def probe(p):
    o = subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0',
        '-show_entries','stream=width,height,nb_read_frames,duration','-of','json',p])
    s = json.loads(o)['streams'][0]
    a = subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
        '-show_entries','stream=duration','-of','csv=p=0',p]).decode().strip()
    return s, float(a)
rows = []
for name, frames in [('Unit-03-C4-draft.mp4',760),('Units-01-02-03C1C2C3C4-joined-draft.mp4',7052)]:
    p = Y+name; s,a = probe(p)
    rows.append(dict(file=p, sha256=sha(p), width=s['width'], height=s['height'],
                     frames=int(s['nb_read_frames']), expected_frames=frames,
                     video_s=float(s['duration']), audio_s=a))
stills = sorted(glob.glob(Y+'Unit-03-C4-still-f*.png'))
assert len(stills)==1, stills
still = stills[0]
o = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
    '-show_entries','stream=width,height','-of','json',still])
s = json.loads(o)['streams'][0]
rows.append(dict(file=still, sha256=sha(still), width=s['width'], height=s['height']))
cls = json.load(open(P+'draft/u3/c04/gate-classification.json'))
counts = dict(collections.Counter(p['class'] for p in cls['pairs']))
fc = json.load(open(P+'draft/u3/c04/film-checks.json'))
checks = {k:v['verdict'] for k,v in fc['checks'].items()}
ok = all(r.get('frames',r.get('expected_frames'))==r.get('expected_frames',r.get('frames')) for r in rows) \
     and all(abs(r['video_s']-r['audio_s'])<0.05 for r in rows[:2]) \
     and rows[2]['width']==1280 and rows[2]['height']==720 \
     and counts=={'B':19,'C':5} and cls['judgment']=='pending-hadi' \
     and checks.get('draft-frames')=='PASS' and checks.get('every-frame-compare')=='PASS' \
     and checks.get('unit-gate')=='FAIL'
print(json.dumps(dict(files=rows, classification=counts, judgment=cls['judgment'],
                      classified_by=cls['classified_by'], reviewed_by=cls['reviewed_by'],
                      film_checks=checks, verdict='PASS' if ok else 'FAIL'), indent=1))
raise SystemExit(0 if ok else 1)
