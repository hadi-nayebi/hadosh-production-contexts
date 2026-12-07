"""Match the existing concept-space and training takes at the Beat 079/080 join."""
from argparse import ArgumentParser
from pathlib import Path
from itertools import zip_longest
from tempfile import TemporaryDirectory
import subprocess as sp
import av
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt

RATE = 48000
AAC = 1024
# The full cut and its source are sample-aligned here.
SOURCE_OFFSET = 14_819_200
START = round(519.75 * RATE / AAC) * AAC
STOP = round(529.66 * RATE / AAC) * AAC

def ff(*args, **options):
    return sp.run(['ffmpeg','-v','error','-nostdin',*map(str,args)],check=True,**options)

def pcm(path, first, last):
    result = ff('-ss',f'{first/RATE:.10f}','-i',path,'-vn','-ac','2','-ar',RATE,
                '-af',f'atrim=end_sample={last-first}','-f','f32le','-',stdout=sp.PIPE)
    audio = np.frombuffer(result.stdout,'<f4').reshape(-1,2).copy()
    assert len(audio)==last-first
    return audio

def mix(master, source):
    audio = pcm(master,START,STOP)
    original = pcm(source,START-SOURCE_OFFSET,STOP-SOURCE_OFFSET)
    t = (np.arange(len(audio))+START)/RATE
    def ramp(a,b):
        return .5-.5*np.cos(np.pi*np.clip((t-a)/(b-a),0,1))
    def window(a,b,c,d):
        return ramp(a,b)*(1-ramp(c,d))
    # Carry the source room tone through the splice in the speech-free gap.
    bed = window(526.94,527.07,527.38,527.51)
    audio = (audio*(1-bed[:,None])+original*bed[:,None])
    mid = audio.mean(1)
    # Match the revised take to its neighbors using restrained mid-channel
    # presence and level adjustments. Stereo ambience remains as delivered.
    local = window(520.04,520.25,526.89,527.02)
    english = window(527.55,527.71,529.27,529.46)
    presence = sosfiltfilt(butter(2,[1700,4400],btype='bandpass',fs=RATE,output='sos'),mid)
    mid_fix = (10**(1.55*local/20)-1)*mid
    mid_fix += (10**(0.9*local/20)-1)*presence
    mid_fix += (10**(1.35*english/20)-1)*mid
    edited = np.asarray(audio+mid_fix[:,None],dtype=np.float32)
    assert np.max(np.abs(edited)) < .88
    return edited

def install(master, audio, target):
    with av.open(master) as src,av.open(audio) as repl,av.open(target,'w',options={'movflags':'+faststart'}) as out:
        sv,sa=src.streams.video[0],src.streams.audio[0]
        ra=repl.streams.audio[0]
        assert sa.codec_context.extradata == ra.codec_context.extradata
        streams=[out.add_stream_from_template(s) for s in (sv,sa)]
        replacements={}
        for packet in repl.demux(ra):
            if packet.pts is not None and 0<=packet.pts<STOP-START:
                packet.pts += START
                packet.dts += START
                replacements[packet.pts] = packet
        assert list(replacements)==list(range(START,STOP,AAC))
        for packet in src.demux(sv,sa):
            if packet.dts is None:
                continue
            audio_track = int(packet.stream.index==sa.index)
            if audio_track and packet.pts in replacements:
                packet = replacements.pop(packet.pts)
            packet.stream=streams[audio_track]
            out.mux(packet)
        assert not replacements

def verify(master,target):
    for stream in ('video','audio'):
        n=0
        with av.open(master) as a,av.open(target) as b:
            avs,bvs=[getattr(f.streams,stream)[0] for f in (a,b)]
            for x,y in zip_longest(a.demux(avs),b.demux(bvs)):
                assert x is not None and y is not None
                assert (x.pts,x.dts,x.duration)==(y.pts,y.dts,y.duration)
                if x.pts is not None and (stream=='video' or not START<=x.pts<STOP):
                    assert bytes(x)==bytes(y)
                n+=int(x.pts is not None)
        print(stream,n)

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('master',type=Path)
    parser.add_argument('prior',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with TemporaryDirectory() as temporary:
        stem=Path(temporary)/'repair.wav'
        wavfile.write(stem,RATE,mix(args.master,args.prior))
        encoded=stem.with_suffix('.m4a')
        ff('-i',stem,'-c:a','aac','-b:a','256k',encoded)
        install(args.master,encoded,args.out)
    verify(args.master,args.out)
