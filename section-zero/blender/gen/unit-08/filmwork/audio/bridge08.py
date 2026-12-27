#!/usr/bin/env python3
"""Make an independent 7–8 review WAV, keeping both source cuts untouched.

Run beside mix08.py (same requirements and relative Unit 8 paths).
python3 bridge08.py /path/to/unit7/audio-work /new/path/check-7-8.wav

Unit 7 R2–R4 share a 1.21 s fade. In R4 the voice ends inside it.
Keep every voiced sample intact, bridge the exposed music and remove the
standalone start fade on Unit 8. Keep the natural samples and all speech.
"""
import argparse
import json
from pathlib import Path
import tempfile
import numpy as np
from mix08 import (SR,FIRST,VOICE,TIMING,BED,OUT,REPORT,SCORE_SHA,require,digest,
                   voice,pcm,db,energy,blend,gain_curve,envelope,save24,check_levels)


def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument('prior',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    require(not a.output.exists() and a.output.suffix.lower()=='.wav', 'Specify a new output WAV')
    rec=json.loads(REPORT.read_text())
    for path,check in [(VOICE,rec['dialogue_sha256']),(TIMING,rec['timing_sha256']),
                       (BED,rec['music']['excerpt_sha256']),(OUT,rec['mix_sha256'])]:
        require(digest(path)==check, f'Unit 8 audio inputs changed at {path.name}')
    info=json.loads((a.prior/'speech.json').read_text())['music']
    oldmusic=a.prior/info['path']
    require(info['source_sha256']==SCORE_SHA and digest(oldmusic)==info['sha256'],
            'Different predecessor music')
    require(info['used_last_sample_exclusive']==FIRST and info['fade_out']==1.21,
            'Different predecessor edit or fade')
    prev=pcm(a.prior/'Unit-07.wav').astype(np.float64)/32768.
    prev_v=pcm(a.prior/'Unit-07-voice.wav')
    n=len(prev)
    fade=round(SR*info['fade_out'])
    require(n==FIRST-info['source_first_sample']==len(prev_v),'Different predecessor length')
    active=np.flatnonzero(np.any(prev_v[-fade:]!=0,axis=1))
    # Preserve even low-level word decay and the next 10 ms of original mix.
    protect=int(active[-1])+1+SR//100 if active.size else 0
    require(protect<round(.20*SR),'Voice too close to this music transition')
    music7=pcm(oldmusic)
    music8=pcm(BED)
    handle=len(music7)-n
    require(handle>0 and np.array_equal(music7[n:],music8[:handle]),
            'The Unit 7 handle is not the beginning of the Unit 8 music')
    raw=music8.astype(np.float64)/32768.
    doc=json.loads(TIMING.read_text())
    g,_=gain_curve(raw,doc['cues'])
    y=voice(VOICE,len(raw))
    env=envelope(g)
    ramp=round(.28*SR)
    env[:ramp]=g[:ramp]
    mix8=y[:,None]+raw*env[:,None]
    cut=n-fade
    # Match Unit 7's local gain immediately before its baked fade.
    t=cut/SR
    controls=info['gain_trim_db_by_time']
    (t0,d0),(t1,d1)=next((a,b) for a,b in zip(controls,controls[1:]) if a[0]<=t<=b[0])
    d7=info['gain_db']+d0+(d1-d0)*blend((t-t0)/(t1-t0))
    d8=db(g[0])
    # The natural decay falls another 16 dB before a fresh attack 0.10 s
    # ahead of the picture cut. Support the decay, release into the attack.
    t=(np.arange(fade)-fade)/SR
    peak=-12.20
    curve=d7+(peak-d7)*blend((t+1.21)/.71)+(d8-peak)*blend((t+.40)/.31)
    start=music7[cut:n].astype(np.float64)/32768.*10.**(curve[:,None]/20.)
    if protect:
        # Restore the score after the last word with a 150 ms cosine blend.
        progress=blend((np.arange(fade)-protect)/(.15*SR))[:,None]
        start=prev[cut:]+progress*(start-prev[cut:])
    require(np.max(np.abs(prev[cut]-start[0]))<1/32768., 'Mismatched starting gain')
    prev[cut:]=start
    joined=np.concatenate((prev,mix8),axis=0)
    def windows(samples):
        return [round(energy(samples[j:j+SR//4]),3) for j in range(n-SR,n+SR//4,SR//4)]
    rms=windows(joined)
    require(min(rms)>-50., 'Check the join level')
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)/'joined.wav'
        save24(work,joined)
        result=check_levels(work)
        original=pcm(OUT,'f32le')
        verify=pcm(work,'f32le')
        require(np.array_equal(verify[:cut+protect],pcm(a.prior/'Unit-07.wav','f32le')[:cut+protect]),
                'Premature Unit 7 change')
        require(np.array_equal(verify[n+ramp:],original[ramp:]), 'Unit 8 edit beyond the standalone fade')
        a.output.parent.mkdir(parents=True,exist_ok=True)
        with a.output.open('xb') as out,work.open('rb') as wav:
            while b:=wav.read(2**20):
                out.write(b)
    result.update(first_unit8_sample=n,joined_samples=len(joined),verified_handle=handle,
                  protected_in_fade=protect,changed_range_half_open=[cut+protect,n+ramp],prior_end_gain_db=round(float(d7),4),
                  incoming_gain_db=round(float(d8),4),rms_250ms_dbfs_from_minus_1s=rms,
                  sha256=digest(a.output))
    print(json.dumps(result,indent=1))


if __name__=='__main__':
    main()
