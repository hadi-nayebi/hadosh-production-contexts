import hashlib, json, subprocess, os
Y = os.path.expanduser('~/workspace/your_files/unit3-c3/')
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
for name, frames in [('Unit-03-C3-draft.mp4',886),('Units-01-02-03C1C2C3-joined-draft.mp4',6292)]:
    p = Y+name; s,a = probe(p)
    rows.append(dict(file=p, sha256=sha(p), width=s['width'], height=s['height'],
                     frames=int(s['nb_read_frames']), expected_frames=frames,
                     video_s=float(s['duration']), audio_s=a))
still = Y+'Unit-03-C3-still-f1944.png'
o = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
    '-show_entries','stream=width,height','-of','json',still])
s = json.loads(o)['streams'][0]
rows.append(dict(file=still, sha256=sha(still), width=s['width'], height=s['height']))
ok = all(r.get('frames',r.get('expected_frames'))==r.get('expected_frames',r.get('frames')) for r in rows) \
     and all(abs(r['video_s']-r['audio_s'])<0.05 for r in rows[:2]) \
     and rows[2]['width']==1280 and rows[2]['height']==720
print(json.dumps(dict(files=rows, verdict='PASS' if ok else 'FAIL'), indent=1))
raise SystemExit(0 if ok else 1)
