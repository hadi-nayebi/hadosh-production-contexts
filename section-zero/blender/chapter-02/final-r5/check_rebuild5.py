from pathlib import Path as P
import hashlib,json,sys
dir=P(sys.argv[1])
j=lambda p: json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
A=P('final5');B=dir/'final5'
report={}
for k in ['sound/Chapter.flac','sound/Bed.flac','sound/Voice.flac','cues.json','Chapter-2.txt']:
 assert sha(A/k)==sha(B/k)
 report[k]=sha(A/k)
s=j(A/'qa/scene.json');b=j(B/'qa/scene.json')
assert s['seek_hash']==b['seek_hash']
report.update(seek_hash=s['seek_hash'],tested_positions=s['seek_count'],scene=s['exit']['scene_sha256'],rebuilt=b['exit']['scene_sha256'])
allframes={x['frame']:x['rgb']for folder in ['windows','detail'] for file in (A/folder).glob('[0-9]*.json') for x in j(file)}
rows=j(dir/'regenerated.json')
bad=[x['frame']for x in rows if x['frame'] in allframes and allframes[x['frame']]!=x['rgb']]
missing=[x['frame'] for x in rows if x['frame']not in allframes]
print('matched',len(rows)-len(bad+missing),'differences',bad,'pending',missing)
assert not bad
if not missing:
 report['identical_rebuilt_rgb_frames']=[x['frame']for x in rows]
 (A/'qa/relocated.json').write_text(json.dumps(report,indent=2))
