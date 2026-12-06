"""Assemble registered cuts and retain the previous audio through the boat/house recap."""
from pathlib import Path
import argparse
import json
import math
import tempfile

import av
import numpy as np
from scipy.io import wavfile

from continue_direction import RATE, invoke, level, pcm, soften
from prefix_audio import chunks
import render_revision as previous

D=Path(__file__).resolve().parent
FPS=30
EDITED={74,75,82,83,86,87,188,89,90,91}
PLAN=json.loads((D/'timeline.json').read_text())
OLD=json.loads((previous.ROOT/'grounded.timing.json').read_text())
BASE=8029
TAIL=(92,93)

def original_time(n):
    return BASE/FPS+OLD[str(n)]['offset']

def new_time(n):
    return BASE/FPS+PLAN[str(n)]['offset']

def native(n):
    if n==188:
        return D/'assets/wood.wav'
    return previous.ROOT/f'takes/voice{n}.wav'

def copy_registered_span(prior, output, begin, count):
    # MP4's generic seek can select a keyframe from the previous beat when the
    # timestamp rounds down by a fraction of one time-base tick.
    with av.open(str(prior)) as source, av.open(str(output), mode="w") as dest:
        original=source.streams.video[0]
        dest_stream=dest.add_stream_from_template(original)
        dest_stream.time_base=original.time_base
        stride=round(1/(FPS*float(original.time_base)))
        start=begin*stride
        source.seek(start,stream=original,backward=True)
        written=0
        for packet in source.demux(original):
            if packet.dts is None or packet.pts<start:
                continue
            if not written:
                assert packet.is_keyframe and packet.pts==start,(begin,packet.pts)
            assert packet.pts==packet.dts
            packet.pts-=start
            packet.dts-=start
            packet.stream=dest_stream
            dest.mux(packet)
            written+=1
            if written==count:
                break
        assert written==count,(begin,count,written)

def picture(prior,tmp):
    # All reused inpoints sit on the source beat's first IDR picture. Adjacent
    # unmodified beats share a source span, so their packet order stays intact.
    pieces=[]
    def old_span(n, stop):
        start=0. if n is None else original_time(n)
        end=original_time(stop)
        count=round((end-start)*FPS)
        out=tmp/f'source-{n or "start"}.mp4'
        if start:
            copy_registered_span(prior,out,round(start*FPS),count)
        else:
            invoke('-i',prior,'-map','0:v:0','-frames:v',count,'-c','copy',out)
        pieces.append((out,count/FPS))
    old_span(None,74)
    for n in (74,75,76,82,83,84,86,87,88,188,89,90,91):
        if n in EDITED:
            pieces.append((D/'renders'/f'{n}.mp4',PLAN[str(n)]['seconds']))
        else:
            old_span(n,{76:82,84:86,88:89}[n])
    pieces.append((D/'renders'/'exit.mp4',sum(PLAN[str(n)]['seconds'] for n in TAIL)))
    f=tmp/'parts.txt'
    f.write_text(''.join(f"file '{p}'\nduration {dt:.9f}\n" for p,dt in pieces))
    out=tmp/'joined.mp4'
    invoke('-f','concat','-safe','0','-i',f,'-map','0:v:0','-c','copy','-bsf:v',
           'setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512',out)
    return out

def sound(prior,master,tmp,end):
    # Cut only the silent score tail before the old beat 89. Keep the recorded
    # earlier picture/sound and prior five corrected lines at packet precision.
    audio_boundary=original_time(89)-.16
    suffix_packet=math.floor(audio_boundary*RATE/1024)+1
    t0=(suffix_packet-1)*1024/RATE
    need=round((end-t0)*RATE)
    prior_mix=pcm(prior,t0,t0+.17)
    bed_start=previous.BASE_SOUND_FRAMES/FPS
    head=round((t0-bed_start)*RATE)
    bed=previous.score_cut(master,math.ceil((head+need)/1600)+5)[head:head+need].copy()
    assert len(bed)==need
    f=np.linspace(0,1,len(prior_mix))[:,None]
    bed[:len(f)]=prior_mix*(1-f)+bed[:len(f)]*f
    to_out=round((new_time(93)-t0)*RATE)
    ts=np.arange(need-to_out)/RATE
    bed[to_out:]*=np.interp(ts,[0.,2.3,5.5,8.4],[1.,.95,.68,.30])[:,None]
    river=pcm(D/'assets/river-ambience.mp3',audio_filter='highpass=f=96,lowpass=f=2700')[:len(ts)]
    river=river*(.0047/np.sqrt(np.mean(river*river)))
    river*=np.interp(ts,[0.,4.0,5.4,7.8,8.4],[0.,0.,.18,.93,1.])[:,None]
    bed[to_out:]+=river
    ref=level(pcm(master,297.9,300.9))
    for n in (188,89,90,91,92,93):
        q=PLAN[str(n)]
        # The next question begins once the open casements give the river context.
        onset=2.1 if n==93 else q['voice_start']
        data=pcm(native(n),q['source_start'],q['source_end']).copy()
        soften(data,round(.023*RATE))
        data*=min(.76/max(.001,abs(data).max()),ref/max(.001,level(data)))
        i=round((new_time(n)+onset-t0)*RATE)
        assert i+len(data)<=len(bed),(n,i,len(data),len(bed))
        bed[i:i+len(data)]+=data
    assert np.max(np.abs(bed))<.99
    wavfile.write(tmp/'new.wav',RATE,bed.astype('f4'))
    invoke('-i',tmp/'new.wav','-c:a','aac','-b:a','192k','-f','adts',tmp/'new.aac')
    invoke('-i',prior,'-map','0:a','-c','copy','-f','adts',tmp/'old.aac')
    retained=list(chunks((tmp/'old.aac').read_bytes()))[:suffix_packet]
    replacement=list(chunks((tmp/'new.aac').read_bytes()))[1:]
    path=tmp/'sound.aac'
    path.write_bytes(b''.join(retained+replacement))
    return path

def build(prior,master,output):
    end=BASE/FPS+sum(q['seconds'] for q in PLAN.values())
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        video=picture(prior,tmp)
        soundtrack=sound(prior,master,tmp,end)
        length=round(end*RATE)
        clock=f"aac_adtstoasc,setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{length}-(N-1)*1024)"
        invoke('-i',video,'-f','aac','-i',soundtrack,'-map','0:v:0','-map','1:a:0',
               '-c','copy','-bsf:a',clock,'-movflags','+faststart',output)
    print(f'Computer section {end:.6f}s · Full film {end+9137/30:.6f}s')

def narration():
    lines=(previous.ROOT/'Section-Zero-Computer-Grounded-Narration.txt').read_text().strip().split('\n\n')
    return '\n\n'.join(lines[:-len(OLD)]+[q['line'] for q in PLAN.values()])+'\n'

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prior',type=Path)
    parser.add_argument('master',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    build(args.prior,args.master,args.output)
    args.output.with_name(args.output.stem+'-Narration.txt').write_text(narration())
