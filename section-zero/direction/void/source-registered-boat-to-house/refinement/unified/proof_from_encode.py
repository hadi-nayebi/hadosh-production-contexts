"""Extract repeatable editorial evidence from the delivered bitstream."""
import json
from pathlib import Path
import subprocess

p=json.loads(Path('timeline.json').read_text())
s=Path('review-stills')
s.mkdir(exist_ok=True)
cut=6169/30
media='Section-Zero-Direction-Unified.mp4'

def frame(name,t,width=960):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',media,'-frames:v','1',
                    '-vf',f'scale={width}:-2',str(s/f'{name}.jpg')],check=True)

for n, v in p.items():
    for name, share in [('entry',.035),('working',.51),('settled',.95)]:
        frame(n+'-'+name,cut+v['offset']+share*v['seconds'],640)
for name,n,q in [('map','69',.91),('languages','72',.92),('phrases','80',.92),
                 ('paragraph','82',.93),('book','84',.93),('room','87',.113),
                 ('crossing','87',.55),('river','87',.975)]:
    v=p[n]
    frame(name,cut+v['offset']+q*v['seconds'])
