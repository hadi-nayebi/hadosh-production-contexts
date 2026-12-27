"""Rebuild the Unit 5 shorter pause using the R4 keyframe boundaries.

Run python3 filmwork/preserve.py filmwork handover05 --previous R4
after rendering poses 216 through 381 at five-frame intervals on the
new timeline. Reuse the two unaffected portions of the earlier picture
without re-encoding them. Check every decoded picture in those portions.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np

FF = ['ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-n', '-threads', '2']
MP4 = ['-video_track_timescale', '15360', '-movie_timescale', '48000', '-movflags', '+faststart']
# This operation is scoped to the two verified R4 source files.
R4_PICTURE = 'b128af45ab337a3d8d8369f888d3dd7d21cdd61336dc59bd47b878b8e0b21cac'
R4_FILM = 'afe89b74ace25bd41bb82ae861bab569c1ad6a079fa6c172e07e1ca545d2de8a'
FRAMES = 3156
FIRST = 215   # zero-based first replacement
RESUME = 385  # zero-based first restored picture
TRIM = 80
STEP = 5


def check(condition, message):
    if not condition:
        raise ValueError(message)


def ff(*args):
    return subprocess.check_output(FF + list(args))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def previous(folder, expected, *names):
    for name in names:
        path = folder / name
        if path.is_file() and digest(path.read_bytes()) == expected:
            return path
    raise ValueError(f'Expected the verified R4 source {names[-1]} in {folder}')


def outer_parts(picture, work):
    ff('-i',picture,'-map','0:v:0','-frames:v',str(FIRST),'-c','copy',*MP4,work/'opening.mp4')
    ff('-ss',str((RESUME+TRIM)/30),'-i',picture,'-map','0:v:0','-c','copy',*MP4,work/'tail.mp4')


def pose(folder, frame, waiting):
    path = folder / f'{frame:05d}.png'
    stop = time.monotonic() + waiting
    while not path.is_file():
        if time.monotonic() >= stop:
            raise ValueError(f'Missing Blender pose {frame}')
        time.sleep(0.5)
    b = path.read_bytes()
    check(b[-8:-4] == b'IEND' and int.from_bytes(b[16:20], 'big') == 960 and
          int.from_bytes(b[20:24], 'big') == 540, f'Invalid pose {path}')
    return b


def replacement(folder, work, waiting):
    settings = ('nlmeans=s=4:p=5:r=9,scale=1280:720:flags=lanczos:out_color_matrix=bt709,'
                'format=yuv420p,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=170')
    args = FF + ['-filter_threads', '4', '-f', 'image2pipe', '-framerate', '30/5', '-vcodec', 'png',
                 '-i', 'pipe:0', '-vf', settings, '-an', '-c:v', 'libx264', '-threads', '4',
                 '-preset', 'fast', '-crf', '14', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                 '-color_trc', 'bt709', '-pix_fmt', 'yuv420p', *MP4, work / 'interval.mp4']
    hashes = {}
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for f in range(FIRST+1, RESUME+1, STEP):
            b = pose(folder, f, waiting)
            encoder.stdin.write(b)
            hashes[str(f)] = digest(b)
            if f % 100 == 1:
                print('Encoded through pose', f, flush=True)
        encoder.stdin.close()
        check(encoder.wait() == 0, 'Opening encoder failed')
    return hashes


def join(work, dst):
    files = [('opening', FIRST), ('interval', RESUME - FIRST), ('tail', FRAMES - RESUME)]
    lst = work / 'parts.ffconcat'
    lst.write_text('ffconcat version 1.0\n' + ''.join(
        f'file {name}.mp4\nduration {n/30:.9f}\n' for name, n in files))
    ff('-f', 'concat', '-safe', '1', '-auto_convert', '1', '-i', lst, '-map', '0:v',
       '-c', 'copy', *MP4, dst)


def frame_hashes(path, count, coded=False):
    opts = (['-c', 'copy', '-bsf:v', 'h264_mp4toannexb,filter_units=pass_types=1-5']
            if coded else ['-pix_fmt', 'yuv420p', '-fps_mode', 'passthrough', '-threads', '1'])
    data = ff('-i', path, '-map', '0:v:0', *opts, '-f', 'framehash', '-hash', 'sha256', '-')
    rows = [line.split(',') for line in data.decode().splitlines() if not line.startswith('#')]
    check(len(rows) == count, f'Total frame count incorrect in {path}')
    if not coded:
        check(all(int(row[2]) == f and int(row[4]) == 1382400 for f, row in enumerate(rows)),
              f'Incorrect decoded presentation in {path}')
    return [row[5].strip() for row in rows]


def audio_packets(path):
    return subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_packets',
                                    '-show_entries', 'packet=pts,dts,duration,size,data_hash,side_data_list',
                                    '-show_data_hash', 'sha256', '-of', 'json', path])


def check_computer_field(film):
    # Each numbered pose represents five 30 fps frames. Restrict to the dark
    # computer field. The photographs contain genuinely dark printed details.
    args = ['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-filter_threads','1',
            '-i', str(film),'-an','-vf',r'select=not(mod(n\,5)),crop=852:432:214:144,format=rgb24,extractplanes=g',
            '-frames:v','254','-fps_mode','passthrough','-f','rawvideo','-']
    samples=np.frombuffer(subprocess.check_output(args),dtype=np.uint8).reshape(254,432,852)
    pixels={i*5+1:int((img<10).sum()) for i,img in enumerate(samples)
            if i*5+1>=236 and not 456<=i*5+1<=498}
    faults = [f for f, count in pixels.items() if count > 800]
    check(not faults, f'Dark grid in the computer field. Re-render poses {faults} without cached data.')
    return {'tested_poses':len(pixels), 'max_dark_pixels':max(pixels.values()), 'limit':800}


def proof(old, film):
    before=frame_hashes(old,FRAMES+TRIM)
    after=frame_hashes(film,FRAMES)
    check(before[:FIRST]==after[:FIRST], 'Decoded entrance changed')
    check(before[RESUME+TRIM:]==after[RESUME:], 'Decoded speed lift or later picture changed')
    old_vcl=frame_hashes(old,FRAMES+TRIM,True)
    new_vcl=frame_hashes(film,FRAMES,True)
    check(old_vcl[:FIRST]==new_vcl[:FIRST], 'Encoded entrance differs')
    check(old_vcl[RESUME+TRIM:]==new_vcl[RESUME:], 'Encoded suffix differs')
    a=json.loads(audio_packets(old))['packets']
    b=json.loads(audio_packets(film))['packets']
    check(len(a)==5058 and len(b)==4933,'Incorrect AAC counts')
    for i,row in enumerate(b):
        check(int(row['pts'])==(i-1)*1024, 'Discontinuous audio')
        if 381<=i<=407:continue
        source=a[i if i<381 else i+125]
        check(row['data_hash']==source['data_hash'] and row['duration']==source['duration'], 'Audio changed outside the pause')
    seeks=[FIRST-2,FIRST-1,FIRST,FIRST+1,RESUME-2,RESUME-1,RESUME,RESUME+1,FRAMES-1]
    for f in seeks:
        raw=ff('-ss',f'{(f-.1)/30:.9f}','-i',film,'-map','0:v:0','-frames:v','1',
               '-pix_fmt','yuv420p','-threads','1','-f','rawvideo','-')
        check(digest(raw)==after[f],f'Seek mismatch at frame {f+1}')
    return dict(computer_field=check_computer_field(film), previous_review_sha256=R4_FILM,
        previous_picture_sha256=R4_PICTURE,review_sha256=digest(film.read_bytes()),frames=FRAMES,
        unchanged_entrance=[1,FIRST],changed_picture=[FIRST+1,RESUME],
        source_suffix=[RESUME+TRIM+1,FRAMES+TRIM],restored_suffix=[RESUME+1,FRAMES],
        unchanged_decoded_pictures=FIRST+FRAMES-RESUME,unchanged_vcl_packets=FIRST+FRAMES-RESUME,
        original_audio_packets=len(a),final_audio_packets=len(b),unchanged_audio_packets=len(b)-27,
        removed_audio_packets=125,replaced_audio_packets=27,seek_matches=[f+1 for f in seeks])


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def main():
    cli = argparse.ArgumentParser(description='Tighten the pause in Unit 5 and preserve pictures outside the edit.')
    cli.add_argument('filmwork', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--previous', type=Path, default=Path('R4'))
    cli.add_argument('--wait', action='store_true', help='Allow 30 minutes per pose while rendering')
    args = cli.parse_args()
    folder = args.filmwork.resolve()
    dst = args.output.resolve()
    oldpicture = previous(args.previous, R4_PICTURE, 'Picture-05.mp4', 'Picture-05-R4.mp4')
    oldfilm = previous(args.previous, R4_FILM, 'Unit-05-review.mp4', 'Unit-05-R4-review.mp4')
    assets = folder.parent / 'audio-work'
    poses = folder / 'frames' / '05'
    wait = 1800 if args.wait else 0
    dst.mkdir(exist_ok=True, parents=True)
    check(not list(dst.glob('*.mp4')), 'Use a fresh output directory')
    with tempfile.TemporaryDirectory(dir=dst) as tmp:
        work = Path(tmp)
        picture = work / 'Picture-05.mp4'
        film = work / 'Unit-05-review.mp4'
        hashes = replacement(poses, work, wait)
        outer_parts(oldpicture,work)
        join(work, picture)
        print('Assembled the copied entrance, edited interval and copied suffix', flush=True)
        subprocess.run([sys.executable, assets / 'mux.py', 'solo', '--unit', '5',
                        '--variant', 'A', '-o', film, picture], check=True)
        subprocess.run([sys.executable, folder / 'verify.py', '--film', film, '--picture', picture,
                        '--mix', assets / 'Unit-05A.m4a', '--frames', str(FRAMES),
                        '--report', work / 'Unit-05-review.checks.json'], check=True)
        report = proof(oldfilm, film)
        save(work / 'Unit-05-preservation.json', report)
        for tag, extra in [('first', []), ('last', ['-vf', 'reverse'])]:
            seek = [] if tag == 'first' else ['-sseof', '-1']
            ff(*seek, '-i', film, *extra, '-frames:v', '1', work / f'Unit-05-{tag}.png')
        shutil.copyfile(folder / 'unit5-build' / 'transforms.json', work / 'Unit-05-transforms.json')
        for path in [picture, film, *work.glob('Unit-05-*.png'), *work.glob('Unit-05-*.json')]:
            path.replace(dst / path.name)
        save(dst.parent / 'encoded-poses-5.json', hashes)
        print('Verified', report, flush=True)


if __name__ == '__main__':
    main()
