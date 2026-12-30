#!/usr/bin/env python3
"""Direction, Unit 9. Rebuild the review audio or verify it against the movie.

Keep this file beside Dialogue.wav (48 kHz, 24-bit stereo), timing.json and
music09.flac. Python 3.11+, NumPy and FFmpeg with ffprobe are required.

    python3 mix09.py                         # fresh mix from supplied FLAC
    python3 mix09.py --verify                # recompute and compare
    python3 mix09.py --verify --film Unit09.mp4  # also check the encoded sound

To change duration, align the voice and timing first, then extract a fresh
excerpt using the original private workshop-underscore.mp3, in a clean copy.

    python3 mix09.py --source /path/to/workshop-underscore.mp3
    python3 mix09.py --source /path/to/Section-Zero-Player.html

Add --replace to replace mix outputs in an editable copy. Dialogue.wav and
timing.json always stay intact. See bridge09.py for a separate 8/9 join.
"""
import argparse
import base64
import mmap
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tempfile
import wave
import numpy as np

ROOT = Path(__file__).resolve().parent
SR = 48000
FIRST = 22107462   # Unit 8 starts at 16837062 and uses 5,270,400 sample frames.
SCORE_SHA = "bd790d65a86d6d8cbf12058e22f1b5c1d1b2e48433bbfeb807edea9d20235dc5"
VOICE = ROOT / 'Dialogue.wav'
TIMING = ROOT / 'timing.json'
BED = ROOT / 'music09.flac'
OUT = ROOT / 'Unit-09.wav'
REPORT = ROOT / 'mix09.json'


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def original(path, folder):
    """Locate a single original score in the saved offline player without running it."""
    if path.suffix.lower() not in ('.htm','.html'):
        return path
    key=re.compile(br'"assets/audio/workshop-underscore\.mp3"\s*:\s*\[\s*"audio/mpeg"\s*,\s*"')
    with path.open('rb') as handle,mmap.mmap(handle.fileno(),0,access=mmap.ACCESS_READ) as raw:
        entry=key.search(raw)
        require(entry is not None and key.search(raw,entry.end()) is None,'Need exactly one workshop score')
        start=entry.end()
        stop=raw.find(b'"',start)
        require(stop>start and re.match(br'\s*\]',raw[stop+1:stop+80]),'Truncated score entry')
        data=base64.b64decode(raw[start:stop],validate=True)
    require(sha256(data).hexdigest()==SCORE_SHA,'Wrong embedded score')
    target=folder/'workshop-underscore.mp3'
    with target.open('xb') as f:
        f.write(data)
    return target


def capture(*args, data=None):
    return subprocess.run(list(map(str, args)), input=data, stdout=subprocess.PIPE,
                          check=True).stdout


def probe(path):
    info = json.loads(capture('ffprobe', '-v', 'error', '-select_streams', 'a:0',
        '-show_entries', 'stream=sample_rate,channels,codec_name,duration_ts,time_base,start_pts',
        '-of', 'json', path))['streams'][0]
    require(int(info['sample_rate']) == SR and info['channels'] == 2,
            f'{path.name} must be 48 kHz stereo')
    return info


def extract(src, n, dst):
    require(digest(src) == SCORE_SHA, 'Wrong original underscore')
    require(probe(src)['codec_name'] == 'mp3', 'Wrong music source format')
    # Decode from the start, trim by sample and keep Unit 8's signed 16-bit format.
    capture('ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-n', '-i', src, '-map', '0:a:0',
        '-af', f'atrim=start_sample={FIRST}:end_sample={FIRST+n}', '-map_metadata', '-1',
        '-sample_fmt', 's16', '-c:a', 'flac', '-compression_level', '8', '-fflags',
        '+bitexact', '-flags:a', '+bitexact', dst)
    require(int(probe(dst)['duration_ts']) == n, 'Music excerpt is too short')


def pcm(path, fmt='s16le'):
    b = capture('ffmpeg','-v','error','-xerror','-nostdin','-i',path,'-map','0:a:0','-f',fmt,'-')
    dtype = dict(s16le='<i2', f32le='<f4')[fmt]
    return np.frombuffer(b,dtype=dtype).reshape(-1,2)


def voice(path, n):
    with wave.open(str(path),'rb') as wav:
        require(wav.getparams()[:4]==(2,3,SR,n), 'Expected 24-bit stereo dialogue at picture length')
        src=np.frombuffer(wav.readframes(n),np.uint8).reshape(n,2,3)
    require(np.array_equal(src[:,0],src[:,1]), 'Dialogue stem must be centered')
    b=src[:,0,:].astype(np.int32)
    y=((b[:,0] | b[:,1]<<8 | b[:,2]<<16)<<8)>>8
    return y.astype(np.float64)/8388608.


def save24(path, audio):
    require(np.max(abs(audio))<1-2**-23, 'Clipping')
    s=np.rint(audio*8388608).astype('<i4')
    with wave.open(str(path),'wb') as wav:
        wav.setparams((2,3,SR,0,'NONE','not compressed'))
        wav.writeframes(s.view('u1').reshape(-1,4)[:,:3].tobytes())


def db(x):
    return 20.*np.log10(np.maximum(x,1e-10))


def energy(x):
    return float(db(np.sqrt(np.mean(np.square(x,dtype=np.float64)))))


def blend(t):
    return .5-.5*np.cos(np.pi*np.clip(t, 0., 1.))


def region(c):
    return slice(round(SR*c['start']),round(SR*c['end']))


def gain_curve(raw, cue_list):
    n=len(raw)
    # Review the longer musical phrases without compressing individual attacks.
    # A 5-second window steers a smooth curve, retaining the dynamics of the score.
    # Control points and the dialogue-free swells are stored separately in the report.
    breaks = np.r_[np.arange(0,n,SR//2),n]
    power=np.mean(raw.astype(np.float64)**2, axis=1)
    acc=np.r_[0.,np.cumsum(power)]
    w=round(2.5*SR)
    a=np.maximum(0,breaks-w)
    b=np.minimum(n,breaks+w)
    levels=db(np.sqrt((acc[b]-acc[a])/(b-a)))
    # Earlier Unit 8 averages -41.07 dBFS RMS. Give the quieter map a little presence.
    base=np.clip(-41.5-levels,-29.,-17.)
    base=np.convolve(np.pad(base,(2,2),mode='edge'), np.array([1,2,3,2,1])/9.,'valid')
    trims=np.zeros(len(breaks))
    for c in cue_list:
        if c.get('text'):
            continue
        # Allow the language families to emerge without dialogue.
        amp=4.6
        x=breaks/SR
        span=c['end']-c['start']
        rise=min(1.15,span*.4)
        fall=min(1.05,span*.4)
        swell=amp*blend((x-c['start'])/rise)*blend((c['end']-x)/fall)
        trims=np.maximum(trims,swell)
    # Let the last thought breathe. The standalone tail fades smoothly for review.
    last=78.40466666666667  # Preserve the R7 musical release on the unchanged picture clock.
    trims=np.maximum(trims,3.0*blend((breaks/SR-last)/.9))
    # This passage in the existing recording tails off into a quiet phrase.
    # Raise only its gain. At the natural return the slew anticipates the first
    # strong attack. A short bed lift also softens the decay after later notes.
    x=breaks/SR
    ride=np.interp(x,[0,55,56,56.5,57,57.5,58,58.5,59,59.5,60,60.5],
                     [0,0,1,3,6,10,15,19,19,17,5,0],right=0.)
    for t in [62.5,66.0,69.5,73.0,76.5,80.0,83.5,87.0]:
        ride+=np.interp(x,[t-1.,t-.5,t,t+.5,t+1.],[0.,1.,3.8,2.,0.],left=0.,right=0.)
    keys=np.round(base+trims+ride,4)
    gain=np.empty(n,np.float64)
    for i,(a,b) in enumerate(zip(breaks,breaks[1:])):
        u=blend(np.arange(b-a)/(b-a))
        gain[a:b]=10.**((keys[i]+(keys[i+1]-keys[i])*u)/20.)
    return gain,[[int(s),float(v)] for s,v in zip(breaks,keys)]


def envelope(gain):
    g=gain.copy()
    for end,seconds in [(1,.28),(-1,.68)]:
        m=round(seconds*SR)
        g[::end][:m]*=blend(np.linspace(0.,1.,m))
    return g


def measure(path):
    p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-nostdin','-i',str(path),'-map','0:a:0',
                      '-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
                      capture_output=True,check=True)
    block=p.stderr.decode(errors='replace').split('Summary:')[-1]
    i=float(re.search(r'I:\s+(-?[.0-9]+) LUFS',block).group(1))
    pk=float(re.search(r'Peak:\s+(-?[.0-9]+) dBFS',block).group(1))
    return dict(integrated_lufs=i,true_peak_dbtp=pk)


def check_levels(path):
    r=measure(path)
    require(-16.3<=r['integrated_lufs']<=-13.5 and r['true_peak_dbtp']<=-1.,
            f'Review level outside limits {r}')
    return r


def correlation(a,b):
    x=a.astype(np.float64,copy=False)
    y=b.astype(np.float64,copy=False)
    return float(np.sum(x*y)/np.sqrt(np.sum(x*x)*np.sum(y*y)+1.e-22))


def check_movie(movie, y, bed, cues):
    meta=probe(movie)
    num,den=map(int,meta['time_base'].split('/'))
    require(meta['duration_ts']*num*SR==len(y)*den and meta.get('start_pts',0 if meta['codec_name'].startswith('pcm_') else None)==0,
            'Audio offset or length mismatch')
    audio=pcm(movie,'f32le')
    require(len(y)<=len(audio)<len(y)+1024, 'Unexpected decoder padding')
    audio=audio[:len(y)]
    # Remove the supplied centered narration. Check the decoded remainder against
    # the exact music samples, independently of the correlation of the full mix.
    measures={}
    intervals=[('opening',slice(0,SR))]+[(c['id'],region(c)) for c in cues]
    for name,s in intervals:
        src=y[s,None]
        foreground=audio[s]-bed[s]
        background=audio[s]-src
        vc=correlation(foreground.mean(axis=1),src[:,0]) if np.any(src) else None
        bc=correlation(background,bed[s])
        require(vc is None or vc>.99, f'Check voice in {name} ({vc})')
        require(bc>.74, f'Check music in {name} ({bc:.4f})')
        measures[name]=dict(dialogue=None if vc is None else round(vc,5),music=round(bc,5))
    return dict(codec=meta['codec_name'],samples=len(y),**check_levels(movie),stem_correlations=measures)


def report_mix(y,bed,cues):
    results={}
    start=0
    for cue in cues:
        s=region(cue)
        key=cue['id']
        require(start<=s.start<s.stop<=len(y), 'Bad cue times '+key)
        start=s.stop
        lev=energy(bed[s])
        require(-49.<lev<-30., f'Music cue level {key} {lev:.2f}')
        row=dict(music_rms_dbfs=round(lev,3))
        if cue.get('text'):
            d=energy(y[s])
            row.update(dialogue_rms_dbfs=round(d,3),difference_db=round(d-lev,3))
            require(d-lev>=20.,f'Music too loud under {key} ({d-lev:.1f} dB separation)')
        else:
            require(not np.any(y[s]), 'Speech in visual pause '+key)
        results[key]=row
    windows=[energy(bed[s:s+SR]) for s in range(0,len(y)-SR+1,SR//2)]
    require(min(windows)>-54.,'Check sustained music dip')
    return dict(cues=results,music_rms_dbfs=round(energy(bed),3),
                lowest_one_second_dbfs=round(min(windows),3),highest_one_second_dbfs=round(max(windows),3))


def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument('--source',type=Path,help='Original workshop-underscore.mp3')
    p.add_argument('--verify',action='store_true',help='Compare with saved audio without replacing it')
    p.add_argument('--replace',action='store_true',help='Allow updating generated outputs')
    p.add_argument('--film',type=Path,help='Check encoded audio against both stems')
    a=p.parse_args()
    require(not (a.verify and (a.source or a.replace)), 'Verification is read only')
    doc=json.loads(TIMING.read_text())
    n=doc['samples']
    require(doc['fps']==30 and doc['sample_rate']==SR and n==1600*doc['frames'],
            'Invalid sample clock')
    cues=doc['cues']
    if not a.verify:
        for dst in [OUT,REPORT]+([BED] if a.source else []):
            require(a.replace or not dst.exists(), f'{dst.name} already exists. Use --verify or --replace.')
    with tempfile.TemporaryDirectory() as tmp:
        loc=Path(tmp)
        music=BED
        if a.source:
            music=loc/BED.name
            extract(original(a.source,loc),n,music)
        require(probe(music)['codec_name']=='flac','Expected FLAC excerpt')
        raw=pcm(music)
        require(len(raw)==n,'Music duration mismatch, extract a new excerpt')
        pcm_sha=sha256(raw.tobytes()).hexdigest()
        source=raw.astype(np.float64)/32768.
        y=voice(VOICE,n)
        g,keys=gain_curve(source,cues)
        bed=source*envelope(g)[:,None]
        mix=loc/OUT.name
        save24(mix,y[:,None]+bed)
        result=dict(dialogue_sha256=digest(VOICE),timing_sha256=digest(TIMING),mix_sha256=digest(mix),
            sample_rate=SR,frames=doc['frames'],samples=n,
            music=dict(source='workshop-underscore.mp3',source_sha256=SCORE_SHA,
                       first_sample=FIRST,last_sample_exclusive=FIRST+n,
                       excerpt=BED.name,excerpt_sha256=digest(music),pcm_s16le_sha256=pcm_sha,
                       playback_rate=1,fade_seconds=[.28,.68],
                       automation='Cosine between sample and gain dB pairs, then cosine amplitude fades',
                       gain_db=keys),
            **check_levels(mix),**report_mix(y,bed,cues))
        if a.verify:
            saved=json.loads(REPORT.read_text())
            for k in ['dialogue_sha256','timing_sha256','mix_sha256','frames','samples','music']:
                require(result[k]==saved[k],'Mix record differs at '+k)
            require(digest(OUT)==digest(mix),'Rebuild does not match master')
        encoded=check_movie(a.film,y,bed,cues) if a.film else None
        if not a.verify:
            if a.source:
                BED.write_bytes(music.read_bytes())
            OUT.write_bytes(mix.read_bytes())
            REPORT.write_text(json.dumps(result,indent=1)+'\n')
        brief={k:v for k,v in result.items() if k!='music'}
        if encoded:
            brief['encoded']=encoded
        print(json.dumps(brief,indent=1))


if __name__=='__main__':
    main()
