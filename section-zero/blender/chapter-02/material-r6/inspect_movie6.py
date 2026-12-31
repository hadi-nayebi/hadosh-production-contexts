"""Check timing, audio, decoded picture changes and spoken cues on the finished MP4.

Requires join6.py, timeline5.py, NumPy, Pillow, FFmpeg and FFprobe.
The compressed render windows are unnecessary once their assembly report exists.
"""
import hashlib
import json
import subprocess as sp

import numpy as np
from PIL import Image

from join6 import (MOVIE, FRAMES, MASTER, ROOT, QA, FPS, RATE, digest,
                   probe, check, video_info, write_record)


def pcm(f, channels):
    command = ['ffmpeg','-v','error','-nostdin','-xerror','-threads','1',
               '-i',str(f),'-map','0:a:0','-ar',str(RATE),'-ac',str(channels),
               '-f','s16le','-']
    return np.frombuffer(sp.check_output(command),'<i2').reshape(-1,channels)


def audio_check():
    a, = probe(MOVIE, '-select_streams','a','-show_streams')['streams']
    n = FRAMES * (RATE//FPS)
    check((a['codec_name'], int(a['sample_rate']), a['channels'], a['time_base'],
           a['start_pts'],a['duration_ts']) == ('aac',RATE,2,'1/48000',0,n),a)
    pts = probe(MOVIE,'-select_streams','a:0','-show_entries',
                'packet=pts,dts,duration')['packets']
    end = pts[0]['pts']
    check(-1024 <= end <= 0, 'unexpected audio delay')
    for p in pts:
        check(p['pts']==p['dts']==end and p['duration']>0, ('AAC gap',p))
        end += p['duration']
    check(end == n, 'AAC tail is off the chapter clock')
    master = pcm(MASTER,2)
    bed = pcm(ROOT/'sound/Bed.flac',2)
    voice = pcm(ROOT/'sound/Voice.flac',1)
    check(len(master)==len(bed)==len(voice)==n, 'Stem lengths differ')
    for i in range(0,n,RATE):
        region = slice(i,i+RATE)
        check(np.array_equal(master[region], bed[region].astype('i4')+voice[region]),
              ('Lossless mix differs from voice + score near sample',i))
    del bed,voice
    decoded = pcm(MOVIE,2)
    check(n <= len(decoded) < n+1024, ('Unexpected AAC sample count',len(decoded)))
    # Account for codec padding when the requested interval is a partial packet.
    products = np.zeros(3)
    checks = []
    for i in range(0,n,RATE):
        x = master[i:min(i+RATE,n)].astype('f8')
        y = decoded[i:min(i+RATE,n)].astype('f8')
        xx,yy,xy = (x*x).sum(),(y*y).sum(),(x*y).sum()
        products += (xx,yy,xy)
        if xx > x.size*4.:
            value = float(xy/np.sqrt(xx*yy)) if yy else 0.
            checks.append((value,i))
    check(checks and min(checks)[0]>.96, ('AAC similarity failed',sorted(checks)[:3]))
    xx,yy,xy = products
    return dict(stereo_sample_rate=RATE, samples_per_channel=n,
                pcm_stem_check=True, pcm_sha256=hashlib.sha256(master).hexdigest(),
                audio_packets=len(pts), padding_after_presentation=len(decoded)-n,
                minimum_one_second_correlation=min(checks)[0],
                minimum_correlation_time=min(checks)[1]/RATE,
                non_silent_intervals=len(checks), aac_to_master_correlation=float(xy/np.sqrt(xx*yy)))


def sheet(pictures, columns, name):
    w,h = pictures[0].size
    image = Image.new('RGB',(w*columns,h*((len(pictures)+columns-1)//columns)),(4,13,21))
    for i,picture in enumerate(pictures):
        image.paste(picture,(i%columns*w,i//columns*h))
    image.save(QA/name, quality=94, subsampling=0)


def picture_check(cues, windows):
    targets = {}
    prev = 0.
    for i,c in enumerate(cues):
        check(prev <= c['start'] < c['end'] <= FRAMES/FPS+1.e-6,
              ('Cue order or range',c))
        prev = c['end']
        frame = min(FRAMES,1+round(FPS*(c['start']+c['end'])/2))
        targets.setdefault(frame,[]).append(c['name'])
    # Decode every frame. Comparing a box-filtered view reduces false
    # positives due to the very thin grid and the MP4 quantizer.
    command = ['ffmpeg','-v','error','-xerror','-nostdin','-filter_threads','1',
               '-threads','2','-i',str(MOVIE),'-map','0:v:0','-an','-vf',
               'scale=320:180:flags=area','-fps_mode','passthrough',
               '-f','rawvideo','-pix_fmt','rgb24','-']
    prev_image = None
    cue_images, summary, diffs, quiet, cue_stamps = [],[],[],[],[]
    step = 24
    still = k = 0
    with sp.Popen(command,stdout=sp.PIPE) as cap:
        while True:
            data = cap.stdout.read(320*180*3)
            if not data:
                break
            k += 1
            check(len(data)==320*180*3, ('Partial picture',k))
            cur = np.frombuffer(data, dtype=np.uint8)
            if prev_image is not None:
                change = float(np.abs(cur.astype('i2')-prev_image).mean())
                diffs.append(change)
                if change<.005:
                    still += 1
                elif still:
                    quiet.append((still,k-still-1))
                    still = 0
            prev_image = cur
            if k in targets or (k-1)%step==0:
                picture = Image.frombytes('RGB',(320,180),data)
                for name in targets.get(k,[]):
                    cue_images.append(picture)
                    cue_stamps.append(dict(name=name,frame=k))
                if (k-1)%step==0:
                    summary.append(picture.resize((240,135),Image.Resampling.LANCZOS))
                if len(summary)==48:
                    sheet(summary,6,f'sequence-{(k-1)//step-47:03d}.jpg')
                    summary.clear()
        check(cap.wait()==0,'Movie decode failed')
    if still:
        quiet.append((still,k-still))
    check(k==FRAMES and len(cue_images)==len(cues), ('Decoded totals',k,len(cue_images)))
    if summary:
        sheet(summary,6,f'sequence-{(k-1)//step+1-len(summary):03d}.jpg')
    sheet(cue_images,4,'listening.jpg')
    for i in range(0,len(cue_images),20):
        sheet(cue_images[i:i+20],4,f'cues-{i+1:03d}.jpg')
    return dict(pictures=k, frame_rate=FPS, cue_count=len(cue_images),
                max_consecutive_picture_differences=[
                    (int(j+2),round(diffs[j],4)) for j in np.argsort(diffs)[::-1][:12]],
                consecutive_differences_at_render_boundaries=[
                    (w['first'],round(diffs[w['first']-2],4)) for w in windows[1:]],
                quietest_runs=[dict(first=f,last=f+duration,seconds=duration/FPS)
                               for duration,f in sorted(quiet,reverse=True)[:12]],
                contact_sheet_cues=cue_stamps)


def main():
    receipt = json.loads((QA/'assembly.json').read_text())
    check(receipt['movie_sha256']==digest(MOVIE) and receipt['master_sha256']==digest(MASTER),
          'Movie or audio has changed since assembly')
    check(receipt['frames']==FRAMES and receipt['video_packets_unchanged'], 'Assembly mismatch')
    check(digest(QA/'pictures.sha256')==receipt['rgb_manifest_sha256'], 'Frame manifest changed')
    check(len(probe(MOVIE,'-show_streams')['streams'])==2,'Unexpected extra streams')
    video_info(MOVIE, FRAMES)
    cues = json.loads((ROOT/'cues.json').read_text())
    check(cues and (ROOT/'Narration.txt').read_text().strip() ==
          '\n\n'.join(c['text'] for c in cues).strip(),'Script differs from cue text')
    audio = audio_check()
    print('AAC alignment and complete voice + score sum verified.',flush=True)
    pictures = picture_check(cues,receipt['windows'])
    result = dict(movie=MOVIE.name, movie_sha256=receipt['movie_sha256'],
                  scene_sha256=digest(ROOT/'Chapter-2.blend'),
                  cue_sha256=digest(ROOT/'cues.json'), duration_seconds=FRAMES/FPS,
                  all_timestamps_checked=True, **pictures, **audio)
    write_record(QA/'movie.json',result)
    print('Verified',FRAMES,'pictures and',len(cues),'cues.',
          'Minimum AAC correlation',audio['minimum_one_second_correlation'],flush=True)


if __name__ == '__main__':
    main()
