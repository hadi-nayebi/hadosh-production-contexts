"""Compare one freshly rebuilt delivery folder with this original."""
from pathlib import Path as P
import hashlib,json,sys
folder=P(sys.argv[1])
j=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
A=P('final6');B=folder/'final6'
report={}
for k in ['sound/Chapter.flac','sound/Bed.flac','sound/Voice.flac','cues.json','Chapter-2.txt','qa/partition.json']:
 assert sha(A/k)==sha(B/k),k
 report[k]=sha(A/k)
s=j(A/'qa/scene.json');b=j(B/'qa/scene.json')
assert s['seek_hash']==b['seek_hash']
report.update(seek_hash=s['seek_hash'],tested_positions=s['seek_count'],scene=s['exit']['scene_sha256'],rebuilt=b['exit']['scene_sha256'])
pict=j(A/'qa/study.json');other=j(B/'qa/study.json')
assert [(x['frame'],x['rgb'])for x in pict]==[(x['frame'],x['rgb'])for x in other]
report['identical_rebuilt_rgb_frames']=[x['frame'] for x in other]
p=A/'qa/pictures.sha256'
if p.exists():
 manifest=p.read_text().splitlines()
 for row in other:assert row['rgb']==manifest[row['frame']-1].split()[0]
 report['matches_original_render']=True
(A/'qa/relocated.json').write_text(json.dumps(report,indent=2))
print(report)
