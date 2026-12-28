"""Rebuild the 30 fps Unit 7 narration track, cues and sidecar captions."""
from pathlib import Path
import math, json, hashlib, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d

HOME = Path(__file__).resolve().parent
SCORE_PCM = '8001e405b1fb4f2e3b8707609a314161bd9f3b475a8bf3daa5e05e3b8390a3eb'
def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def limit(signal, rate):
    # Anticipate transients without changing the timing or speed of the recording.
    # Envelope is conservative so AAC reconstruction still has headroom.
    peak = maximum_filter1d(abs(signal), 2*round(.009*rate)+1)
    gain = np.minimum(1., 10**(-2.25/20)/np.maximum(peak, 1e-9))
    for _ in range(2):
        gain = uniform_filter1d(gain, round(.007*rate))
    return signal*gain

def stamp(sample, rate):
    m,ms = divmod(round(1000*sample/rate),1000)
    minute,s = divmod(m,60)
    h,minute = divmod(minute,60)
    return f"{h:02d}:{minute:02d}:{s:02d},{ms:03d}"

def captions(record,rate,start,end):
    groups = []
    i=0
    assert ' '.join(' '.join(row.split()) for row in record['captions'])==record['text']
    for line in record['captions']:
        onset=start+480*record['words_10ms'][i][0]
        # A dense caption may borrow up to 200 ms from the next one.
        if groups:
            prev,text=groups[-1]
            onset=max(onset,min(onset+round(.20*rate),prev+round(rate*max(1.,len(text)/19.55))))
        # Let a long closing caption borrow up to 200 ms before its onset
        # if there is room and the preceding caption can still be read.
        if groups and len(groups)+1 == len(record['captions']):
            remaining=max(0.,min(.55,record['after']-.24))
            latest=end+round(remaining*rate)-round(rate*len(line)/19.48)
            least=prev+round(rate*max(1.,len(text)/19.55))
            onset=min(onset,max(least,latest,onset-round(.20*rate)))
        groups.append((onset,line))
        i += len(line.split())
    for i,(first,line) in enumerate(groups):
        if i+1==len(groups):
            extra=max(0,min(.55,record['after']-.24))
            last=max(end,min(end+round(extra*rate),first+round(rate*max(1.1,len(line)/18.25))))
        else:
            last=groups[i+1][0]
        yield f"{stamp(first,rate)} --> {stamp(last,rate)}\n{line}"

def underscore(spec, n, rate):
    # One pre-existing project excerpt at native speed. Only gain changes.
    src = HOME/spec['path']
    assert fingerprint(src)==spec['sha256']
    audio = subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-f','s16le','-'])
    bed = np.frombuffer(audio,dtype='<i2').reshape(-1,2)
    assert len(bed) >= n, 'Supply one longer source excerpt before extending the track'
    stereo = bed[:n].astype(np.float32)/32768
    # Smooth gain automation between phrase markers.
    gain=np.full(n,10**(spec['gain_db']/20),dtype=np.float32)
    point=spec['gain_trim_db_by_time']
    for (t1,d1),(t2,d2) in zip(point,point[1:]):
        start=round(t1*rate)
        end=round(t2*rate)
        if d1==d2==0 or start>=n:
            continue
        stop=min(n,end)
        u=np.arange(stop-start,dtype=np.float32)/(end-start)
        gain[start:stop] *= 10**((d1+(d2-d1)*(.5-.5*np.cos(np.pi*u)))/20)
    for k,direction in [('fade_in',1),('fade_out',-1)]:
        length = round(rate*spec[k])
        ramp=.5-.5*np.cos(np.linspace(0,np.pi,length))
        gain[::direction][:length] *= ramp
    return stereo*gain[:,None]

def main():
    cfg = json.loads((HOME/'speech.json').read_text(encoding='utf-8'))
    rate,fps=cfg['rate'],cfg['fps']
    assert rate == 48000 and fps==30
    spf = rate//fps
    cursor=round(cfg['preroll']*rate)
    waves=[np.zeros(cursor)]
    ids=set()
    srt=[]; beats=[]; transcript=[]
    for item in cfg['beats']:
        path = HOME/item['path']
        assert item['id'] not in ids
        ids.add(item['id'])
        assert fingerprint(path)==item['sha256'], f'Changed source take: {path.name}'
        hz,raw=wavfile.read(path)
        assert hz==rate and raw.ndim==1 and len(raw)==item.get('source_samples',item['samples']) and raw.dtype.kind=='i'
        # Editing a take shortens its used range. Retain the original recording.
        assert 0 < item['samples'] <= len(raw)
        y = raw[:item['samples']].astype(float)/(2**(raw.itemsize*8-1))
        # Take starts sit tightly on the consonants. Taper just the waveform edges.
        k=round(.002*rate)
        taper=np.sin(np.linspace(0,math.pi/2,k))**2
        y[:k]*=taper; y[-k:]*=taper[::-1]
        y *= 10**((cfg['master_db']+item['gain_db'])/20)
        y = limit(y,rate)
        first = cursor
        last = cursor+len(y)
        gap=round(item['after']*rate)
        assert gap>=0
        waves.extend([y,np.zeros(gap)])
        cursor=last+gap
        words=[]
        for word,(a,b) in zip(item['text'].split(),item['words_10ms'],strict=True):
            start=first+a*480; finish=first+b*480
            assert first<=start<finish<=last
            words.append(dict(word=word,start=round(start/rate,6),end=round(finish/rate,6),
                              frame=1+start//spf))
        beats.append(dict(id=item['id'],start=round(first/rate,6),end=round(last/rate,6),
                       start_frame=1+first//spf, end_frame=math.ceil(last/spf),start_sample=first,
                       end_sample_exclusive=last,after_s=item['after'],words=words))
        srt.extend(captions(item,rate,first,last))
        transcript.append(item['text'])
    frames=math.ceil(cursor/spf)
    waves.append(np.zeros(frames*spf-cursor))
    pcm=np.rint(np.concatenate(waves)*32768)
    assert abs(pcm).max()<32767
    assert len(pcm)==frames*spf
    samples=pcm.astype(np.int16)
    out=HOME/'Unit-07.wav'
    wavfile.write(HOME/'Unit-07-voice.wav',rate,np.column_stack((samples,samples)))
    bed=underscore(cfg['music'],len(samples),rate)
    mixed=np.rint(samples[:,None]+bed*32768)
    if any(item['path'].startswith('pickup/') for item in cfg['beats']):
        # Compare the recomputed music automation, then use the exact
        # signed residual from the locked mix so all untouched PCM survives.
        locked=HOME/'pickup/score.s16le'
        assert fingerprint(locked)==SCORE_PCM
        residual=np.fromfile(locked,dtype='<i2').reshape(-1,2)
        assert residual.shape==mixed.shape
        exact=samples[:,None].astype(np.int32)+residual
        assert np.max(np.abs(exact-mixed))<=1, 'Music automation changed beyond rounding'
        mixed=exact
    assert abs(mixed).max() < 32767, 'Reduce gain and recheck the peak'
    wavfile.write(out,rate,mixed.astype(np.int16))
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(out),'-c:a','aac','-b:a','256k',
                    '-movie_timescale','48000','-movflags','+faststart',str(out.with_suffix('.m4a'))],check=True)
    data=dict(fps=fps,rate=rate,frames=frames,duration_s=frames/fps,samples_per_channel=len(samples),
              source='speech.json',file=out.name,sha256=fingerprint(out),
              notes='Sample boundaries are exact. Word boundaries are estimated by forced alignment. Frames start at 1. Time starts at 0.',
              beats=beats)
    (HOME/'cues07.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    (HOME/'Unit-07.srt').write_text(''.join(f'{i+1}\n{t}\n\n' for i,t in enumerate(srt)),encoding='utf8')
    (HOME/'Unit-07.txt').write_text('\n\n'.join(transcript)+'\n',encoding='utf8')
    print(f'{len(beats)} takes / {frames} frames / {len(samples)} samples per channel / {data["sha256"]}')

if __name__=='__main__':
    main()
