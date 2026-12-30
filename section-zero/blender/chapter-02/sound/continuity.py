"""Check the music clock directly against the recording. Run on the unedited revision."""
import json, re, subprocess as sp, wave
import numpy as np
from mix import HERE, clock, cues, read, read_pcm, require, verify_media, wav_hash

RATE=48000
N=clock()[2]
OFFSET=3534662


def fit(a,b):
    x,y=a.ravel().astype('f8'),b.ravel().astype('f8')
    power=float(np.sum(x*x))
    dot=float(np.sum(x*y))
    require(power>0 and float(np.sum(y*y))>0,'Music or dialogue dropout')
    return dict(coherence=round(dot/(power*float(np.sum(y*y)))**.5,6),
                gain=round(dot/power,7))


def loudness(path):
    cmd=['ffmpeg','-hide_banner','-nostdin','-threads','1','-i',str(path),
         '-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    s=sp.run(cmd,check=True,capture_output=True,text=True).stderr.split('Summary:')[-1]
    return dict(integrated_lufs=float(re.search(r'I:\s+(-?[.\d]+)',s)[1]),
                true_peak_dbtp=float(re.search(r'Peak:\s+(-?[.\d]+)',s)[1]),
                range_lu=float(re.search(r'LRA:\s+([.\d]+)',s)[1]))


def run():
    m=read('stems.json')
    require(m['continuous_source_samples']==[OFFSET,OFFSET+N] and
            m['media'][m['recording']]==m['prior_edits']['original_score_sha256'],'Score origin')
    require(not read('gain.json') and wav_hash(HERE/'Chapter2.wav')==m['pcm_sha256'],'Run on baseline')
    old=read_pcm(verify_media('media/Approved.flac'),0,N)
    music=read_pcm(verify_media('media/Bed.flac'),0,N)
    voice=read_pcm(verify_media('media/Narration.flac'),0,N,channels=1)
    with wave.open(str(HERE/'Chapter2.wav'),'rb') as w:
        for i in range(0,N,RATE):
            block=music[i:i+RATE].astype('i4')+voice[i:i+RATE]
            template=np.frombuffer(w.readframes(RATE),'<i2').reshape(-1,2)
            require(np.array_equal(block,template),'Stem sum differs from master')
    oldmid=old.mean(axis=1,dtype='f')
    spoken=[]
    for r in cues():
        a,b=r['start_sample'],r['stop_sample']
        if r['kind']=='speech':
            spoken.append(dict(event=r['event'],**fit(oldmid[a:b],voice[a:b])))
    minimum=min(spoken,key=lambda row:row['coherence'])
    require(minimum['coherence']>.96 and len(spoken)==95,'Narration changed or missing')
    del oldmid
    oldside=np.subtract(old[:,0],old[:,1],dtype='f')
    del old
    ref=read_pcm(verify_media(m['recording']),2849862,OFFSET+N,'f32le')
    def basis(a,b,offset=OFFSET):
        k=offset-2849862
        return ref[a+k:b+k]*32768.
    n=12000
    fits=[]
    for a in range(0,N,n):
        b=min(a+n,N)
        # Chapter One's outgoing tail, plus one reverb return in the original score release.
        if a<117600 or (a<9072000 and b>8640000):continue
        fits.append(dict(first=a,**fit(basis(a,b),music[a:b])))
    worst=min(fits,key=lambda row:row['coherence'])
    require(worst['coherence']>.998,'Bed phase drifted against source')
    step=max(abs(20*np.log10(y['gain']/x['gain'])) for x,y in zip(fits,fits[1:])
             if y['first']-x['first']==n)
    require(step<1.,'Abrupt soundtrack gain step')
    def prior(a,b,offset):
        w=basis(a,b,offset)
        return fit(w[:,0]-w[:,1],oldside[a:b])
    shifts=[]
    for sec,offset in [(6,2849862),(10,2977862),(83,2977862),(85,3534662)]:
        a=sec*RATE
        b=a+RATE//2
        shifts.append(dict(start_seconds=sec,old_offset=offset,old_side_estimate=prior(a,b,offset),
                           new_offset=OFFSET,new_stereo=fit(basis(a,b),music[a:b])))
    points=[]
    cuts={401520,4052616,4128000,4492800,5435520,5683200,8246400,13302400}
    for interval in m['prior_edits']['through_program_blends']:
        cuts.update([interval['start'],interval['stop']])
    for pos in sorted(cuts):
        row=dict(sample=pos,seconds=round(pos/RATE,5))
        for part,a,b in [('before',pos-9600,pos),('after',pos,pos+9600)]:
            row[part]=dict(prior_side_at_new_offset=prior(a,b,OFFSET),new_stereo=fit(basis(a,b),music[a:b]))
            require(row[part]['new_stereo']['coherence']>.998,'Music discontinuity')
        points.append(row)
    del oldside,ref
    aac=read_pcm(HERE/'media/Listening.m4a',0,N)
    for row in points:
        i=row['sample']
        u=music[i-12000:i+12000].astype('f')
        p=aac[i-12000:i+12000].astype('f')
        row['decoded_aac_side']=fit(u[:,0]-u[:,1],p[:,0]-p[:,1])
        require(row['decoded_aac_side']['coherence']>.98,'Decoded listening copy lost music at a transition')
    del aac
    quietest=0.
    for a in range(0,N,2400):
        x=music[a:a+2400].astype('f8')/32768
        quietest=min(quietest,10*np.log10(float(np.mean(x*x))))
    require(quietest>-65,'Score dropped out')
    measurements={name:loudness(HERE/name) for name in
                  ['media/Approved.flac','Chapter2.wav','media/Listening.m4a','media/Bed.flac']}
    require(all(x['true_peak_dbtp']<=-1 for x in measurements.values()),'Peak margin')
    return dict(master=m['pcm_sha256'],sample_frames=N,source=[OFFSET,OFFSET+N],stem_sum_exact=True,
                dialogue_cues=len(spoken),lowest_dialogue_correlation_to_old_centre=minimum,
                method='Unshifted stereo cosine similarity against the known recording in quarter-second windows. Excludes the opening carry and one short reverb return, both tested sample for sample by rebuild.py. Prior side-channel estimates reduce interference from centred speech and may include codec artefacts.',
                quarter_second_windows=len(fits),worst=worst,max_adjacent_gain_change_db=round(float(step),4),
                quietest_50ms_dbfs=round(float(quietest),3),loudness=measurements,
                old_and_new_source_alignment=shifts,inspected_200ms_sides=points)


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
