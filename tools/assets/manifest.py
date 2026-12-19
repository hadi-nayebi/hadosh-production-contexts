"""Write assets/manifest.json: every file the film loads (video.json assets, fonts, the voice clips in cues.json)
with its sha256, size and the reason it is in the film. The compiler page refuses nothing; this file is the record,
and tools/qa/preflight.py fails when a file no longer matches its hash or an asset on disk is not used.
  python3 tools/assets/manifest.py"""
import json, hashlib, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(ROOT)
v = json.load(open('video.json')); c = json.load(open('cues.json'))
def h(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
files = {}
import glob, re
for k, a in v['assets'].items():
    if '{n}' in a['src']:   # a frame sequence: every frame file on disk that matches its pattern
        rx = re.compile('^' + re.escape(a['src']).replace(re.escape('{n}'), r'\d+') + '$')
        for p in sorted(glob.glob(a['src'].replace('{n}', '*'))):
            if rx.match(p): files[p] = {'id': k, 'why': 'frame of ' + k}
    else: files[a['src']] = {'id': k, 'why': a.get('why', '')}
for f in v['fonts']: files[f['src']] = {'id': f"font:{f['family']} {f['weight']}", 'why': 'type (IBM Plex, OFL 1.1)'}
for L in c['lines']: files[L['clip']] = {'id': L['id'], 'why': f"voice line {L['id']} ({L.get('voice','')})"}
out = {'about': 'Every file the film loads, with its sha256. Written by tools/assets/manifest.py; checked by tools/qa/preflight.py.', 'files': {}}
for p in sorted(files):
    out['files'][p] = dict(files[p], sha256=h(p), bytes=os.path.getsize(p))
json.dump(out, open('assets/manifest.json', 'w'), indent=1, ensure_ascii=False)
print(len(out['files']), 'files')
