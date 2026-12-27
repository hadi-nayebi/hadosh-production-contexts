#!/usr/bin/env python3
"""Verify and join two 30 fps review cuts without changing their pictures.

python3 pair08.py Seven.mp4 Seven.wav Eight.mp4 Eight.wav Pair.mp4 --bridge joined.wav

Pass the independent stereo master from bridge08.py to preserve the continuous
score. Without --bridge the two standalone fades remain audible. The two WAVs
are the full mixes, including music. Requires Python 3.11+, NumPy, FFmpeg and
ffprobe. The script refuses to replace an existing movie.
"""
import argparse
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import tempfile
import wave

import numpy as np

RATE, FPS, SPF = 48000, 30, 1600
N7, N8 = 3160, 3294
JOIN = N7 * SPF
FIRST, LAST = JOIN - 58080, JOIN + 13440
FF = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-xerror']


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def probe(path, frames):
    streams = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams',
                                          '-of', 'json', path]))['streams']
    v, a = streams
    check(v['codec_name'] == 'h264' and v['pix_fmt'] == 'yuv420p' and
          v.get('color_space') == 'bt709', 'Expected BT.709 H.264 video')
    check((v['width'], v['height'], int(v['nb_frames']), Fraction(v['avg_frame_rate']))
          == (1280, 720, frames, FPS), 'Unexpected dimensions or picture timing')
    check(a['codec_name'] == 'aac' and a['channels'] == 2 and int(a['sample_rate']) == RATE,
          'Expected stereo 48 kHz AAC')
    for x in (a, v):
        check(x['start_pts'] == 0 and int(x['duration_ts']) * Fraction(x['time_base'])
              == Fraction(frames, FPS), f'Unexpected {x["codec_type"]} timing, start {x["start_pts"]} length {x["duration_ts"]} at {x["time_base"]}')


def pictures(path):
    out = sp.check_output(FF + ['-threads', '2', '-i', str(path), '-map', '0:v:0', '-an',
        '-fps_mode', 'passthrough', '-c:v', 'rawvideo', '-threads', '1', '-f', 'framemd5', '-'])
    rows = [r.split(',') for r in out.decode().splitlines() if r and r[0] != '#']
    check([int(r[2]) for r in rows] == list(range(len(rows))), 'Picture timestamps')
    return [r[-1].strip() for r in rows]


def seek_check(path, frames):
    selected = [N7-1, N7, N7+1, N7+2, N7+5]
    for i in selected:
        raw = sp.check_output(FF + ['-ss', f'{(i-1)/FPS:.6f}', '-threads', '2',
            '-i', str(path), '-map', '0:v:0', '-frames:v', '1', '-an', '-threads', '1',
            '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-'])
        check(hashlib.md5(raw, usedforsecurity=False).hexdigest() == frames[i-1],
              f'Seek mismatch at picture {i}')
    return selected


def wavcheck(filename, count, width):
    with wave.open(str(filename), 'rb') as src:
        check(src.getparams()[:4] == (2, width, RATE, count),
              f'Expected {count} sample frames of {width*8}-bit 48 kHz stereo in {filename.name}')


def as24(wav, count):
    data = wav.readframes(count)
    width = wav.getsampwidth()
    check(len(data) == width * 2 * count, 'Truncated PCM input')
    if width == 3:
        return data
    # Promote signed 16-bit stereo to signed 24-bit stereo exactly.
    out = bytearray(6*count)
    out[1::3] = data[::2]
    out[2::3] = data[1::2]
    return bytes(out)


def samples(data):
    b = np.frombuffer(data, dtype=np.uint8).reshape(-1, 2, 3).astype(np.int32)
    return ((b[:,:,0] << 8) | (b[:,:,1] << 16) | (b[:,:,2] << 24)) / 2147483648.


def pcm_blocks(seven, eight, bridge):
    with wave.open(str(bridge), 'rb') as full:
        for path, count in ((seven, JOIN), (eight, N8*SPF)):
            with wave.open(str(path), 'rb') as src:
                left = count
                while left:
                    pos = full.tell()
                    step = min(RATE, left)
                    yield pos, as24(src, step), as24(full, step)
                    left -= step


def corr(a, b):
    dot = np.sum(a*b, dtype=np.float64)
    norm = np.sqrt(np.sum(a*a, dtype=np.float64)*np.sum(b*b, dtype=np.float64))
    return float(dot / max(1.e-24, norm))


def rms(a):
    return round(float(10*np.log10(max(1.e-20, np.mean(a*a)))), 4)


def check_bridge(seven, eight, bridge):
    wavcheck(bridge, JOIN + N8*SPF, 3)
    original = bytearray()
    edited = bytearray()
    for pos, src, out in pcm_blocks(seven, eight, bridge):
        lo = min(len(src), max(0, 6*(FIRST-pos)))
        hi = min(len(src), max(0, 6*(LAST-pos)))
        check(src[:lo] == out[:lo] and src[hi:] == out[hi:],
              'Unexpected change outside the two standalone fades')
        original.extend(src[lo:hi])
        edited.extend(out[lo:hi])
    a, b = samples(original), samples(edited)
    check(len(b) == LAST-FIRST, 'Missing join samples')
    # Check every tenth of a second. The last dip in the source is nearly
    # silent before the join. Compare shape as well as signal level.
    blocks = [slice(i, i+4800) for i in range(0, len(a), 4800)]
    levels = [rms(b[s]) for s in blocks]
    similarities = [corr(a[s], b[s]) for s in blocks]
    check(min(levels) > -55. and max(levels) < -31., 'Gap or excessive level at join')
    check(min(similarities) > .60, 'The join does not follow the same music')
    check(np.max(np.abs(np.diff(b, axis=0))) < .01, 'Possible click at join')
    return dict(sha256=sha(bridge), changed_range_half_open=[FIRST,LAST],
                unchanged_sample_frames=JOIN+N8*SPF-len(b), music_rms_dbfs=levels)


def audio_blocks(paths):
    for path in paths:
        with wave.open(str(path), 'rb') as wav:
            left = wav.getnframes()
            while left:
                n = min(RATE, left)
                yield samples(as24(wav, n))
                left -= n


def verify_audio(path, paths, frames, joined=False):
    cmd = FF + ['-threads', '1', '-i', str(path), '-map', '0:a:0', '-f', 'f32le', '-']
    score = []
    seam = []
    pos = 0
    with sp.Popen(cmd, stdout=sp.PIPE) as proc:
        try:
            for expected in audio_blocks(paths):
                data = proc.stdout.read(len(expected)*8)
                actual = np.frombuffer(data, dtype='<f4').reshape(-1, 2)
                check(len(actual) == len(expected), 'Short AAC decode')
                score.append(corr(expected, actual))
                lo = max(0, JOIN-RATE//4-pos)
                hi = min(len(expected), JOIN+RATE//4-pos)
                if joined and hi > lo:
                    seam.append((expected[lo:hi].copy(), actual[lo:hi].copy()))
                pos += len(expected)
            pad = proc.stdout.read()
            check(len(pad) % 8 == 0 and len(pad) < 1024*8, 'Unexpected AAC padding')
        finally:
            proc.stdout.close()
        check(proc.wait() == 0, 'Audio decode failed')
    check(pos == frames*SPF and min(score) > .98, 'Audio differs from the selected PCM in '+path.name)
    result = dict(samples_compared=pos, min_block_correlation=round(min(score), 6),
                  decoder_padding=len(pad)//8)
    if joined:
        before, after = [np.concatenate(x) for x in zip(*seam)]
        check(len(after) == RATE//2 and corr(before, after) > .98, 'Audio discontinuity')
        result.update(seam_correlation=round(corr(before,after), 6), seam_rms_dbfs=rms(after))
    return result


def build(a, b, c, d, e, bridge=None):
    check(not e.exists() and e.suffix.lower()=='.mp4', 'Specify a new MP4 destination')
    wavcheck(b, JOIN, 2)
    wavcheck(d, N8*SPF, 3)
    info = check_bridge(b,d,bridge) if bridge else None
    probe(a, N7)
    probe(c, N8)
    # Equal-duration revisions can have different speech. Verify both source pairs.
    sources = [verify_audio(a,[b],N7), verify_audio(c,[d],N8)]
    with tempfile.TemporaryDirectory(dir=e.parent) as tmp:
        folder = Path(tmp)
        for path, name in [(a,'seven.mp4'), (c,'eight.mp4')]:
            # Strip standalone AAC first. Its encoder priming would shift
            # the picture schedule even if the final mux ignored that stream.
            sp.run(FF + ['-n','-i',str(path),'-map','0:v:0','-c:v','copy',
                         '-movie_timescale',str(RATE),str(folder/name)], check=True)
        playlist = folder/'sources.ffconcat'
        playlist.write_text(f'ffconcat version 1.0\nfile seven.mp4\nduration {N7/FPS:.9f}\nfile eight.mp4\n')
        # Ignore AAC packets and their priming. Encode the PCM clock only once.
        if bridge:
            audio = ['-i',str(bridge),'-map','0:v:0','-map','1:a:0']
        else:
            mix = ('[1:a]aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS[l];'
                   '[2:a]aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS[r];'
                   '[l][r]concat=n=2:v=0:a=1[out]')
            audio = ['-i',str(b),'-i',str(d),'-filter_complex',mix,'-map','0:v:0','-map','[out]']
        joined = folder/'review.mp4'
        sp.run(FF + ['-n','-f','concat','-safe','1','-i',str(playlist)] + audio +
               ['-c:v','copy','-c:a','aac','-ar',str(RATE),'-ac','2','-b:a','320k',
                '-movie_timescale',str(RATE),'-movflags','+faststart','-map_metadata','-1',
                '-metadata','title=Direction · Units 7 and 8',str(joined)], check=True)
        probe(joined,N7+N8)
        audio_report = verify_audio(joined,[bridge] if bridge else [b,d],N7+N8,joined=True)
        expected = pictures(a) + pictures(c)
        actual = pictures(joined)
        check(len(actual) == N7+N8 and expected == actual, 'Decoded picture mismatch')
        seeks = seek_check(joined, actual)
        # Install the verified movie atomically. Never overwrite another file.
        os.link(joined,e)
    return dict(movie=e.name,sha256=sha(e),source_sha256=[sha(p) for p in [a,b,c,d]],
                fps=FPS,frames=len(actual),decoded_pictures_verified=len(actual),
                first_unit8_frame=N7+1,unit8_sample_offset=JOIN,
                stereo_sample_frames=len(actual)*SPF,seek_frames=seeks,
                bridge=info,source_audio_checks=sources,audio_check=audio_report)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter)
    for key in ['unit7','wav7','unit8','wav8','output']:
        cli.add_argument(key,type=Path)
    cli.add_argument('--bridge',type=Path,help='Use the continuous 7/8 PCM from bridge08.py')
    v=cli.parse_args()
    print(json.dumps(build(v.unit7,v.wav7,v.unit8,v.wav8,v.output,v.bridge),indent=2))
