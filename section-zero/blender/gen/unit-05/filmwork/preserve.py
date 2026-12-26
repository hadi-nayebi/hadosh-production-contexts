"""Finish a Direction Unit 5 review without changing any decoded frames after 45 s.

Example from the package root (Python 3.10+, NumPy, FFmpeg with libx264):

    python3 filmwork/preserve.py filmwork handover05 --previous R2 --prefix-only

Point R2 at the prior silent picture and its review with audio. Both their
production names and their Drive names are recognized. Only frames 1 through
1346, on a step of five, are encoded from the new Blender renders. Add --wait
to consume poses as they are rendered. With --prefix-only omitted, the SHA-256
manifest also includes the remaining rendered PNGs for a complete cache check.

The cut falls inside a closed GOP. The next IDR is at 50 s. To avoid a second
lossy generation or a temporary switch to a 4:4:4 codec profile, the short
interval between 45 s and 50 s uses H.264 I_PCM and P_Skip macroblocks. The
remainder is directly stream-copied. The script checks all 1,886 protected
frames in decoded YUV, random seeks, the original encoded tail and audio edit bounds.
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
# This operation is scoped to the two verified R2 source files.
R2_PICTURE = 'bfd7e3ef17a49456e7fc817e7a05e1bb6417226df38e9944f1c6fe3a35d0ab7d'
R2_FILM = '9595efe8d0b82bdb865bebfd2f77afd3630d03631d2555bdbe3ca89049ab7fb9'
SPS = bytes.fromhex('6764001facd9405005bb016a04040280000003008000001e078c18cb')
FRAMES = 3236
START = 1350  # zero-based
IDR = 1500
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
    raise ValueError(f'Expected the verified R2 source {names[-1]} in {folder}')


def ue(n):
    """Unsigned Exp-Golomb code used for the slice and macroblock fields."""
    bits = f'{n + 1:b}'
    return '0' * (len(bits) - 1) + bits


def align(bits):
    return int(bits + '0' * (-len(bits) % 8), 2).to_bytes((len(bits) + 7) // 8, 'big')


def nal(data):
    """Annex B start code followed by an escaped NAL unit."""
    out = bytearray(b'\0\0\0\1')
    zeros = 0
    for value in data:
        if zeros == 2 and value <= 3:
            out.append(3)
            zeros = 0
        zeros = zeros + 1 if not value else 0
        out.append(value)
    return out


def bridge(picture, work):
    """Output one IDR and 149 predictive pictures in the original sequence format."""
    raw = work / 'interval.h264'
    # ID 1, original SPS 0, CAVLC, one reference, no weighting, deblock control.
    pps = bytes([104]) + align(ue(1) + ue(0) + '00' + ue(0)*3 + '000' + ue(0)*3 + '100' + '1')
    decoder = FF + ['-ss', '45', '-i', picture, '-map', '0:v:0', '-frames:v', '150',
                    '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-']
    with subprocess.Popen(decoder, stdout=subprocess.PIPE) as source, raw.open('wb') as stream:
        stream.write(b'\0\0\0\1' + SPS + nal(pps))
        prev = None
        for f in range(IDR - START):
            # The 80 by 45 raster has no crop. Y is 16 by 16, each chroma plane is 8 by 8.
            im = np.frombuffer(source.stdout.read(1382400), np.uint8)
            check(im.size == 1382400, 'Truncated frame in R2 interval')
            planes = [im[:921600], im[921600:1152000], im[1152000:]]
            blocks = np.concatenate([p.reshape(45, n, 80, n).transpose(0, 2, 1, 3).reshape(3600, -1)
                                     for p, n in zip(planes, (16, 8, 8))], axis=1)
            changed = range(3600) if not f else np.flatnonzero((blocks != prev).any(axis=1)).tolist()
            prev = blocks
            # The R2 SPS uses a four-bit frame index and six-bit picture order count.
            header = ue(0) + ue(7 if not f else 5) + ue(1) + f'{f%16:04b}'
            header += (ue(0) if not f else '') + f'{2*f%64:06b}'
            header += ('000' if f else '00') + ue(0) + ue(1)  # disable deblocking
            cursor = 0
            out = bytearray([0x65 if not f else 0x41])
            for block in changed:
                out.extend(align(header + (ue(block - cursor) if f else '') + ue(30 if f else 25)))
                out.extend(blocks[block].tobytes())
                cursor = block + 1
                header = ''
            out.extend(align(header + (ue(3600 - cursor) if cursor < 3600 else '') + '1'))
            stream.write(nal(out))
        check(source.wait() == 0, 'The old video did not decode')
    # Maintain two frames of decoding delay and 512 ticks per video frame.
    ff('-r', '30', '-i', raw, '-c', 'copy', '-bsf:v',
       'setts=pts=N*512:dts=(N-2)*512:duration=512:time_base=1/15360',
       *MP4, work / 'interval.mp4')
    ff('-ss', '50', '-i', picture, '-map', '0:v', '-c', 'copy', *MP4, work / 'tail.mp4')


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


def prefix(folder, work, waiting):
    settings = ('nlmeans=s=4:p=5:r=9,scale=1280:720:flags=lanczos:out_color_matrix=bt709,'
                'format=yuv420p,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=1350')
    args = FF + ['-filter_threads', '4', '-f', 'image2pipe', '-framerate', '30/5', '-vcodec', 'png',
                 '-i', 'pipe:0', '-vf', settings, '-an', '-c:v', 'libx264', '-threads', '4',
                 '-preset', 'fast', '-crf', '14', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                 '-color_trc', 'bt709', '-pix_fmt', 'yuv420p', *MP4, work / 'opening.mp4']
    hashes = {}
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for f in range(1, START + 1, STEP):
            b = pose(folder, f, waiting)
            encoder.stdin.write(b)
            hashes[str(f)] = digest(b)
            if f % 100 == 1:
                print('Encoded through pose', f, flush=True)
        encoder.stdin.close()
        check(encoder.wait() == 0, 'Opening encoder failed')
    return hashes


def join(work, dst):
    files = [('opening', START), ('interval', IDR - START), ('tail', FRAMES - IDR)]
    lst = work / 'parts.ffconcat'
    lst.write_text('ffconcat version 1.0\n' + ''.join(
        f'file {name}.mp4\nduration {n/30:.9f}\n' for name, n in files))
    ff('-f', 'concat', '-safe', '1', '-auto_convert', '1', '-i', lst, '-map', '0:v',
       '-c', 'copy', *MP4, dst)


def frame_hashes(path, coded=False):
    opts = (['-c', 'copy', '-bsf:v', 'h264_mp4toannexb,filter_units=pass_types=1-5']
            if coded else ['-pix_fmt', 'yuv420p', '-fps_mode', 'passthrough', '-threads', '1'])
    data = ff('-i', path, '-map', '0:v:0', *opts, '-f', 'framehash', '-hash', 'sha256', '-')
    rows = [line.split(',') for line in data.decode().splitlines() if not line.startswith('#')]
    check(len(rows) == FRAMES, f'Total frame count incorrect in {path}')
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
            '-frames:v','270','-fps_mode','passthrough','-f','rawvideo','-']
    samples=np.frombuffer(subprocess.check_output(args),dtype=np.uint8).reshape(270,432,852)
    pixels={i*5+1:int((img<10).sum()) for i,img in enumerate(samples)
            if i*5+1>=236 and not 536<=i*5+1<=578}
    faults = [f for f, count in pixels.items() if count > 800]
    check(not faults, f'Dark grid in the computer field. Re-render poses {faults} without cached data.')
    return {'tested_poses':len(pixels), 'max_dark_pixels':max(pixels.values()), 'limit':800}


def proof(old, film):
    before = frame_hashes(old)
    after = frame_hashes(film)
    check(before[START:] == after[START:], 'Decoded image changed after the reveal')
    check(frame_hashes(old, True)[IDR:] == frame_hashes(film, True)[IDR:], 'Encoded tail differs')
    packets = audio_packets(old)
    a=json.loads(packets)['packets'];b=json.loads(audio_packets(film))['packets']
    check(len(a)==len(b) and all((x['pts'],x['duration'])==(y['pts'],y['duration']) for x,y in zip(a,b)), 'Audio timing changed')
    changed=[int(x['pts'])/48000 for x,y in zip(a,b) if x['data_hash']!=y['data_hash']]
    check(changed and min(changed)>=59 and max(changed)<67.5,'Unexpected edit outside narration cue')
    seeks = [START - 1, START, START + 1, 1400, IDR - 1, IDR, IDR + 1, FRAMES - 1]
    for f in seeks:
        raw = ff('-ss', f'{(f - 0.1) / 30:.9f}', '-i', film, '-map', '0:v:0', '-frames:v', '1',
                 '-pix_fmt', 'yuv420p', '-threads', '1', '-f', 'rawvideo', '-')
        check(digest(raw) == after[f], f'Seek mismatch at frame {f + 1}')
    return dict(computer_field=check_computer_field(film), previous_review_sha256=R2_FILM, previous_picture_sha256=R2_PICTURE,
                review_sha256=digest(film.read_bytes()), frames=FRAMES, decoded_equals_previous=[START+1, FRAMES],
                decoded_yuv420p_frames=FRAMES-START, coded_vcl_equals_previous=[IDR+1, FRAMES],
                decoded_suffix_manifest_sha256=digest(('\n'.join(after[START:]) + '\n').encode()),
                original_audio_packets=len(json.loads(packets)['packets']), identical_audio=False, updated_aac_packets=len(changed), edit_packet_seconds=[min(changed),max(changed)],
                audio_packet_manifest_sha256=digest(audio_packets(film)), seek_matches=[f+1 for f in seeks])


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def main():
    cli = argparse.ArgumentParser(description='Keep Unit 5 frames 1351 to 3236 visually identical to R2.')
    cli.add_argument('filmwork', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--previous', type=Path, default=Path('R2'))
    cli.add_argument('--wait', action='store_true', help='Allow 30 minutes per pose while rendering')
    cli.add_argument('--prefix-only', action='store_true', help='Only the 270 new poses are needed')
    args = cli.parse_args()
    folder = args.filmwork.resolve()
    dst = args.output.resolve()
    oldpicture = previous(args.previous, R2_PICTURE, 'Picture-05.mp4', 'Picture-05-R2.mp4')
    oldfilm = previous(args.previous, R2_FILM, 'Unit-05-review.mp4', 'Unit-05-R2-review.mp4')
    assets = folder.parent / 'audio-work'
    poses = folder / 'frames' / '05'
    wait = 1800 if args.wait else 0
    dst.mkdir(exist_ok=True, parents=True)
    check(not list(dst.glob('*.mp4')), 'Use a fresh output directory')
    with tempfile.TemporaryDirectory(dir=dst) as tmp:
        work = Path(tmp)
        picture = work / 'Picture-05.mp4'
        film = work / 'Unit-05-review.mp4'
        hashes = prefix(poses, work, wait)
        if not args.prefix_only:
            for f in range(START + 1, FRAMES + 1, STEP):
                hashes[str(f)] = digest(pose(poses, f, wait))
        bridge(oldpicture, work)
        join(work, picture)
        print('Assembled the opening, lossless interval and copied suffix', flush=True)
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
