"""Replace the five narration windows and their dependent visuals on the existing clock."""
from pathlib import Path
import json, argparse, math, tempfile

import numpy as np
from scipy.io import wavfile

from assemble_recut import copy_registered_span, new_time
from continue_direction import RATE, invoke, level, pcm, soften, underscore
from prefix_audio import chunks, restore_music, COMP_FROM_MUSIC
import render_revision as grounded

D=Path(__file__).resolve().parent
FPS=30
AAC=1024
END=439.8333333333333
PICTURE=(77,78,79,80,81,85,86,89,90,91,92)
PATCHES=json.loads((D/'patches.json').read_text())

def pictures(base,tmp):
    pieces=[]
    def old(start,end):
        path=tmp/f'old{start}.mp4'
        count=round((end-start)*30)
        if start:
            copy_registered_span(base,path,round(start*FPS),count)
        else:
            invoke('-i',base,'-map','0:v:0','-frames:v',count,'-c','copy',path)
        pieces.append((path,count/FPS))
    old(0,new_time(77))
    for start,stop in [(77,82),(85,87),(89,92)]:
        if start==85:old(new_time(82),new_time(85))
        if start==89:old(new_time(87),new_time(89))
        for n in range(start,stop):
            file=D/'renders'/f'{n}.mp4'
            pieces.append((file,round((new_time(n+1)-new_time(n))*FPS)/FPS))
    pieces.append((D/'renders'/'exit.mp4',round((END-new_time(92))*FPS)/FPS))
    lines=tmp/'list.txt'
    lines.write_text(''.join(f"file '{file}'\nduration {time:.9f}\n" for file,time in pieces))
    out=tmp/'video.mp4'
    invoke('-f','concat','-safe','0','-i',lines,'-map','0:v','-c','copy',
           '-bsf:v','setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512',out)
    return out

def sound(base,master,tmp):
    old=pcm(base)
    bed_cut=grounded.BASE_SOUND_FRAMES/FPS
    pre=underscore(master,239)
    post=grounded.score_cut(master,math.ceil((END-bed_cut)*FPS)+31)
    ref=level(pcm(master,297.9,300.9))
    prior=tmp/'prior.aac'
    invoke('-i',base,'-map','0:a','-c','copy','-f','adts',prior)
    parts=list(chunks(prior.read_bytes()))
    qa={}
    for id,q in PATCHES.items():
        lo=int((q['start']-.045)*RATE/AAC)+1
        hi=int((q['start']+q['seconds']-.095)*RATE/AAC)+1
        a,b=(lo-1)*AAC,(hi-1)*AAC
        oldmix=old[a:b]
        bed,index=(pre,a+round(COMP_FROM_MUSIC*RATE)) if id=='053' else (post,a-round(bed_cut*RATE))
        rebuild,corr,shift=restore_music(oldmix,bed,index)
        edge=round(.060*RATE)
        weight=np.ones(len(oldmix))
        weight[:edge]=np.linspace(0,1,edge)
        weight[-edge:]=weight[:edge][::-1]
        rebuild=oldmix*(1-weight[:,None])+rebuild*weight[:,None]
        voice=pcm(D/'assets'/f'{id}.wav',q['source_start'],q['source_end']).copy()
        soften(voice,round(.022*RATE))
        voice*=min(.76/max(.001,abs(voice).max()),ref/max(.001,level(voice)))
        start=round((q['start']+q['voice_start'])*RATE)-a
        assert edge<start and start+len(voice)<len(rebuild)-edge
        rebuild[start:start+len(voice)]+=voice
        assert float(np.max(np.abs(rebuild)))<.97
        wav=tmp/f'{id}.wav'
        encoded=tmp/f'{id}.aac'
        wavfile.write(wav,RATE,rebuild.astype('f4'))
        invoke('-i',wav,'-c:a','aac','-b:a','192k','-f','adts',encoded)
        repl=list(chunks(encoded.read_bytes()))[1:1+hi-lo]
        assert len(repl)==hi-lo
        parts[lo:hi]=repl
        qa[id]={'packet_start':lo,'packet_end_exclusive':hi,'score_stereo_correlation':corr,
                'score_alignment_shift_seconds':shift,'peak':float(np.max(np.abs(rebuild))),
                'source_voice_level':float(level(voice))}
    out=tmp/'patched.aac'
    out.write_bytes(b''.join(parts))
    return out,qa

def narration(base,output):
    text=base.read_text().strip().split('\n\n')
    assert len(text)==59
    by_id={'053':4,'090':41,'092':43,'098':49,'103':54}
    for id,index in by_id.items():
        text[index]=PATCHES[id]['line']
    output.write_text('\n\n'.join(text)+'\n')

def build(base,master,out):
    with tempfile.TemporaryDirectory() as path:
        tmp=Path(path)
        vid=pictures(base,tmp)
        aud,qa=sound(base,master,tmp)
        length=round(END*RATE)
        clock=f'aac_adtstoasc,setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{length}-(N-1)*1024)'
        invoke('-i',vid,'-f','aac','-i',aud,'-map','0:v','-map','1:a',
               '-c','copy','-bsf:a',clock,'-movflags','+faststart',out)
    narration(base.with_name(base.stem+'-Narration.txt'),out.with_name(out.stem+'-Narration.txt'))
    (D/'audio-verify.json').write_text(json.dumps(qa,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('master',type=Path)
    p.add_argument('output',type=Path)
    x=p.parse_args()
    build(x.base,x.master,x.output)
