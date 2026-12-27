"""Create the optional 7 R6 + 8 R5 continuity review using the two private releases.

Each source edit stays untouched. The music follows Unit 7's shorter clock.
Start at the directory containing seven/. See Pair-67.md for the filenames.
"""
import argparse, hashlib, importlib.util, json, os, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bridge67 import N7, RATE, SPF
N8 = 3294
CUT = N7 * SPF
OVERLAP = RATE * 2
STOCK = '47257f49b3a52ed02a24d21d9c08a3c82fe1c8c2babb259e9972a3cb393d966f'


def need(value, why):
    if not value:
        raise ValueError(why)


def sha(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(f):
    return json.loads(f.read_text())


def helper(path, key):
    """Use the verified review's audio and packet checks, without modifying its files."""
    need(sha(path)==key, 'Wrong Unit 8 helper '+path.name)
    spec=importlib.util.spec_from_file_location(path.stem, path)
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def sources(seven, eight):
    pins=read(ROOT/'pins67.json')
    for path in ('audio-work/Unit-07.wav','audio-work/Unit-07-voice.wav',
                 'audio-work/music07.flac','audio-work/speech.json','assembly/continuation78.flac'):
        need(sha(seven/path)==pins['seven'][path], 'Recheck Unit 7 input '+path)
    need((pins['unit7_revision'],pins['unit6_revision'])==('R6','R8'), 'Wrong revision')
    a=eight/'filmwork/audio'
    mix=helper(a/'mix08.py','8c4f4e308f537e1ddfcaa888a55c96b93ffd4a8dd8023db45da6c521a96e747c')
    pair=helper(eight/'pair08.py','6acebdebda8e0b7ac5cadacb7ab24fdfb90673202076a86fc719bc4965e847ae')
    need(sha(mix.REPORT)=='f3fab4fce5e3be6b10b1288320d4f017448f9d82fabda50c77698d49a006befa',
         'Wrong Unit 8 release')
    r=read(mix.REPORT)
    need(r['frames']==N8 and pair.N8==N8, 'Unexpected Unit 8 picture clock')
    for path,digest in [(mix.VOICE,r['dialogue_sha256']),(mix.BED,r['music']['excerpt_sha256']),
                         (mix.TIMING,r['timing_sha256']),(mix.OUT,r['mix_sha256'])]:
        need(sha(path)==digest, 'Wrong Unit 8 input '+path.name)
    # The source 8 helper's seek and AAC checks use these two clock values.
    # All its functions are loaded into a private in-memory module.
    pair.N7, pair.JOIN = N7, CUT
    return mix,pair


def join_audio(seven, mix, output):
    audio=seven/'audio-work'
    spec=read(audio/'speech.json')['music']
    need(spec['source_sha256']==mix.SCORE_SHA and spec['fade_out']==1.21, 'Unexpected score or fade')
    first8=spec['source_first_sample']+CUT
    shift=mix.FIRST-first8
    need(spec['used_last_sample_exclusive']==first8 and shift>0, 'Review clock changed')
    seven_raw=mix.pcm(audio/spec['path'])
    extra=mix.pcm(ROOT/'continuation78.flac')
    original=mix.pcm(mix.BED)
    need(len(extra)==shift+OVERLAP and len(seven_raw)==CUT+OVERLAP, 'Incorrect score length')
    # Two exact matches ensure there is neither a missing sample nor a repeated note.
    need(np.array_equal(seven_raw[CUT:],extra[:OVERLAP]),'Incorrect outgoing overlap')
    need(np.array_equal(extra[shift:],original[:OVERLAP]),'Incorrect incoming overlap')
    h=hashlib.sha256(seven_raw[:CUT].tobytes())
    h.update(extra.tobytes())
    need(h.hexdigest()==STOCK, 'The passage differs from the supplied R5 master')
    raw=np.concatenate((extra[:shift],original[:N8*SPF-shift])).astype(np.float64)/32768.
    need(len(raw)==N8*SPF, 'Short music')
    del original,extra
    vpath=audio/'Unit-07.wav'
    start=mix.pcm(vpath).astype(np.float64)/32768.
    end_voice=mix.pcm(audio/'Unit-07-voice.wav')
    need(len(start)==len(end_voice)==CUT, 'Unit 7 stem clock')
    fade=round(spec['fade_out']*RATE)
    tail=np.flatnonzero(np.any(end_voice[-fade:]!=0,axis=1))
    protect=int(tail[-1])+1+RATE//100 if tail.size else 0
    need(protect<RATE//5,'Unexpected overlap of speech and music transition')
    del end_voice
    # Use the original cue gain algorithm with the adjusted stock passage.
    timing=read(mix.TIMING)
    g,_=mix.gain_curve(raw,timing['cues'])
    g8=mix.envelope(g)
    ramp=round(.28*RATE)
    g8[:ramp]=g[:ramp]
    dialogue=mix.voice(mix.VOICE,len(g8))
    raw*=g8[:,None]
    del g8
    end=raw+dialogue[:,None]
    # Restore the end of the score after the final syllable, then approach
    # the gain of the first sample in Unit 8 smoothly, at the original speed.
    t=(CUT-fade)/RATE
    controls=spec['gain_trim_db_by_time']
    (t0,a),(t1,b)=next((i,j) for i,j in zip(controls,controls[1:]) if i[0]<=t<=j[0])
    d7=spec['gain_db']+a+(b-a)*mix.blend((t-t0)/(t1-t0))
    d8=mix.db(g[0])
    db=d7+(d8-d7)*mix.blend(np.linspace(0,1,fade))
    restored=seven_raw[CUT-fade:CUT].astype(np.float64)/32768.*10.**(db[:,None]/20.)
    u=mix.blend((np.arange(fade)-protect)/(.15*RATE))
    start[-fade:]+=u[:,None]*(restored-start[-fade:])
    del seven_raw,g
    need(max(abs(start[-1]-end[0]))<.01, 'Sudden amplitude change at the cut')
    around=np.concatenate((start[-RATE:],end[:RATE]))
    floors=[round(mix.energy(around[i:i+RATE//4]),3) for i in range(0,2*RATE,RATE//4)]
    need(min(floors)>-55,'Inspect the score through the cut')
    # Write the reference only in a scratch folder. A failed check leaves no published file.
    mix.save24(output,np.concatenate((start,end)))
    out=mix.pcm(output,'f32le')
    prefix=CUT-fade+protect
    need(len(out)==CUT+N8*SPF and np.array_equal(out[:prefix],mix.pcm(vpath,'f32le')[:prefix]),
         'The end of the last Unit 7 word changed')
    # Subtract the new bed. The exact original dialogue must remain after 24-bit rounding.
    difference=[]
    for i in range(0,len(dialogue),RATE):
        actual=out[CUT+i:CUT+i+RATE]-raw[i:i+RATE]
        difference.append(float(np.max(np.abs(actual-dialogue[i:i+RATE,None]))))
    disagreement=max(difference)
    need(disagreement<=.5001/8388608, 'Unexpected Unit 8 sample change')
    flags=mix.check_levels(output)
    return dict(unit7_samples=CUT,unit8_samples=N8*SPF,total_stereo_samples=len(out),
                source_first_sample_8_in_pair=first8,source_first_sample_8_standalone=mix.FIRST,
                earlier_by_samples=shift,verified_samples_each_overlap=OVERLAP,
                preserved_unit7_prefix=prefix,protected_tail_samples=protect,
                unit8_dialogue_sha256=sha(mix.VOICE),max_unit8_s16_error=disagreement*32768,
                seam_levels_dbfs_250ms=floors,sha256=sha(output),**flags)


def assemble(seven, eight, pair, a, b, wav, movie):
    """Copy both H.264 streams and encode the new stereophonic score once."""
    check=pair.verify_audio
    inputs=[]
    for video,pcm,n in ((a,seven/'audio-work/Unit-07.wav',N7),(b,eight/'filmwork/audio/Unit-08.wav',N8)):
        pair.probe(video,n)
        inputs.append(dict(sha256=sha(video),audio=check(video,[pcm],n)))
    stage=wav.parent
    for video, name in zip((a,b),('a.mp4','b.mp4')):
        subprocess.run(pair.FF+['-n','-i',str(video),'-map','0:v:0','-c:v','copy','-movie_timescale',
            str(RATE),str(stage/name)],check=True)
    playlist=stage/'films.ffconcat'
    playlist.write_text(f'ffconcat version 1.0\nfile a.mp4\nduration {N7/30:.9f}\nfile b.mp4\n')
    temp=stage/'edit.mp4'
    subprocess.run(pair.FF+['-n','-f','concat','-safe','1','-i',str(playlist),'-i',str(wav),
        '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-ar',str(RATE),'-ac','2',
        '-b:a','320k','-movie_timescale',str(RATE),'-movflags','+faststart','-map_metadata','-1',
        '-metadata','title=Direction · Units 7 and 8',str(temp)],check=True)
    pair.probe(temp,N7+N8)
    stats=check(temp,[wav],N7+N8,joined=True)
    raw=pair.pictures(a)+pair.pictures(b)
    got=pair.pictures(temp)
    need(len(got)==N7+N8 and raw==got,'Decoded pictures differ')
    seeks=pair.seek_check(temp,got)
    os.link(temp,movie)
    return dict(movie=movie.name,sha256=sha(movie),sources=inputs,fps=30,
                frames=len(got),decoded_pictures_verified=len(got),first_unit8_frame=N7+1,
                unit8_sample_offset=CUT,seek_frames=seeks,audio_check=stats)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('seven','eight','output'):
        cli.add_argument(name,type=Path)
    cli.add_argument('--movies',nargs=2,type=Path,metavar=('UNIT7','UNIT8'))
    cli.add_argument('--report',type=Path)
    data=cli.parse_args()
    obj=data.output.resolve()
    dest=data.report or obj.with_suffix('.json')
    need(obj.suffix==('.mp4' if data.movies else '.wav') and dest.suffix=='.json','Check output extensions')
    need(not obj.exists() and not dest.exists(),'Use new movie and report names')
    mix,pair=sources(data.seven,data.eight)
    obj.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=obj.parent) as d:
        snd=Path(d)/'bridge.wav'
        evidence={'bridge':join_audio(data.seven,mix,snd)}
        if data.movies:
            evidence.update(assemble(data.seven,data.eight,pair,*data.movies,snd,obj))
        else:
            os.link(snd,obj)
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(json.dumps(evidence,indent=2)+'\n')
        print(json.dumps(evidence,indent=2))


if __name__=='__main__':
    main()
