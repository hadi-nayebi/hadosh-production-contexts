"""Build the continuous 06 / 07 score from the two private source roots.

python bridge67.py UNIT_06_ROOT UNIT_07_ROOT joined.wav --report bridge.json

Only the paired edit changes. The standalone films keep their original fades.
"""
from pathlib import Path
import argparse, hashlib, json, subprocess, wave
import numpy as np

RATE, SPF, N6 = 48000, 1600, 2346
CUT = N6 * SPF
LEAD, ATTACK, BLEND, TAIL = 60000, 36000, 12480, 23520
PIVOT = 2312225  # sample in the local music07 excerpt aligned to the picture cut
SIX_HASH = '7e9cb392148339d567b606df6e6e78519398fa54a7730192769ffb7008ffbadb'
MUSIC_HASH = json.loads(Path(__file__).with_name('pins67.json').read_text())['seven']['audio-work/music07.flac']
# Verify the whole shortened passage against the stock used for R5.
PRIOR_PREFIX_FRAMES = 5056000
PRIOR_PREFIX_HASH = 'a0d336f307a4cbd4fe8e7d05eec10c4be6bc4e7c579a2ca580c622df59fc6df5'
N7 = 3160
# Relative to the incoming cue's nominal level. The swell fills the natural pause.
GAIN = [(-1.25,-7),(-.82,-6),(-.48,-1),(0,1),(.26,2),(.49,0)]

def require(ok, why):
    if not ok:
        raise ValueError(why)

def track_hash(path,stream,codec='copy'):
    value=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1',
           '-i',str(path),'-map','0:'+stream+':0','-c',codec,'-f','hash','-hash','sha256','-'])
    return value.decode().strip().split('=')[-1]

def check_edition(picture=None,mix=None,lossless=False):
    """A same-length previous picture or take can fit every clock check."""
    if picture is not None:
        require(track_hash(picture,'v')!='5f84939b69756b7c375e035cf03e46a5c1e2b1e81ee1ab9e06f1cdfa99587750',
                'Previous Unit 7 R6 picture. Use the R7 material lesson.')
    if mix is not None:
        if lossless:
            require(track_hash(mix,'a','pcm_s16le')=='a0467b5b2e0cc24b6d2c187497131d0f4bb050885937d9cf9d3f53be33ba1fee',
                    'Use the R7 PCM mix')
        else:
            require(track_hash(mix,'a')=='e7be3d39c96be74103b01dc3d5f2aabe8901fc78c6153bb1e3a8f2bfc198871f',
                    'Use the R7 AAC mix')

def sha(buf):
    return hashlib.sha256(buf).hexdigest()

def read_media(path, samples):
    path=Path(path)
    cmd = ['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',str(path),
           '-map','0:a:0','-af',f'atrim=end_sample={samples}','-ac','2',
           '-ar',str(RATE),'-f','s16le','-']
    data = subprocess.check_output(cmd)
    require(len(data)==samples*4, f'Short recording in {path.name}')
    return np.frombuffer(data,'<i2').reshape(samples,2)

def ramp(n):
    return .5-.5*np.cos(np.linspace(0,np.pi,n))

def rms_db(x):
    amp = np.sqrt(np.mean(np.square(np.asarray(x,dtype=np.float64)))) / 32768.
    return round(float(20*np.log10(max(amp,1e-10))),3)

def inspect_seam(region):
    """Use the actual stereo waveform, with exactly LEAD samples before the cut."""
    require(region.shape==(LEAD+TAIL,2), 'Wrong bridge interval')
    x=region.astype(np.float64)
    pre=rms_db(x[LEAD-4800:LEAD])
    post=rms_db(x[LEAD:LEAD+4800])
    # Check both channels, plus the mono fold for phones. Listen to the same window.
    def floor(signal):
        return min(rms_db(signal[i:i+2400]) for i in range(0,len(x)-2399,240))
    quiet=min(floor(x[:,0]),floor(x[:,1]))
    mono=floor(np.mean(x,axis=1))
    jump=int(np.max(abs(x[LEAD]-x[LEAD-1])))
    local=np.diff(x[LEAD-2400:LEAD+2400],axis=0)
    limit=max(24,round(np.percentile(abs(local),99.5)*1.25))
    require(min(pre,post)>-55 and abs(pre-post)<2, 'Score drops at the cut')
    require(min(quiet,mono)>-63, 'Score fades away inside the bridge')
    require(jump<=min(125,limit), 'Seam transient')
    return dict(last_100ms_dbfs=pre,first_100ms_dbfs=post,min_50ms_channel_dbfs=quiet,
                min_50ms_mono_dbfs=mono,max_jump_at_cut_s16=jump)

def raw_sound(six,seven,n7,report=None):
    """Return interleaved s16le stereo samples for both the film and Blender."""
    a=Path(six)/'audio-work'/'Unit-06.m4a'
    folder=Path(seven)/'audio-work'
    b=folder/'Unit-07.wav'
    pins=json.loads(Path(__file__).with_name('pins67.json').read_text())
    require(n7==N7 and pins['unit7_revision']=='R7' and pins['unit6_revision']=='R8',
            'Check the paired revision and Unit 7 clock')
    for name in ('Unit-07.wav','speech.json','music07.flac'):
        require(sha((folder/name).read_bytes())==pins['seven']['audio-work/'+name],
                f'Expected the R7 input {name}')
    cfg=json.loads((folder/'speech.json').read_text())
    music=cfg['music']
    score=folder/music['path']
    require(sha(a.read_bytes())==SIX_HASH,'Check Unit 6 source or edit points')
    require(sha(score.read_bytes())==music['sha256']==MUSIC_HASH,'Score changed')
    require(cfg['preroll']>=TAIL/RATE and round(RATE*music['fade_in'])==TAIL,
            'Recheck the Unit 7 voice onset and score fade')
    with wave.open(str(b),'rb') as source:
        require((source.getnchannels(),source.getsampwidth(),source.getframerate(),
                 source.getnframes())==(2,2,RATE,n7*SPF),'Unit 7 clock or audio format changed')
        tail=source.readframes(n7*SPF)
    lead=read_media(a,CUT)
    before=lead[-LEAD:].astype(np.float64)
    require(rms_db(before)<-44 and np.max(abs(before))<900,'Recheck outgoing dialogue')
    after=np.frombuffer(tail,'<i2',count=2*TAIL).reshape(-1,2)
    bed=read_media(score,N7*SPF)
    require(sha(bed[:PRIOR_PREFIX_FRAMES].tobytes())==PRIOR_PREFIX_HASH,
            'Opening passage no longer matches the original music excerpt')
    amount=10**(float(music['gain_db'])/20)
    opening=bed[:TAIL]*amount
    require(np.max(abs(after-opening*ramp(TAIL)[:,None]))<=1.5,
            'The incoming pre-roll must contain only the faded original score')
    # Keep the outgoing sustain and add the matched chord, at native timing.
    # The sustain crosses the picture cut. Crossfade at the same sample on
    # both channels to the original incoming bed before the first word.
    envelope=np.arange(-LEAD,TAIL,dtype=np.float64)/RATE
    db=np.full_like(envelope,GAIN[0][1],dtype=np.float64)
    for (t0,g0),(t1,g1) in zip(GAIN,GAIN[1:]):
        db+=.5*(g1-g0)*(1-np.cos(np.pi*np.clip((envelope-t0)/(t1-t0),0,1)))
    weight=np.ones(LEAD+TAIL)
    weight[:ATTACK]=ramp(ATTACK)
    weight[LEAD:LEAD+BLEND]=1-ramp(BLEND)
    weight[LEAD+BLEND:]=0
    bridge=bed[PIVOT-LEAD:PIVOT+TAIL]*(weight*amount)[:,None]
    bridge[LEAD:]+=opening*(1-weight[LEAD:])[:,None]
    bridge*=10**(db[:,None]/20)
    bridge[:LEAD]+=before
    require(np.max(abs(bridge))<32767,'Bridge overload')
    patch=np.rint(bridge).astype('<i2')
    patch[-1]=after[-1]
    patch[0]=lead[-LEAD]
    metrics=inspect_seam(patch)
    fixed=lead[:-LEAD].tobytes()+patch.tobytes()+tail[4*TAIL:]
    require(len(fixed)==4*(N6+n7)*SPF,'Clock error')
    require(fixed[:4*(CUT-LEAD)]==lead[:-LEAD].tobytes() and
            fixed[4*(CUT+TAIL):]==tail[4*TAIL:], 'Edit exceeded the inter-word window')
    if report is not None:
        report.update(unit6_sha256=SIX_HASH,unit7_sha256=sha(b.read_bytes()),
            music_sha256=MUSIC_HASH,stereo_rate=RATE,frames=N6+n7,sample_frames=len(fixed)//4,
            music_prefix_samples=PRIOR_PREFIX_FRAMES,music_prefix_s16_sha256=PRIOR_PREFIX_HASH,
            pcm_sha256=sha(fixed),original=dict(last_100ms_dbfs=rms_db(before[-4800:]),
            first_100ms_dbfs=rms_db(after[:4800])),continuous=metrics,
            cut_sample=CUT,modified_window=[CUT-LEAD,CUT+TAIL],
            original_prefix_and_suffix_exact=True,
            music_sample_at_cut=PIVOT,matched_sustain_corr=round(float(np.corrcoef(
            bed[PIVOT:PIVOT+BLEND].ravel(), bed[:BLEND].ravel())[0,1]),4))
    return fixed

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('six','seven','output'):
        cli.add_argument(key,type=Path)
    cli.add_argument('--report',type=Path)
    args=cli.parse_args()
    for dest in (args.output,args.report):
        if dest:
            require(not any(dest.resolve().is_relative_to(folder.resolve())
                            for folder in (args.six,args.seven)), 'Write outputs outside the source roots')
    require(args.output.suffix=='.wav' and not args.output.exists(),'Choose a new WAV path')
    if args.report:
        require(args.report.suffix=='.json' and not args.report.exists(),'Choose a new JSON path')
    proof={}
    with wave.open(str(args.seven/'audio-work'/'Unit-07.wav'),'rb') as wav:
        n=wav.getnframes()//SPF
    raw=raw_sound(args.six,args.seven,n,proof)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(args.output),'wb') as out:
        out.setparams((2,2,RATE,0,'NONE','not compressed'))
        out.writeframes(raw)
    proof['wav_sha256']=sha(args.output.read_bytes())
    text=json.dumps(proof,indent=2)+'\n'
    if args.report:
        args.report.write_text(text)
    print(text,end='')

if __name__=='__main__':
    main()
