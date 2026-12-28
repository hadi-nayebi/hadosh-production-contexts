"""Rebuild the uninterrupted Unit 7 R7 and Unit 8 R6 review from the private kits.

Use the original Unit 8 R6 source ZIP or its extracted folder. Only the needed
members enter a temporary directory. The two distributed editions stay intact.
"""
from contextlib import contextmanager
from pathlib import Path
import argparse, hashlib, importlib.util, json, os, shutil, subprocess, sys
import tempfile, wave, zipfile
import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bridge67 import N7, RATE, SPF, check_edition

N8=3294
CUT=N7*SPF
SIZE=CUT+N8*SPF
# Reference from the independent Unit 8 R6 review, before the six material pickups.
PREVIOUS='d1d9df3ff2084cf27830c0c21ad95f016c033ac878b12685dc71d28e30db0012'
MOVIE8='d50b64560e77d0dc8806b3f8edb09326501a9ff2890eb8469aa57a4b11f8f432'
HASHES={
 'filmwork/audio/Dialogue.wav':'7e54c496d80751f21e4c184549d92466c1e24a6dc58eddef03bc2b1c69403cce',
 'filmwork/audio/Unit-08.wav':'325d5c82541d0e7de15c603c310839c481f50aea8afa6d634aa37f77495a9db6',
 'filmwork/audio/mix08.json':'a660f48dde3dfd911c2b0356603794552190672e4e67862360393fc6707fd152',
 'filmwork/audio/mix08.py':'f800895f0ac2bf1bba4498586a36a07aa9a4fc906557ea7164de4164047cf8c8',
 'filmwork/audio/music08.flac':'1b1baea4e6d73c764441c64d933457cf6d02feb023410924bba9268f03c7b2f7',
 'filmwork/unit8-build/spec/B079.json':'6653d704dc7d4e84227e39c435103d688996ba873f0af8b0a5e42463f4722145',
 'filmwork/unit8-build/spec/entrance.json':'b36505dce3f925948dc5531f1a059300b6bcbcd61d6305a986fe10621df8fb24',
 'pair08.py':'4e9f4bf39714712bdd588fce714d430b1d223600fe7b19b62a3116c0930132c9',
}

def need(x,why):
    if not x:raise ValueError(why)

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read(p):
    return json.loads(p.read_text())

@contextmanager
def kit(path, pictures_only=False):
    """Stage an explicit allowlist and check the helper bytes before importing."""
    with tempfile.TemporaryDirectory(prefix='direction78-') as tmp:
        root=Path(tmp)
        members=[k for k in HASHES if k.startswith('filmwork/unit8-build/')==pictures_only]
        def receive(k,src):
            target=root/k
            target.parent.mkdir(parents=True,exist_ok=True)
            with src, target.open('xb') as dest:shutil.copyfileobj(src,dest)
            need(sha(target)==HASHES[k],'Wrong Unit 8 R6 source '+k)
        if path.is_dir():
            for k in members:receive(k,(path/k).open('rb'))
        else:
            with zipfile.ZipFile(path) as z:
                for k in members:
                    entry='Direction-Unit-08-R6-Blender/'+k
                    need(z.namelist().count(entry)==1 and z.getinfo(entry).file_size<=32000000,
                         'Missing, duplicate or oversized archive member '+k)
                    receive(k,z.open(entry))
        yield root

def helper(p):
    spec=importlib.util.spec_from_file_location(p.stem,p)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def sources(seven):
    pins=read(ROOT/'pins67.json')
    need((pins['unit7_revision'],pins['unit6_revision'])==('R7','R8'),'Wrong release')
    for k in ('Unit-07.wav','Unit-07-voice.wav','music07.flac','speech.json','cues07.json'):
        need(sha(seven/'audio-work'/k)==pins['seven']['audio-work/'+k],'Recheck Unit 7 input '+k)

def encode24(audio):
    need(np.max(abs(audio))<1-2**-23,'Clipped bridge')
    return np.rint(audio*8388608).astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes()

def samples24(path,a,b):
    with wave.open(str(path),'rb') as f:
        need((f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes())==(2,3,RATE,SIZE),'Joined format')
        f.setpos(a)
        h=hashlib.sha256()
        while a<b:
            n=min(b-a,RATE)
            r=f.readframes(n)
            need(len(r)==n*6,'Truncated bridge')
            h.update(r)
            a+=n
        return h.hexdigest()

def join_audio(seven,eight,out):
    """Compute only the standalone fades. Copy all other samples in exact PCM blocks."""
    mix=helper(eight/'filmwork/audio/mix08.py')
    pair=helper(eight/'pair08.py')
    need((pair.N7,pair.N8,pair.JOIN)==(N7,N8,CUT),'Unit 8 clock changed')
    doc=read(mix.REPORT)
    audio=seven/'audio-work'
    m=read(audio/'speech.json')['music']
    need(m['source_sha256']==mix.SCORE_SHA and m['fade_out']==1.21 and
         m['source_first_sample']+CUT==mix.FIRST==m['used_last_sample_exclusive'],'Score clock changed')
    v7=audio/'Unit-07.wav'
    need(m['path']=='music07.flac' and sha(audio/m['path'])==m['sha256'],'Wrong score')
    fade=round(RATE*m['fade_out'])
    ramp=round(RATE*doc['music']['fade_seconds'][0])
    cut=CUT-fade
    need((pair.FIRST,pair.LAST)==(cut,CUT+ramp),'Unexpected fade lengths')
    with wave.open(str(audio/'Unit-07-voice.wav'),'rb') as f:
        need(f.getparams()[:4]==(2,2,RATE,CUT),'Dialogue format')
        f.setpos(cut)
        active=np.flatnonzero(np.any(np.frombuffer(f.readframes(fade),'<i2').reshape(-1,2),axis=1))
    protect=int(active[-1])+1+RATE//100 if active.size else 0
    need(protect==2445,'Final syllable changed')
    bed7=mix.pcm(audio/m['path'])
    bed8=mix.pcm(mix.BED)
    handle=len(bed7)-CUT
    need(handle==96000 and np.array_equal(bed7[CUT:],bed8[:handle]),'Incorrect music overlap')
    t=cut/RATE
    (t0,d0),(t1,d1)=next((a,b) for a,b in zip(m['gain_trim_db_by_time'],m['gain_trim_db_by_time'][1:]) if a[0]<=t<=b[0])
    d7=m['gain_db']+d0+(d1-d0)*mix.blend((t-t0)/(t1-t0))
    (s0,k0),(s1,k1)=doc['music']['gain_db'][:2]
    need(s0==0 and s1>ramp,'Recheck Unit 8 opening envelope')
    g=10.**((k0+(k1-k0)*mix.blend(np.arange(ramp)/s1))/20.)
    d8=mix.db(g[0])
    curve=d7+(d8-d7)*mix.blend(np.linspace(0,1,fade))
    swell=bed7[cut:CUT].astype(np.float64)/32768.*10.**(curve[:,None]/20.)
    with wave.open(str(mix.VOICE),'rb') as f:
        need(f.getparams()[:4]==(2,3,RATE,N8*SPF),'Unit 8 voice format')
        opening=pair.samples(f.readframes(ramp))
    entrance=opening+bed8[:ramp].astype(np.float64)/32768.*g[:,None]
    del bed7,bed8
    def blocks(f,w,n):
        while n:
            step=min(RATE,n)
            w.writeframesraw(pair.as24(f,step))
            n-=step
    with wave.open(str(v7),'rb') as a,wave.open(str(mix.OUT),'rb') as b,wave.open(str(out),'wb') as w:
        need(a.getparams()[:4]==(2,2,RATE,CUT) and b.getparams()[:4]==(2,3,RATE,N8*SPF),'Incorrect PCM clock')
        w.setparams((2,3,RATE,SIZE,'NONE','not compressed'))
        blocks(a,w,cut)
        previous=pair.samples(pair.as24(a,fade))
        u=mix.blend((np.arange(fade)-protect)/(.15*RATE))[:,None]
        tail=previous+u*(swell-previous)
        need(np.max(abs(tail[-1]-entrance[0]))<.01,'Possible click')
        need(np.array_equal(previous[:protect],tail[:protect]),'Last syllable changed')
        w.writeframesraw(encode24(tail))
        w.writeframesraw(encode24(entrance))
        b.setpos(ramp)
        blocks(b,w,N8*SPF-ramp)
    checked=pair.check_bridge(v7,mix.OUT,out)
    return dict(unit7_samples=CUT,unit8_samples=N8*SPF,total_stereo_samples=SIZE,
                source_first_sample_8_in_pair=mix.FIRST,source_first_sample_8_standalone=mix.FIRST,
                earlier_by_samples=0,verified_samples_each_overlap=handle,
                preserved_unit7_prefix=cut+protect,protected_tail_samples=protect,
                unit8_dialogue_sha256=sha(mix.VOICE),fade_check=checked,
                sha256=sha(out),**mix.check_levels(out))

def check_reference(wav):
    """Only the six material cues can differ from the previous lossless joined mix."""
    lo,hi=1656000,3031680
    before=samples24(wav,0,lo)
    after=samples24(wav,hi,SIZE)
    during=samples24(wav,lo,hi)
    need(before=='c78b4b88fa079c242031007375684f4f5c2597e5b7b624dfad661779dfcccc92',
         'The audio before the material passage changed')
    need(after=='36d5df0b38128607131db4a2a93c2ed2a37f4088ee8dd403f1827c0c388d831b',
         'The audio after the material passage changed')
    need(during!='cd4ef81c8272f3426095b50d4ccc2609ce81d94cf25e57cab40f218d6ea3e845',
         'Stale material passage')
    return dict(prior_mix_sha256=PREVIOUS,allowed_range_half_open=[lo,hi],
                matched_outside_sample_frames=lo+SIZE-hi,unchanged_prefix_sha256=before,
                unchanged_suffix_sha256=after,material_sha256=during)

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    for k in ('seven','eight','output'):
        cli.add_argument(k,type=Path)
    cli.add_argument('--movies',nargs=2,type=Path,metavar=('UNIT7','UNIT8'))
    cli.add_argument('--report',type=Path)
    args=cli.parse_args()
    out=args.output.resolve()
    dest=args.report or out.with_suffix('.json')
    need(out.suffix==('.mp4' if args.movies else '.wav') and dest.suffix=='.json','Check output extensions')
    need(not out.exists() and not dest.exists(),'Use new output paths')
    sources(args.seven)
    if args.movies:
        a,b=args.movies
        check_edition(a,a)
        need(sha(b)==MOVIE8,'Use the full Unit 8 R6 standalone review')
    out.parent.mkdir(parents=True,exist_ok=True)
    with kit(args.eight) as eight, tempfile.TemporaryDirectory(dir=out.parent) as temp:
        folder=Path(temp)
        sound=folder/'join.wav'
        bridge=join_audio(args.seven,eight,sound)
        bridge['comparison']=check_reference(sound)
        result={'bridge':bridge}
        product=sound
        if args.movies:
            pair=helper(eight/'pair08.py')
            product=folder/out.name
            report=pair.build(a,args.seven/'audio-work/Unit-07.wav',b,eight/'filmwork/audio/Unit-08.wav',
                              product,bridge=sound)
            need(report.pop('bridge')==bridge['fade_check'],'Different check of outgoing samples')
            need(report['frames']==report['decoded_pictures_verified']==SIZE//SPF,'Incorrect paired length')
            need(report['source_sha256'][1]==read(ROOT/'pins67.json')['seven']['audio-work/Unit-07.wav'],
                 'Unit 7 changed while assembling')
            result.update(report)
        sources(args.seven)
        dest.parent.mkdir(parents=True,exist_ok=True)
        text=json.dumps(result,indent=2)
        os.link(product,out)
        with dest.open('x') as f:f.write(text+'\n')
        print(text)

if __name__=='__main__':
    main()
