"""Exercise H.264 joins when one clip is shorter than the B-frame delay."""
import subprocess as sp
from pathlib import Path
import tempfile
from render import join, mix, check, LENGTHS, AUDIO, FRAMES, FPS, SAMPLES

def frames(path):
    rows=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:v:0','-f','framemd5','-']).decode().splitlines()
    return [x.split(',')[-1].strip() for x in rows if not x.startswith('#')]

with tempfile.TemporaryDirectory() as t:
    d=Path(t)
    # Test the newest scene boundary and the newest stereo splice independently.
    boundaries = sorted({FRAMES - track[-1] for track in (LENGTHS,AUDIO) if len(track)>1})
    if not boundaries:
        boundaries=[FRAMES//2]
    cases=[(2,3),(1,1),(3,1),(4,6),(8,5)]
    for i,(n,m) in enumerate(cases):
        clips=[d/f'segment{i}-{k}.mp4' for k in range(2)]
        for c,count,color in zip(clips,[n,m],['blue','orange']):
            sp.run(['ffmpeg','-v','error','-f','lavfi','-i',f'color={color}:rate={FPS}:size=1280x720',
                    '-frames:v',str(count),'-c:v','libx264','-threads','2','-pix_fmt','yuv420p',str(c)],check=True)
        out=d/f'joined{i}.mp4'
        join(clips,[n,m],out)
        expected=frames(clips[0])+frames(clips[1])
        if FRAMES < n+m:
            check(out,n+m)
            if frames(out)!=expected:
                raise ValueError(f'Picture order or samples changed for {n}+{m}')
            continue
        for boundary in boundaries:
            first=max(1,min(boundary-n+1,FRAMES-n-m+1))
            final=d/f'film{i}-{boundary}.mp4'
            mix(out,final,first,first+n+m-1)
            check(final,n+m)
            if frames(final)!=expected:
                raise ValueError(f'Picture order or samples changed for {n}+{m}')
            print(f'Passed {n}+{m} near {boundary} at {FPS} fps with {SAMPLES*(n+m)} stereo sample frames.')
