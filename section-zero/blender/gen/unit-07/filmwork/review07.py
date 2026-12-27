"""Render and encode the Unit 7 review on its one-based 30 fps clock."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

from cadence07 import frames
from proof07 import native

ROOT = Path(__file__).resolve().parent
SCENE = ROOT / 'unit7-build' / 'Picture-07-GEN.blend'
N = 2560


def picture(folder, f):
    return folder / f'{f:05d}.png'


def render(folder, start, end, dense):
    folder.mkdir(exist_ok=True, parents=True)
    required = range(1, N + 1) if dense else frames()
    targets = [f for f in required if start <= f <= end]
    cmd = ['blender', '-b', '--factory-startup', '--disable-autoexec',
           '--python-exit-code', '1', '-t', os.getenv('THREADS', '8'),
           str(SCENE), '-P', 'render07.py', '--', str(folder)]
    for i in range(0, len(targets), 120):
        subprocess.run(cmd + list(map(str, targets[i:i+120])), cwd=ROOT, check=True)


def encode(folder, out, dense):
    if not out or out.suffix != '.mp4' or out.exists():
        raise ValueError('Choose a fresh MP4 file with --out')
    out.parent.mkdir(exist_ok=True, parents=True)
    required = set(range(1, N + 1) if dense else frames())
    if required != set(range(1,N+1)):
        raise ValueError('Invalid cadence')
    missing = [f for f in sorted(required) if not picture(folder, f).is_file()]
    if missing:
        raise FileNotFoundError(f'{len(missing)} missing renders. First entries {missing[:12]}')
    with tempfile.TemporaryDirectory(dir=out.parent) as work:
        work = Path(work)
        for f in range(1, N + 1):
            source = picture(folder, f)
            native(source)
            picture(work, f).symlink_to(source)
        target = work / 'picture.mp4'
        filt = 'scale=iw:ih:out_color_matrix=bt709,setsar=1,format=yuv420p'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-n','-threads','2',
                        '-filter_threads','2','-framerate','30','-start_number','1',
                        '-i',str(work / '%05d.png'),'-vf',filt,'-an','-c:v','libx264',
                        '-threads','4','-preset','fast','-crf','14','-colorspace','bt709',
                        '-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',
                        '-video_track_timescale','15360','-movie_timescale','48000',
                        '-movflags','+faststart',str(target)],check=True)
        target.replace(out)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('task', choices=['render','encode'])
    p.add_argument('--frames', required=True, type=Path)
    p.add_argument('--out', type=Path)
    p.add_argument('--start', type=int, default=1)
    p.add_argument('--end', type=int, default=N)
    p.add_argument('--dense', action='store_true', help='compatibility flag. Both paths require every native frame')
    a = p.parse_args()
    if a.task == 'render':
        render(a.frames.resolve(), a.start, a.end, a.dense)
    else:
        encode(a.frames.resolve(), a.out.resolve() if a.out else None, a.dense)
