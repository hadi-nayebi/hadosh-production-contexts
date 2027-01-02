"""Verify both R3 encodes. Python 3, NumPy, FFmpeg and ffprobe.

python review/verify_films.py A.mp4 B.mp4 --r2 ../r2 --output review/films.json
Use the unpacked R2 source root for the optional independent bed and edit comparisons.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp

import numpy as np

HERE = Path(__file__).resolve().parent
SOUND = HERE.parent / 'sound'
FPS, RATE, FRAMES = 30, 48000, 11608
N = FRAMES * (RATE // FPS)


def digest(path):
    with path.open('rb') as h:
        result = hashlib.sha256()
        for chunk in iter(lambda:h.read(2**20), b''):
            result.update(chunk)
        return result.hexdigest()


def probe(path, *args):
    return json.loads(sp.check_output(['ffprobe', '-v', 'error', '-of', 'json', *args, path]))


def picture(path):
    command = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '2', '-i', path,
               '-an', '-vf', 'scale=480:270:flags=lanczos', '-fps_mode', 'passthrough',
               '-threads', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-']
    prev = None
    changes, bright, repeats = [], [], []
    with sp.Popen(command, stdout=sp.PIPE) as child:
        for f in range(1, FRAMES+1):
            chunk = child.stdout.read(480*270)
            assert len(chunk) == 480*270, f
            p = np.frombuffer(chunk, np.uint8).astype(np.int16)
            bright.append((int(p.max()), f))
            if prev is not None:
                diff = np.abs(p - prev)
                change = int(diff.sum())
                if not change:
                    repeats.append(f)
                changes.append((round(change/len(p), 5), f))
            prev = p
        assert not child.stdout.read(1) and child.wait() == 0
    return dict(dimensions=[480,270], pictures=len(bright), darkest_max_and_frame=min(bright),
                after_intro_minimum_max_and_frame=min(bright[50:]), identical_adjacent=len(repeats),
                max_mean_luma_step_frame=max(changes),
                revised_max_mean_luma_step_frame=max(row for row in changes if 3361<=row[1]<=8640),
                seam_mean_luma_steps={str(i):changes[i-2][0] for i in (2809,5155,8315)})


def checks(path):
    streams = probe(path, '-show_data_hash', 'sha256', '-show_entries',
                    'stream=codec_name,codec_type,width,height,time_base,r_frame_rate,avg_frame_rate,'
                    'duration_ts,start_pts,channels,sample_rate,extradata_hash,nb_frames')['streams']
    assert len(streams) == 2
    video, sound = streams
    assert (video['codec_name'], video['width'], video['height'], video['avg_frame_rate'],
            video['time_base'], video['start_pts'], video['duration_ts'], int(video['nb_frames'])) == (
            'h264',1280,720,'30/1','1/15360',0,FRAMES*512,FRAMES)
    assert (sound['codec_name'],int(sound['sample_rate']),sound['channels'],sound['time_base'],
            sound['start_pts'],sound['duration_ts']) == ('aac', RATE, 2, '1/48000', 0, N)
    vp = probe(path,'-select_streams','v:0','-show_entries','packet=pts,dts,duration,data_hash',
               '-show_data_hash','sha256')['packets']
    assert len(vp) == FRAMES
    assert sorted(p['pts'] for p in vp) == list(range(0, FRAMES*512, 512))
    assert all(p['duration'] == 512 and p['dts'] == (i-2)*512 for i,p in enumerate(vp))
    h = hashlib.sha256()
    for p in vp:
        h.update(bytes.fromhex(p['data_hash'].split(':')[-1]))
    ap = probe(path,'-select_streams','a:0','-show_entries','packet=pts,dts,duration')['packets']
    assert ap[0]['pts'] == -1024 and len(ap)==int(sound['nb_frames'])
    ts = -1024
    for p in ap:
        assert p['pts'] == p['dts'] == ts and p['duration'] == min(1024,N-ts)
        ts += p['duration']
    assert ts == N
    return (dict(file=path.name, bytes=path.stat().st_size, sha256=digest(path),
                 checked_pts=len(vp), audio_packets=len(ap), priming_samples=1024),
            video, vp, h.hexdigest())


def pcm(path):
    data = sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',path,
                            '-map','0:a:0','-ac','2','-ar',str(RATE),'-f','s16le','-'])
    return np.frombuffer(data,dtype='<i2').reshape(-1,2)


def measure(path):
    result = sp.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-threads','1',
                     '-i',path,'-map','0:a:0','-af',f'atrim=end_sample={N},ebur128=peak=true:metadata=1',
                     '-f','null','-'],capture_output=True,text=True,check=True)
    summary=result.stderr.split('Summary:')[-1]
    def metric(name):
        return float(re.search(r'\b'+name+r':\s*([-0-9.]+)',summary).group(1))
    return dict(integrated_lufs=metric('I'), range_lu=metric('LRA'), true_peak_dbtp=metric('Peak'))


def compare_audio(k, film, bed, old):
    receipt=json.loads((HERE/f'sound-{k}.json').read_text())
    v=pcm(SOUND/f'Chapter-{k}.flac')
    assert len(v)==N and hashlib.sha256(v).hexdigest()==receipt['master']
    wav=SOUND/f'Chapter-{k}.wav'
    if wav.exists():
        assert np.array_equal(v,pcm(wav))
    if bed is not None:
        assert hashlib.sha256(bed).hexdigest()==receipt['bed']
        voice=v.astype('i4')-bed
        assert np.array_equal(voice[:,0],voice[:,1]) and np.max(np.abs(voice))<32768
        assert hashlib.sha256(voice[:,0].astype('<i2')).hexdigest()==receipt['voice']
        # The score is identical to the supplied R2 bed, including music-only pauses.
        del voice
        mask=np.zeros(N,dtype=bool)
        for a,b in receipt['changed_voice_intervals_seconds']:
            mask[round(a*RATE)-960:round(b*RATE)+960]=True
        assert np.all(mask | np.all(v==old,axis=1))
    aac=pcm(film)
    assert 0 <= len(aac)-N < 1024
    energy = noise = 0.
    for i in range(0,N,RATE):
        x=v[i:i+RATE].astype('f8')
        y=aac[i:min(i+RATE,N)]
        energy+=np.sum(x*x)
        noise+=np.sum((x-y)**2)
    snr=round(float(10*np.log10(energy/noise)),3)
    assert snr>38
    return v,dict(aac_snr_db=snr, discarded_padding=len(aac)-N, pcm_sha256=receipt['master'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('movies', nargs=2,type=Path)
    parser.add_argument('--r2',type=Path)
    parser.add_argument('--output',type=Path)
    a=parser.parse_args()
    with ThreadPoolExecutor(max_workers=3) as pool:
        scaled=pool.submit(picture,a.movies[0])
        levels=[pool.submit(measure,m) for m in a.movies]
        checks_a,checks_b=map(checks,a.movies)
        assert checks_a[1:]==checks_b[1:]
        report=dict(files={},picture=checks_a[1],ordered_video_packet_hashes_sha256=checks_a[3],
                    h264_payloads_timestamps_and_headers_identical=True,stereo_sample_frames=N,
                    rate=RATE, checked_against_r2=bool(a.r2))
        bed=old=None
        if a.r2:
            bed=pcm(a.r2/'sound/media/Bed.flac')
            old=pcm(a.r2/'sound/Chapter2.wav')
            report['r2_bed_pcm_sha256']=hashlib.sha256(bed).hexdigest()
        matrices=[]
        names=[]
        allowed=np.zeros(N,dtype=bool)
        for k,path,check in zip('AB',a.movies,(checks_a,checks_b)):
            v,data=compare_audio(k,path,bed,old)
            report['files'][k]={**check[0],**data}
            matrices.append(v)
            with (SOUND/f'cues-{k}.csv').open() as h:
                names.append(list(csv.DictReader(h)))
        # Exclude just the alternate speech cues plus their recorded attack and release handles.
        for k,rows in enumerate(names):
            for row in rows:
                if row in names[1-k]:
                    continue
                assert row['timing']=='new' and row['kind']=='speech'
                allowed[int(row['start_sample'])-4200:int(row['stop_sample'])+5400]=True
        diff=np.any(matrices[0]!=matrices[1],axis=1)
        assert np.all(allowed|~diff) and np.any(diff)
        points=np.flatnonzero(diff)
        gaps=np.flatnonzero(np.diff(points)>RATE//2)
        report['pcm_comparison']=dict(changed_stereo_frames=int(diff.sum()),
            identical_stereo_frames=int((~diff).sum()),changed_outside_alternate_take_windows=0,
            grouped_changes_seconds_half_second_gap=[[round(float(lo)/RATE,6),round(float(hi+1)/RATE,6)]
                for lo,hi in zip(points[np.r_[0,gaps+1]],points[np.r_[gaps,-1]])])
        for k,f in zip('AB',levels):
            report['files'][k].update(f.result())
            assert -17<report['files'][k]['integrated_lufs']<-13
            assert report['files'][k]['true_peak_dbtp']<=-1.0
        report['phone_luma']=scaled.result()
        report['limits']='PCM equality applies to the lossless masters before AAC encoding. Phone checks measure 480 by 270 luminance and timing, not comprehension or physical-device playback.'
        content=json.dumps(report,indent=1)+'\n'
        if a.output:
            a.output.write_text(content)
        print(content)

if __name__=='__main__':
    main()
