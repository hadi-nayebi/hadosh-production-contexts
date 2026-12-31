"""Prove the Chapter 2 R5 → R6 edit stayed inside the material passage.

Run python isolate6.py from the folder containing final5, final6, out5 and out6.
Raw RGB can change inside frames 4801–8287, decoded video inside 4616–8330.
Use --strict-audio to protect narration and PCM until 184.5 s instead of 171.5 s.
Frame numbers are one-based inclusive. Audio starts are zero-based inclusive.
Audio stops are exclusive.
Requires FFmpeg, FFprobe and NumPy.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp

import numpy as np

FRAMES = 13024
FPS = 30
RATE = 48000
SAMPLES = FRAMES * (RATE // FPS)
A, B = 1715 * RATE // 10, 2763 * RATE // 10
WINDOW = (4616, 8330)
PREFERRED = 1845 * RATE // 10
TIGHT = (4801, 8287)
R5 = Path('final5')
R6 = Path('final6')
VIDEO5 = Path('out5/Direction-Chapter-02-Concept-Space-R5.mp4')
VIDEO6 = Path('out6/Direction-Chapter-02-Concept-Space-R6.mp4')
BASELINE = '4f051c9a847af5b831c4ad6e88248fdca9ac6da0bdacfa9db7ee3d0b33843856'


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def probe(p, *args):
    return json.loads(sp.check_output(['ffprobe','-v','error',*args,'-of','json',str(p)]))


def cues(p):
    rows = json.loads((p/'cues.json').read_text())
    before, inside, after = [], [], []
    last = 0.
    for q in rows:
        a, b = q['start'], q['end']
        require(last <= a < b <= FRAMES / FPS + 1e-6 and q['text'].strip() and q['name'],
                (p, 'Bad cue or overlap', q))
        last = b
        if b <= A / RATE:
            before.append(q)
        elif a >= B / RATE:
            after.append(q)
        else:
            require(a >= A / RATE and b <= B / RATE, (p, 'Cue crosses edit boundary', q))
            inside.append(q)
    require(before and inside and after, (p, 'Missing cue region'))
    return before, inside, after


def compare_cues(x, y):
    left, middle, right = cues(x)
    l2, m2, r2 = cues(y)
    require(left == l2, 'Speech cue changed before the edit')
    require(right == r2, 'Speech cue changed after the edit')
    early = lambda rows: [r for r in rows if r['start'] < PREFERRED / RATE]
    return dict(unchanged_before=len(left),unchanged_after=len(right),
                unchanged_through_184_5=early(middle)==early(m2),
                old_inside=len(middle),new_inside=len(m2),inside_changed=middle != m2)


def stem(p, channels):
    s, = probe(p,'-show_streams')['streams']
    require((s['codec_name'],s['sample_fmt'],s['channels'],int(s['sample_rate']),
             s['time_base'],s['duration_ts']) ==
            ('flac','s16',channels,RATE,'1/48000',SAMPLES), (p,'Unexpected stem format'))
    pcm = sp.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-threads','1',
                           '-i',str(p),'-map','0:a:0','-f','s16le','-'])
    return np.frombuffer(pcm,'<i2').reshape(SAMPLES,channels)


def compare_pcm(a, b, music):
    require(a.shape == b.shape == (SAMPLES,a.shape[1]),'Unexpected PCM length')
    changed = np.flatnonzero(np.any(a != b,axis=1))
    if len(changed):
        require(not music and changed[0] >= A and changed[-1] < B,
                ('Unexpected PCM changes, zero-based first and last',int(changed[0]),int(changed[-1])))
    report = dict(identical_outside=True, unchanged_through_184_5=not len(changed) or int(changed[0])>=PREFERRED,
                  changed_sample_frames=len(changed),
                  first_changed=int(changed[0]) if len(changed) else None,
                  last_changed=int(changed[-1]) if len(changed) else None,
                  channels=a.shape[1], samples_per_channel=SAMPLES,
                  exact_exterior_per_channel=A+SAMPLES-B)
    if music:
        report['all_equal'] = True
        report['full_pcm_sha256'] = hashlib.sha256(a).hexdigest()
    return report


def compare_audio(x,y):
    result = {}
    for name,ch in [('Bed',2),('Voice',1),('Chapter',2)]:
        a, b = (stem(root/'sound'/(name+'.flac'),ch) for root in [x,y])
        result[name] = compare_pcm(a,b,name == 'Bed')
        del a,b
    require(result['Voice']['changed_sample_frames'] == result['Chapter']['changed_sample_frames'],
            'Changed sample counts differ between narration and mix')
    return result


def pictures(p):
    hashes = []
    for n,row in enumerate((p/'qa/pictures.sha256').read_text().splitlines(),1):
        h, number = row.split()
        require(number == str(n) and re.fullmatch('[a-f0-9]{64}',h),
                (p,'Bad picture receipt at frame',n))
        hashes.append(h)
    require(len(hashes)==FRAMES,(p,'Wrong number of RGB hashes',len(hashes)))
    return hashes


def frame_stats(changed, permitted):
    out = [n for n in changed if not permitted[0] <= n <= permitted[1]]
    require(not out, ('Unexpected visual changes beyond',permitted,len(out),out[:12]))
    return dict(first_changed=changed[0] if changed else None,
                last_changed=changed[-1] if changed else None, changed_frames=len(changed),
                identical_frames=FRAMES-len(changed),
                identical_outside_4616_to_8330=True,
                identical_exterior_count=FRAMES-(WINDOW[1]-WINDOW[0]+1),
                identical_outside_4801_to_8287=all(TIGHT[0] <= n <= TIGHT[1] for n in changed))


def clock(p):
    info = probe(p,'-select_streams','v:0','-show_entries',
                 'stream=codec_name,width,height,pix_fmt,time_base,avg_frame_rate,start_pts,duration_ts,nb_frames,color_range,color_space,color_transfer,color_primaries:packet=pts,duration')
    v, = info['streams']
    require((v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['time_base'],
             v['avg_frame_rate'],v['start_pts'],v['duration_ts'],int(v['nb_frames'])) ==
            ('h264',1280,720,'yuv420p','1/15360','30/1',0,512*FRAMES,FRAMES), (p,v))
    packets = info['packets']
    require(sorted(k['pts'] for k in packets)==list(range(0,512*FRAMES,512))
            and all(k['duration']==512 for k in packets), (p,'Packet timestamps or durations changed'))
    return v


def decoded_changes(x,y):
    # Exact zero error gives +infinity in each plane. Never infer equality from
    # the rounded MSE columns (a one-pixel change can round to 0.00).
    cmd = ['ffmpeg','-nostdin','-xerror','-v','error','-filter_complex_threads','1']
    for p in (x,y):
        cmd += ['-threads','2','-i',str(p)]
    cmd += ['-filter_complex','[0:v:0][1:v:0]psnr=stats_file=-:stats_version=2:shortest=1:repeatlast=0',
            '-an','-fps_mode','passthrough','-f','null','-']
    lines = sp.check_output(cmd,text=True).splitlines()
    require(len(lines)==FRAMES+1 and lines[0].startswith('psnr_log_version:2'),
            ('Unexpected decoded count or PSNR format',len(lines)-1))
    changed = []
    for n,row in enumerate(lines[1:],1):
        fields = dict(part.split(':',1) for part in row.split())
        require(int(fields['n'])==n, ('Frame sequence error', n))
        if any(fields['psnr_'+k] != 'inf' for k in ('y','u','v')):
            changed.append(n)
    return changed


def edition(root, video):
    receipt = dict(movie_sha256=digest(video),rgb_manifest_sha256=digest(root/'qa/pictures.sha256'),
                   master_sha256=digest(root/'sound/Chapter.flac'))
    assembly = root/'qa/assembly.json'
    if assembly.exists():
        info = json.loads(assembly.read_text())
        require(all(info[k]==v for k,v in receipt.items()),(root,'Assembly hashes differ'))
    receipt['cue_sha256'] = digest(root/'cues.json')
    return receipt


def run(strict=False):
    old = edition(R5,VIDEO5)
    require(old['movie_sha256']==BASELINE,'R5 reference is not the R5 reference file')
    new = edition(R6,VIDEO6)
    speech = compare_cues(R5,R6)
    a,b = pictures(R5),pictures(R6)
    changes = [n for n,(i,j) in enumerate(zip(a,b),1) if i!=j]
    rgb = frame_stats(changes,TIGHT)
    audio = compare_audio(R5,R6)
    if strict:
        require(speech['unchanged_through_184_5'], 'Early cue changed before 184.5 s')
        require(all(t['unchanged_through_184_5'] for t in audio.values()),
                'Early audio edit before 184.5 s')
    require(speech['inside_changed'] and changes and audio['Voice']['changed_sample_frames'],
            'This revision must change the material lesson in narration, sound and picture')
    print('Cue, RGB and lossless audio isolation verified.',flush=True)
    meta = clock(VIDEO5)
    require(meta == clock(VIDEO6),'Video metadata differs')
    decoded = frame_stats(decoded_changes(VIDEO5,VIDEO6),WINDOW)
    require(decoded['changed_frames'],'The delivered picture did not change')
    return dict(baseline=old,candidate=new,frames=FRAMES,fps=FPS,sample_rate=RATE,
                audio_interval_s=[A/RATE,B/RATE],audio_samples_half_open=[A,B],
                exterior_frames_inclusive=[[1,WINDOW[0]-1],[WINDOW[1]+1,FRAMES]],
                strict_audio=strict,preferred_pcm_start_sample=PREFERRED,cues=speech,pcm=audio,rgb=rgb,decoded_yuv=decoded,
                comparison='All native 1280x720 YUV420 samples decoded, exact equality on three planes',
                scope='The PCM test covers the three lossless stems. AAC is assessed in movie.json.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strict-audio',action='store_true')
    args=parser.parse_args()
    out=R6/'qa/isolation.json'
    result=run(args.strict_audio)
    tmp=out.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(result,indent=2)+'\n')
    tmp.replace(out)
    print('Verified',result['decoded_yuv']['identical_exterior_count'],'decoded exterior frames.',out)
