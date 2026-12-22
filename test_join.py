"""Exercise H.264 joins when one clip is shorter than the B-frame delay."""
import subprocess as sp
from pathlib import Path
import tempfile
from render import join, mix, check

def frames(path):
    rows=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:v:0','-f','framemd5','-']).decode().splitlines()
    return [x.split(',')[-1].strip() for x in rows if not x.startswith('#')]

with tempfile.TemporaryDirectory() as t:
    d=Path(t)
    for i,(n,m) in enumerate([(2,3),(1,1),(3,1),(4,6),(8,5)]):
        clips=[d/f'segment{i}-{k}.mp4' for k in range(2)]
        for c,count,color in zip(clips,[n,m],['blue','orange']):
            sp.run(['ffmpeg','-v','error','-f','lavfi','-i',f'color={color}:rate=30:size=1280x720',
                    '-frames:v',str(count),'-c:v','libx264','-threads','2','-pix_fmt','yuv420p',str(c)],check=True)
        out=d/f'joined{i}.mp4'
        final=d/f'film{i}.mp4'
        join(clips,[n,m],out)
        mix(out,final,10126-n,10125+m)
        check(final,n+m)
        if frames(final)!=frames(clips[0])+frames(clips[1]):
            raise ValueError(f'Picture order or samples changed for {n}+{m}')
        print(f'Passed {n}+{m} at 30 fps with {1600*(n+m)} stereo sample frames.')
