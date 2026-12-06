"""Join the locked workshop and the current computer review at the first new frame."""
import json
import subprocess as sp
import sys
import tempfile
from pathlib import Path
import numpy as np
import render as r

def run(*args):
    sp.run(['ffmpeg','-v','error','-nostdin','-y',*map(str,args)],check=True)

master,section,out=map(lambda s:Path(s).resolve(),sys.argv[1:4])
lock=9137
# The short review starts seven seconds before the lock. Pick a real keyframe
# after the first photograph reaches full size so the remaining video can be copied.
data=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-skip_frame','nokey','-show_frames','-show_entries','frame=pts_time','-of','json',str(section)])
join=next(round(float(f['pts_time'])*30) for f in json.loads(data)['frames'] if float(f['pts_time'])>12)
intro=join-210
samples=(lock+r.N)*1600
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    run('-i',master,'-map','0:v:0','-c','copy',d/'locked.mp4')
    enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-bf','0','-threads','4','-crf','15','-preset','veryfast','-pix_fmt','yuv420p',str(d/'entry.mp4')],stdin=sp.PIPE)
    for i in range(intro):
        if i<147:
            im=r.base.copy()
            scale=.008+(1-.008)*i/147
            r.layer(im,r.cell2,r.p2,r.C,np.eye(2)*r.s2*scale,1.)
        else:im=r.frame(i)
        enc.stdin.write(im.tobytes())
    enc.stdin.close()
    assert enc.wait()==0
    run('-ss',f'{join/30:.9f}','-i',section,'-map','0:v:0','-c','copy',d/'remaining.mp4')
    manifest=d/'join.txt'
    manifest.write_text(f"file 'locked.mp4'\nduration {lock/30:.9f}\nfile 'entry.mp4'\nduration {intro/30:.9f}\nfile 'remaining.mp4'\n")
    run('-f','concat','-safe','0','-i',manifest,'-c','copy',d/'picture.mp4')
    run('-i',master,'-map','0:a','-c','copy','-f','adts',d/'locked.aac')
    # Keep the original AAC frames and their priming. Start new audio at the
    # next AAC packet boundary, accounting for the locked last partial packet.
    spare=(-lock*1600)%1024
    run('-i',r.D/'mix.wav','-af',f'atrim=start_sample={68*1600+spare}','-c:a','aac','-b:a','192k','-f','adts',d/'tail.aac')
    tail=(d/'tail.aac').read_bytes()
    prime=((tail[3]&3)<<11)+(tail[4]<<3)+(tail[5]>>5)
    (d/'sound.aac').write_bytes((d/'locked.aac').read_bytes()+tail[prime:])
    rule=f'setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{samples}-(N-1)*1024)'
    run('-i',d/'picture.mp4','-f','aac','-i',d/'sound.aac','-itsoffset',f'{lock/30-7:.9f}','-i',section,'-map','0:v','-map','1:a','-map','2:s','-c','copy','-bsf:a','aac_adtstoasc,'+rule,'-disposition:s:0','0','-movflags','+faststart',out)
