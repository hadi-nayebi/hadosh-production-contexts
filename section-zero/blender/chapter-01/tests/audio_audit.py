"""Read-only Chapter 1 audio audit. Run from the chapter folder with Python 3.11+,
NumPy, FFmpeg and Blender 4.3.2.

    python3 tests/audio_audit.py --blender --json /tmp/chapter-audio.json
    python3 tests/audio_audit.py --blender --movie out/Chapter-1.mp4 --require-movie

Without --movie the generated delivery is checked when present. Optional
--reference-movie and --replay specify separate files. Analysis reads PCM in
memory. The Blender probe creates temporary short WAVs, never saves a scene,
and checks the requested sample interval independently from any encoder tail.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
SR, SPF, LENGTH = 48000, 1600, 16240000
UNITS = (1356, 2748, 4084, 1962)
CUTS = (1356, 4104, 8188)
# Independent R5 handoff and editable archive checksums, not candidate metadata.
LOCK = {
    'flac_file':'e2453fcbc0baae922ee54f3f36927036caa5b9694b0c3ca0ef498f8f5f1c98fb',
    'aac_file':'f1fc924ba7b6da9e30bb3526b02442e1a4ffae23ad2ce6dd88d821b11d17d9d1',
    'payload':'5729dde538d6e7ccd913ffbdaec4a8a8ea8b8c59a755c4ecc7170df9953fdff9',
    'packet_timing':'5ddaa48cb6f1963b50c72cf10a8e62deea7b7b7b2e64bdb834ce6e386ca3b7a6',
    'decoded_s32le':'95aa1197130506faa3d652d7749810bf374e40f02b360adfaa9784f1c2c877df',
}


def require(ok, text):
    if not ok:
        raise ValueError(text)


def load(path):
    return json.loads(path.read_bytes())


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def blender_windows(target):
    """Collect the actual mix from linked scenes. Master playback should not sum nested tracks."""
    import bpy
    sc = bpy.context.scene
    cuts = [0, *CUTS]
    data = {'blender':bpy.app.version_string, 'strips':[], 'windows':[]}
    linked = sorted((s for s in sc.sequence_editor.sequences_all if s.type == 'SCENE'),
                    key=lambda s:s.frame_final_start)
    require(len(linked) == 4, 'Expected four camera strips')
    for s, start, duration in zip(linked, cuts, UNITS):
        require(s.scene_input == 'CAMERA' and not s.mute and
                s.frame_final_start == start+1 and s.frame_final_duration == duration,
                'Invalid camera context')
    for idx, scene in enumerate([sc] + [s.scene for s in linked]):
        offset = 0 if not idx else cuts[idx-1]
        total = sum(UNITS) if not idx else UNITS[idx-1]
        sound, = [s for s in scene.sequence_editor.sequences_all if s.type == 'SOUND']
        actual = Path(bpy.path.abspath(sound.sound.filepath, library=sound.sound.library)).resolve()
        require(sha(actual) == LOCK['flac_file'], 'Wrong linked FLAC')
        require(not sound.mute and sound.volume == scene.audio_volume == 1 and sound.pan == 0
                and scene.use_audio and scene.render.fps / scene.render.fps_base == 30,
                'Mix gain, panning, clock or mute differs')
        require((sound.frame_start, sound.frame_offset_start, sound.frame_final_start,
                 sound.frame_final_duration) == (1-offset, offset, 1, total),
                'Misaligned mixed track')
        data['strips'].append(dict(unit=idx, offset=offset, frames=total, gain=sound.volume))
    # One second centred at each join, with first and last seconds of each local track.
    for idx, scene in enumerate([sc] + [s.scene for s in linked]):
        offset = 0 if not idx else cuts[idx-1]
        total = sum(UNITS) if not idx else UNITS[idx-1]
        starts = [1, total-29] if idx else [1, 1342, 4089, 4090, 4091, 8174, total-29]
        for start in starts:
            path = target/f'{idx}-{start}.wav'
            with bpy.context.temp_override(scene=scene):
                scene.frame_start = start
                scene.frame_end = start+29
                ok = bpy.ops.sound.mixdown(filepath=str(path), container='WAV', codec='PCM',
                         format='F32', channels='STEREO', mixrate=SR, accuracy=1600)
                require(ok == {'FINISHED'}, 'Blender mixdown failed')
            data['windows'].append(dict(unit=idx, joined_start=offset+start, file=path.name))
    (target/'audio.json').write_text(json.dumps(data))


def call(*args):
    return subprocess.check_output([str(x) for x in args], stdin=subprocess.DEVNULL)


def ff(path, *args):
    return call('ffmpeg', '-v', 'error', '-nostdin', '-xerror', '-threads', '1',
                '-i', path, '-map', '0:a:0', *args, '-')


def pcm(path):
    return np.frombuffer(ff(path, '-f', 'f32le'), dtype='<f4').reshape((-1,2))


def level(value):
    return round(20*math.log10(max(1e-12, float(value))), 3)


def rms(x):
    return math.sqrt(float(np.mean(x*x, dtype=np.float64)))


def compare(x, y):
    require(len(x) == len(y), 'PCM size mismatch')
    cross = np.mean(x*y, dtype=np.float64)
    power = np.mean(x*x, dtype=np.float64)
    gain = cross/power
    corr = cross/math.sqrt(power*np.mean(y*y, dtype=np.float64))
    return dict(gain=round(float(gain), 8), correlation=round(float(corr), 9),
                max_abs_error=float(np.max(np.abs(y-x))), rms_error_dbfs=level(rms(y-x)))


def blender_audit(root, flac, tmp):
    with tempfile.TemporaryDirectory(dir=tmp) as work:
        folder = Path(work)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        run = subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','-t','2',
                              root/'Chapter-1.blend','--python-exit-code','1','-P',Path(__file__).resolve(),
                              '--','blender-audio',folder], env=env, capture_output=True, text=True)
        if run.returncode:
            raise RuntimeError((run.stdout + run.stderr)[-1400:])
        result = load(folder/'audio.json')
        for w in result['windows']:
            start = (w['joined_start']-1)*SPF
            test = pcm(folder/w.pop('file'))
            require(len(test)>=SR, 'Truncated mixdown')
            x = test[:SR]
            lag = min([d for d in range(-8, 9) if 0 <= start+d <= LENGTH-SR],
                      key=lambda d:rms(flac[start+d:start+d+SR]-x))
            w.update(extra_samples=len(test)-SR, matching_source_offset_samples=lag,
                     exact_at_best_offset=bool(np.array_equal(x, flac[start+lag:start+lag+SR])),
                     **compare(flac[start:start+SR], x))
        return result


if __name__ == '__main__' and '--' in sys.argv and 'blender-audio' in sys.argv:
    blender_windows(Path(sys.argv[-1]))


def stream(path, codec):
    record, = json.loads(call('ffprobe','-v','error','-select_streams','a',
        '-show_entries','stream=codec_name,sample_rate,channel_layout,channels,time_base,start_pts,duration_ts,nb_frames',
        '-of','json',path))['streams']
    expected = dict(codec_name=codec, sample_rate='48000', channel_layout='stereo', channels=2,
                    time_base='1/48000', start_pts=0, duration_ts=LENGTH)
    require(all(record.get(k)==v for k,v in expected.items()), f'Audio format or timing changed in {path.name}')
    return record


def delivery(path):
    data = stream(path, 'aac')
    clock = call('ffprobe','-v','error','-select_streams','a:0','-show_entries',
                 'packet=pts,dts,duration,size','-of','csv=p=0',path)
    def packet_hash(*args):
        return ff(path, *args, '-f', 'hash', '-hash', 'sha256').decode().strip().split('=')[-1]
    evidence = dict(payload=packet_hash('-c:a','copy'), packet_timing=hashlib.sha256(clock).hexdigest(),
                    decoded_s32le=packet_hash('-c:a','pcm_s32le'))
    return dict(name=path.name, stream=data, **evidence, exact=all(v==LOCK[k] for k,v in evidence.items()))


def loudness(path):
    result = subprocess.run(['ffmpeg','-hide_banner','-nostats','-nostdin','-xerror','-threads','1',
                '-filter_threads','1','-i',path,'-map','0:a:0','-af',
                f'atrim=end_sample={LENGTH},ebur128=peak=true','-f','null','-'],
                stderr=subprocess.PIPE, text=True, check=True)
    log, end = result.stderr.rsplit('Summary:', 1)
    def field(name):
        return float(re.search(r'\b'+name+r':\s*(-?[\d.]+)', end).group(1))
    short = [(float(t),float(s)) for t,s in re.findall(r't:\s*([\d.]+).*?S:\s*(-?[\d.]+)', log) if float(t)>=3]
    t, v = max(short, key=lambda z:z[1])
    return dict(integrated_lufs=field('I'), loudness_range_lu=field('LRA'),
                true_peak_dbtp=field('Peak'), loudest_3s_end=round(t,2), loudest_3s_lufs=v)


def runs(condition, scale):
    edges = np.flatnonzero(np.diff(np.r_[False,condition,False])).reshape((-1,2))
    return [dict(start_s=round(int(a)*scale,5), end_s=round(int(b)*scale,5),
                 duration_ms=round((int(b)-int(a))*scale*1000,3))
            for a,b in sorted(edges,key=lambda row: row[0]-row[1])[:10]]


def scan(x):
    # Analyze full 10 ms RMS blocks. Flat repeated samples indicate
    # a possible digital stall. A transient above its neighbors can also be a sound effect.
    block = SR//100
    n = len(x)//block
    level10 = np.sqrt(np.mean(x[:n*block].reshape(n,-1)**2, axis=1))
    zero_runs = runs(np.all(x==0,axis=1),1/SR)
    repeated = runs(np.all(x[1:]==x[:-1],axis=1),1/SR)
    steep = []
    for i in range(0,len(x),SR*10):
        change = np.abs(np.diff(x[i:i+SR*10+2], n=2, axis=0)).max(axis=1)
        # Exclude the candidate itself, including its neighbouring differences.
        # Otherwise a single impulse pollutes its own local percentile.
        if not len(change):
            continue
        values = np.pad(change,(0,-len(change)%block)).reshape(-1,block)
        peaks = values.max(axis=1)
        for j in np.flatnonzero(peaks>.02):
            pos = j*block+int(values[j].argmax())
            if pos and change[pos-1] >= peaks[j] or pos+1<len(change) and change[pos+1]>peaks[j]:
                continue
            v = np.r_[change[max(0,pos-2*block):max(0,pos-3)], change[pos+4:pos+2*block]]
            q = max(1e-9,float(np.quantile(v,.999))) if len(v) else 1e-9
            if peaks[j] > max(.02,4*q):
                at = int(i+pos+1)
                steep.append(dict(seconds=round(at/SR,5),sample=int(at),ratio=round(float(peaks[j])/q,2)))
    return dict(sample_peak_dbfs=level(np.abs(x).max()), clipped_channel_samples=int(np.sum(np.abs(x)>=1.0)),
                near_silence_10ms_below_minus80_dbfs=runs(level10<1e-4,.01),
                digital_zero_runs_5ms=[r for r in zero_runs if r['duration_ms']>=5],
                repeated_pair_runs_5ms=[r for r in repeated if r['duration_ms']>=5],
                sharp_impulse_candidates=len(steep),
                sharpest=sorted(steep,key=lambda r:-r['ratio'])[:10])


def seam(x, pos):
    # Same mono step and local P99.9 scale as R5's checker, plus stereo channels.
    z=x[pos-4800:pos+4800]
    diff=np.abs(np.diff(z.mean(axis=1)))
    step=float(diff[4799])
    norm=float(np.quantile(np.delete(diff,4799), .999))
    levels={}
    for width in (10,100,1000,5000):
        n=width*48
        levels[str(width)]=[level(rms(x[pos-n:pos])),level(rms(x[pos:pos+n]))]
    return dict(mono_step=step, local_p999=norm, ratio=round(step/norm,4),
                lr_step=[float(a) for a in np.abs(x[pos]-x[pos-1])], rms_dbfs_before_after_ms=levels)


def energy_profile(x):
    # A centre/side check is useful for mono compatibility. It cannot isolate the score.
    mid=(x[:,0]+x[:,1])*.5
    side=(x[:,0]-x[:,1])*.5
    channel_power=rms(x)
    return dict(rms_dbfs=level(channel_power), mono_loss_db=level(rms(mid)/channel_power),
                lr_correlation=round(float(np.mean(x[:,0]*x[:,1],dtype=np.float64))/(rms(x[:,0])*rms(x[:,1])),6),
                side_dbfs=level(rms(side)), mid_dbfs=level(rms(mid)))


def levels_by_unit(x):
    result=[]
    for i,off in enumerate([0,*CUTS]):
        begin=off*SPF
        end=begin+UNITS[i]*SPF
        result.append(dict(unit=i+1, start_sample=begin, end_sample_exclusive=end,
                           **energy_profile(x[begin:end])))
    return result


def rhythm(x, cuts):
    """Compare quiet intervals, speech-band energy and pace without treating them as stems."""
    n = len(x)//480
    ten_ms = np.sqrt(np.mean(x[:n*480].reshape(n,-1)**2, axis=1))
    # 200ms envelope, sampled every 10ms. Median smooths narrow percussion.
    env = np.median(np.lib.stride_tricks.sliding_window_view(ten_ms,20), axis=1)
    quiet = env < 10**(-32/20)
    valleys = runs(quiet,.01)
    intervals = []
    for cut in cuts:
        centre = round(cut/30*100)-10
        a = b = centre
        while a>0 and quiet[a-1]:
            a -= 1
        while b<len(quiet) and quiet[b]:
            b += 1
        intervals.append(dict(after_frame=cut, quiet_ms=(b-a)*10,
                              before_ms=(centre-a)*10, after_ms=(b-centre)*10))
    # Evaluate stereo compatibility in the voice band over disjoint 100ms intervals.
    window = np.hanning(4800)[:,None]
    proxy = []
    for start in range(0,len(x)-4799,4800):
        spectrum = np.fft.rfft(x[start:start+4800]*window,axis=0)[30:341]
        mid = np.sum(np.abs((spectrum[:,0]+spectrum[:,1])*.5)**2)
        lr = .5*np.sum(np.abs(spectrum)**2)
        wide = rms(x[start:start+4800])
        if wide>.01 and lr>0:
            proxy.append((10*math.log10(max(mid/lr,1e-20)),start/SR))
    return dict(
        quiet_metric='200 ms rolling median of 10 ms mix RMS under -32 dBFS, clipped at the programme edges',
        quiet_at_cuts=intervals, longest_quiet_ms=[rec['duration_ms'] for rec in valleys[:6]],
        band_metric='300 to 3400 Hz mono sum relative to mean stereo power on 100 ms blocks with mix RMS above -40 dBFS',
        voice_band_median_mono_loss_db=round(float(np.median([v for v,t in proxy])),3),
        voice_band_max_mono_loss_db=round(min(proxy)[0],3),
        largest_loss_start_seconds=min(proxy)[1],
        limitation='These measures cover pauses and mono compatibility. The stereo mix cannot establish the voice-to-score ratio, music tempo, or perceptual masking independently.')


def check_cues(root):
    cues=load(root/'inputs/cues.json')
    results=[]
    for i,offset in enumerate([0,*CUTS],1):
        rows=[r for r in cues if r['unit']==i]
        spec=load(root/f'unit{i}-build/spec/sound.json')
        require(spec['mode']=='locked_mix', 'Incorrect audio mode')
        if i<3:
            starts = [(Path(t['source_name']).stem, t['start']) for t in spec['cue_starts']]
        elif i==3:
            starts = [tuple(r) for r in spec['cues']]
        else:
            starts = []
        if starts:
            require(starts==[(r['cue'],r['local']) for r in rows], 'Cue starts mismatch')
        results.append(dict(unit=i, count=len(rows), kinds=sorted(set(r['kind'] for r in rows)),
                            has_take_metadata=bool(starts), first_frame=offset+rows[0]['local'],
                            first_sample=(offset+rows[0]['local']-1)*SPF))
    return dict(units=results,
                note='Cue timings are metadata only. Unit 4 picture markers are not speech onsets. No stem reconstruction, automatic realignment or gain change is performed.')


def audit(args):
    root = args.project.resolve()
    project = load(root/'chapter.json')
    require((project['fps'],project['audio_hz']) == (30,SR) and
            tuple(u['frames'] for u in project['units']) == UNITS, 'Clock differs from R5')
    mix = root/project['mix']
    compressed = root/project['aac']
    movie = args.movie or root/'out/Chapter-1.mp4'
    if args.movie or args.require_movie:
        require(movie.is_file(), 'Generated movie required')
    files = {'flac_file':sha(mix), 'aac_file':sha(compressed)}
    details = {'identity':files, 'master_format':stream(mix,'flac'), 'cue_metadata':check_cues(root),
               'ffmpeg':call('ffmpeg','-version').decode().splitlines()[0],
               'samples_per_channel':LENGTH, 'samples_per_frame':SPF, 'frames':sum(UNITS),
               'assets_in_audio_directory': sorted(p.name for p in mix.parent.iterdir() if p.is_file())}
    failures = [k for k,v in files.items() if v!=LOCK[k]]
    tracks = {'aac_source':compressed, 'approved_movie':args.reference_movie,
              'archive_replay':args.replay, 'generated_movie':movie if movie.exists() else None}
    details['deliveries'] = {}
    for role,path in tracks.items():
        if path is None:
            details['deliveries'][role]=None
        else:
            test = delivery(path)
            details['deliveries'][role]=test
            if not test['exact']:
                failures.append(role)
    x,y = pcm(mix), pcm(compressed)
    require(len(x)==LENGTH and len(y)>=LENGTH and np.isfinite(x).all() and np.isfinite(y).all(),
            'Audio decode failed')
    details['aac_decode_tail_beyond_programme_samples'] = len(y)-LENGTH
    y = y[:LENGTH]
    details['seams'] = []
    for cut in CUTS:
        index = cut*SPF
        span = slice(index-4800,index+4800)
        match = compare(x[span],y[span])
        if match['correlation']<=.995:
            failures.append(f'AAC alignment near {cut}')
        details['seams'].append(dict(after_frame=cut, sample_index=index, seconds=index/SR,
                                     flac=seam(x,index), aac=seam(y,index), aac_vs_flac_200ms=match))
    for name, data, path in [('flac',x,mix), ('aac',y,compressed)]:
        details[name]=dict(loudness=loudness(path), scan=scan(data), levels=levels_by_unit(data))
    details['rhythm']=rhythm(x,CUTS)
    details['notes']=[
        'Exactness is evaluated on the source files and on the AAC payload, packet timing and full decoded PCM. Lossy AAC is expected to differ from the 24-bit FLAC.',
        'An impulse candidate is an absolute second difference in either channel above 0.02 and four times the local 99.9th percentile. Investigate by listening.',
        'All sample offsets are zero based. The clock contains 16,240,000 playable stereo samples. Decoder padding and Blender mixdown tails are excluded from that clock.',
        'Blender windows are temporary one-second mixdowns of the saved scenes. Unit 0 means the linked master. Positive offsets mean the first decoded sample came from a later FLAC position.'
    ]
    if args.blender:
        b=blender_audit(root,x,args.tmp)
        details['blender']=b
        for w in b['windows']:
            if not w['exact_at_best_offset'] or w['matching_source_offset_samples']!=0:
                failures.append(f"Blender unit {w['unit']} seek to joined frame {w['joined_start']}")
    details['discrepancies']=failures
    return details


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',type=Path,default=PROJECT)
    p.add_argument('--reference-movie',type=Path)
    p.add_argument('--replay',type=Path)
    p.add_argument('--movie',type=Path)
    p.add_argument('--require-movie',action='store_true')
    p.add_argument('--blender',action='store_true')
    p.add_argument('--tmp',type=Path)
    p.add_argument('--json',type=Path)
    args=p.parse_args()
    if args.json:
        require(not args.json.exists(), 'Choose a new JSON report path')
    data=audit(args)
    report=json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)
    if args.json:
        with args.json.open('x') as f:
            f.write(report+'\n')
    print(report)
    return 1 if data['discrepancies'] else 0


if __name__=='__main__' and 'blender-audio' not in sys.argv:
    raise SystemExit(main())
