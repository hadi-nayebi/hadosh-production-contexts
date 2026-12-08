"""Cut the two additional materials lines while preserving the approved voice and picture outside the join."""
from pathlib import Path
from fractions import Fraction
import subprocess as sp
import av
import numpy as np
from scipy.io import wavfile

import approved_direction as edit
import focused_review as film
from material_continuity import handler, START, STOP
from repair_848 import pcm, RATE, AAC

ROOT=Path(__file__).resolve().parent
BASE=ROOT/'Section-Zero-Direction-Restored-Workshop-Handoff.mp4'
SOURCE=ROOT/'Section-Zero-Direction-Restored-House-Materials.mp4'
TARGET=ROOT/'Section-Zero-Direction-Full-Review-Restored.mp4'
CUT_FIRST,CUT_LAST=13578,13962  # 452.6 and 465.4, in video frames
DELTA=CUT_LAST-CUT_FIRST
SAMPLES=DELTA*1600
JOIN=CUT_FIRST*1600
assert SAMPLES%AAC==0

def compose_join():
    keys=film.keyframes(SOURCE)
    x,dx=max(k for k in keys if k[0]<=CUT_FIRST)
    y,dy=min(k for k in keys if k[0]>=CUT_LAST)
    # Re-encode only the one GOP bridge around the removed frames.
    video=ROOT/'language-review/material-picture-join.mp4'
    inputs=((x,CUT_FIRST),(CUT_LAST,y))
    with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24',
                   '-s','1280x720','-r','30','-i','-','-an','-c:v','libx264',
                   '-crf','15','-preset','veryfast','-threads','4','-bf','2',
                   '-g','250','-sc_threshold','0','-x264-params','sps-id=1:repeat-headers=1',
                   '-vf','scale=out_color_matrix=bt709','-pix_fmt','yuv420p',
                   '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                   '-video_track_timescale','15360',str(video)],stdin=sp.PIPE) as proc:
        for left,right in inputs:
            for start in range(left,right,24):
                proc.stdin.write(film.frames(SOURCE,start,min(right-start,24)).tobytes())
        proc.stdin.close()
        assert proc.wait()==0
    # A short equal-sum ramp in the narration gap joins only the underlying score.
    a=(JOIN-6400)//AAC*AAC
    b=(JOIN+6400+AAC-1)//AAC*AAC
    pre=pcm(SOURCE,a,b)
    post=pcm(SOURCE,a+SAMPLES,b+SAMPLES)
    ramp=np.arange(a,b)
    u=np.clip((ramp-(JOIN-2400))/4800,0,1)
    mix=(u*u*(3-2*u))[:,None]
    raw=ROOT/'language-review/material-audio-join.wav'
    snd=raw.with_suffix('.m4a')
    wavfile.write(raw,RATE,np.float32(pre*(1-mix)+post*mix))
    film.ff('-y','-i',raw,'-c:a','aac','-b:a','256k',snd)

    with av.open(SOURCE) as src,av.open(TARGET,'w',options={'movflags':'+faststart'}) as out, \
         av.open(video) as encoded,av.open(snd) as audio_patch:
        sv,sa=src.streams.video[0],src.streams.audio[0]
        ov,oa=out.add_stream_from_template(sv),out.add_stream_from_template(sa)
        pv,pa=encoded.streams.video[0],audio_patch.streams.audio[0]
        assert pv.time_base==sv.time_base==Fraction(1,15360)
        assert pa.time_base==sa.time_base==Fraction(1,RATE)
        vp=[film.parameter_sets(pv,q) if q.is_keyframe else q for q in encoded.demux(pv) if q.dts is not None]
        assert len(vp)==y-x-DELTA
        patch={}
        for q in audio_patch.demux(pa):
            if q.pts is not None and 0<=q.pts<b-a:
                patch[q.pts+a]=q
        assert len(patch)==(b-a)//AAC
        count=[0,0]
        vi=iter(vp)
        for p in src.demux(sv,sa):
            if p.dts is None:continue
            if p.stream.index==sv.index:
                clock=p.dts
                if dx<=clock<dy-DELTA*film.TICKS:
                    p=next(vi)
                    p.pts+=x*film.TICKS
                    p.dts+=x*film.TICKS
                elif dy-DELTA*film.TICKS<=clock<dy:
                    continue
                elif clock>=dy:
                    if clock==dy:p=film.parameter_sets(sv,p)
                    p.pts-=DELTA*film.TICKS
                    p.dts-=DELTA*film.TICKS
                p.duration=film.TICKS
                p.stream=ov
                count[0]+=1
            else:
                base=p.pts
                if a<=base<a+SAMPLES:
                    continue
                clock=base-SAMPLES if base>=a+SAMPLES else base
                if clock in patch:
                    duration=p.duration
                    p=patch.pop(clock)
                    p.pts=p.dts=clock
                    p.duration=duration
                else:
                    p.pts=p.dts=clock
                p.stream=oa
                count[1]+=1
            out.mux(p)
        assert next(vi,None) is None and not patch
    print('Frame and audio packet counts',count,'removed',DELTA,'frames',flush=True)

def main():
    render,_=edit.load_computer()
    edit.MASTER,edit.TARGET=BASE,SOURCE
    edit.apply_patches([(START,STOP,lambda:handler(render,compact=True))],stem='material-tightened')
    compose_join()

if __name__=='__main__':
    main()
