#!/usr/bin/env python3
"""Preview the final 12 seconds of Unit 9 followed by Unit 10.

Pass the original Unit 9 review filmwork/audio folder and a fresh output WAV.
Use --prior-frames 2700 for the full-length 9 and 10 pair.
Only the two standalones' adjoining score fades are replaced.
"""
import argparse, json, tempfile
from pathlib import Path
import numpy as np
from mix10 import (SR, FIRST, VOICE, TIMING, BED, OUT, REPORT, SCORE_SHA, require,
                   digest, voice, pcm, db, energy, blend, gain_curve, save24, check_levels)

def join(prior, output, frames):
    require(not output.exists() and output.suffix.lower()=='.wav', 'Specify a new WAV')
    rec=json.loads(REPORT.read_text())
    info=json.loads((prior/'mix09.json').read_text())
    for folder,r,v,mix in [(prior,info,'09','Unit-09.wav'),(OUT.parent,rec,'10',OUT.name)]:
        for name,check in [('Dialogue.wav',r['dialogue_sha256']),('timing.json',r['timing_sha256']),
                           (f'music{v}.flac',r['music']['excerpt_sha256']),(mix,r['mix_sha256'])]:
            require(digest(folder/name)==check,'Audio inputs changed at '+name)
        require(r['music']['source_sha256']==SCORE_SHA and r['music']['playback_rate']==1,'Different score')
    require(info['mix_sha256']=='12d7f90d7abdaebe98f08f156a86faa447031a8ff8a4282bada008982138f664','Require matching Unit 9 guide')
    old=info['music']
    require(old['last_sample_exclusive']==FIRST==rec['music']['first_sample'],'Noncontiguous score')
    n=frames*1600
    require(SR<=n<=info['samples'],'Choose 30–2700 prior frames')
    lead=pcm(prior/'Unit-09.wav','f32le')[-n:].astype(np.float32)
    tail=pcm(OUT,'f32le').astype(np.float32)
    a=round(SR*old['fade_seconds'][1])
    b=round(SR*rec['music']['fade_seconds'][0])
    require(not np.any(pcm(prior/'Dialogue.wav','f32le')[-a:]),'Protected Unit 9 speech in bridge')
    require(not np.any(pcm(VOICE,'f32le')[:b]),'Protected Unit 10 speech in bridge')
    # Restore the uninterrupted source under just the opposing volume fades.
    music9=pcm(prior/old['excerpt'])[-a:]
    music10=pcm(BED)
    g,_=gain_curve(music10.astype(np.float32)/32768.,json.loads(TIMING.read_text())['cues'])
    raw=np.concatenate([music9,music10[:b]])/32768.
    k=info['samples']-a
    s,t=next((l,r) for l,r in zip(old['gain_db'],old['gain_db'][1:]) if l[0]<=k<=r[0])
    level0=s[1]+(t[1]-s[1])*blend((k-s[0])/(t[0]-s[0]))
    level1=db(g[b-1])
    ride=level0+(level1-level0)*blend(np.linspace(0,1,a+b))
    clip=raw*10**(ride[:,None]/20)
    require(np.max(abs(clip[0]-lead[-a]))<2**-23,'Discontinuous starting gain')
    del g,music10
    joined=np.concatenate([lead[:-a],clip.astype(np.float32),tail[b:]])
    rms=[round(energy(joined[i:i+SR//4]),3) for i in range(n-SR,n+SR//2,SR//4)]
    require(min(rms)>-50.,'Check bridge volume')
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)/'joined.wav'
        save24(work,joined)
        result=check_levels(work)
        verify=pcm(work,'f32le')
        require(np.array_equal(verify[:n-a],lead[:-a]),'Unit 9 changed before its exit fade')
        require(np.array_equal(verify[n+b:],tail[b:]),'Unit 10 changed after its opening fade')
        output.parent.mkdir(parents=True,exist_ok=True)
        with output.open('xb') as fd, work.open('rb') as src:
            while chunk:=src.read(2**20):
                fd.write(chunk)
    result.update(first_unit10_sample=n,joined_samples=len(joined),source_at_join=FIRST,
                  prior_frames=frames,changed_range_half_open=[n-a,n+b],speech_samples_changed=0,
                  prior_gain_db=round(float(level0),4),incoming_gain_db=round(float(level1),4),
                  rms_250ms_dbfs_from_minus_1s=rms,sha256=digest(output))
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument('prior',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--prior-frames',type=int,default=360)
    a=p.parse_args()
    print(json.dumps(join(a.prior,a.output,a.prior_frames),indent=1))
