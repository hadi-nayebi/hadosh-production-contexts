"""Join the single camera's frame ranges and encode the complete lossless mix once."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile

from clock11 import FRAMES

FPS = 30
RATE = 48000
TICK = 512
ROOT = Path('final11')
QA = ROOT/'qa'
MASTER = ROOT/'sound'/'Chapter.flac'
MOVIE = Path('out11/Direction-Chapter-02-Concept-Space-R11.mp4')


def digest(f):
    with f.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def probe(f, *args):
    cmd = ['ffprobe','-v','error',*args,'-of','json',str(f)]
    return json.loads(sp.check_output(cmd))


def check(condition, description):
    if not condition:
        raise ValueError(str(description))


def write_record(path, data):
    tmp = path.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n')
    os.replace(tmp, path)


def video_info(path, count):
    """Return codec configuration and compressed packet hashes in decoder order."""
    meta = probe(path, '-select_streams','v', '-show_entries',
                 'stream=codec_name,start_pts,duration_ts,nb_frames,time_base,pix_fmt,r_frame_rate,width,height,extradata_hash:packet=pts,dts,duration,data_hash,flags',
                 '-show_data_hash','sha256')
    v, = meta['streams']
    pts = meta['packets']
    check((v['codec_name'], v['width'], v['height'], v['pix_fmt'], v['r_frame_rate']) ==
          ('h264', 1280, 720, 'yuv420p', f'{FPS}/1'), (path, v))
    check((v['time_base'], v['start_pts'], v['duration_ts'], int(v['nb_frames'])) ==
          (f'1/{TICK*FPS}', 0, count*TICK, count), (path, v))
    check(len(pts) == count and 'K' in pts[0]['flags'], (path,'incomplete or non-key opening'))
    check(sorted(p['pts'] for p in pts) == list(range(0,count*TICK,TICK)), (path,'PTS'))
    check(all(p['dts'] == pts[0]['dts']+i*TICK and p['duration']==TICK
              for i,p in enumerate(pts)), (path,'DTS or duration'))
    return v['extradata_hash'], [p['data_hash'] for p in pts]


def main():
    base = ROOT/'windows'
    records = {p.stem:p for p in base.glob('*.json') if p.stem.isdigit()}
    videos = {p.stem:p for p in base.glob('*.mp4') if p.stem.isdigit()}
    check(records and records.keys()==videos.keys(), 'Unpaired windows or receipts')
    s, = probe(MASTER, '-show_streams')['streams']
    check((s['codec_name'],s['channels'],int(s['sample_rate']),s['time_base'],s['duration_ts']) ==
          ('flac',2,RATE,f'1/{RATE}',FRAMES*(RATE//FPS)), ('Master length or channels',s))
    manifest = ['ffconcat version 1.0']
    codes, chunks, pixels = [], [], []
    config = None
    for key in sorted(records, key=int):
        first = int(key)
        check(first==len(pixels)+1, (first,'Gap or overlap in the native clock'))
        packet = json.loads(records[key].read_text())
        check(packet and all(r['frame']==first+i and re.fullmatch(r'[0-9a-f]{64}',r['rgb'])
                             for i,r in enumerate(packet)), (first,'Invalid receipt'))
        end = first+len(packet)-1
        spec, data = video_info(videos[key], len(packet))
        config = config or spec
        check(config==spec, (first,'Camera window codec changed'))
        codes.extend(data)
        pixels.extend(f"{r['rgb']}  {r['frame']}\n" for r in packet)
        # Carry the sub-microsecond residue into the following window.
        us = round(end*1_000_000/FPS)-round((first-1)*1_000_000/FPS)
        manifest.extend([f"file '{key}.mp4'",f"duration {us//1000000}.{us%1000000:06d}"])
        chunks.append(dict(first=first, last=end, file=videos[key].name,
                           sha256=digest(videos[key]), receipt_sha256=digest(records[key])))
    check(len(pixels)==FRAMES, (len(pixels),FRAMES))
    QA.mkdir(parents=True, exist_ok=True)
    MOVIE.parent.mkdir(parents=True, exist_ok=True)
    listing = base/'windows.ffconcat'
    listing.write_text('\n'.join(manifest)+'\n')
    with tempfile.TemporaryDirectory(dir=MOVIE.parent) as folder:
        temp = Path(folder)/MOVIE.name
        sp.run(['ffmpeg','-nostdin','-xerror','-v','error','-f','concat','-safe','1',
                '-auto_convert','0','-i',str(listing),'-i',str(MASTER),
                '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
                '-c:v','copy','-video_track_timescale',str(TICK*FPS),
                '-movie_timescale',str(RATE),'-c:a','aac','-b:a','256k',
                '-movflags','+faststart','-metadata','title=Direction • Concept Space',
                '-metadata','artist=Hadosh Academy',str(temp)], check=True)
        spec, result = video_info(temp,FRAMES)
        check(config==spec and codes==result, 'Video changed in the mux')
        stream, = probe(temp,'-select_streams','a','-show_streams')['streams']
        check((stream['codec_name'],stream['channels'],stream['time_base'],stream['start_pts'],stream['duration_ts'])
              == ('aac',2,f'1/{RATE}',0,FRAMES*(RATE//FPS)),stream)
        os.replace(temp,MOVIE)
    framesums = QA/'pictures.sha256'
    framesums.write_text(''.join(pixels))
    info = dict(movie=MOVIE.name, movie_sha256=digest(MOVIE), master_sha256=digest(MASTER),
                frames=FRAMES, fps=FPS, samples_per_channel=FRAMES*(RATE//FPS),
                duration_seconds=FRAMES/FPS, rgb_manifest_sha256=digest(framesums),
                video_packets_unchanged=True, video_start_ticks=0, video_step_ticks=TICK,
                video_ticks_per_second=FPS*TICK, windows=chunks)
    write_record(QA/'assembly.json', info)
    print('Assembled', len(chunks), 'camera ranges.', FRAMES, 'packets verified.', MOVIE,
          info['movie_sha256'], flush=True)


if __name__ == '__main__':
    main()
