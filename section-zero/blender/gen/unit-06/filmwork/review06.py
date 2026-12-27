"""Render, restore or encode the Unit 6 review on its original 30 fps clock."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
POSES = HERE / 'frames/06'
LENGTH = 2346
RANGES = ((1, 1340, 5), (1341, 1895, 1), (1896, LENGTH, 5))
FRAMES = [f for a, b, step in RANGES for f in range(a, b+1, step)]
PICTURE = HERE / 'export/Picture-06.mp4'
SCENE = HERE / 'unit6-build/Picture-06-GEN.blend'


def render():
    """Resume a matching scene. The approved prefix can be restored beforehand."""
    POSES.mkdir(parents=True, exist_ok=True)
    stamp = POSES / 'source'
    sha = hashlib.sha256(SCENE.read_bytes()).hexdigest()
    if stamp.is_file() and stamp.read_text().split()[0] != sha:
        raise RuntimeError('Use a fresh frame folder for a different scene.')
    stamp.write_text(sha + '  unit6-build/Picture-06-GEN.blend\n')
    for a, b, stride in RANGES:
        for f in range(a, b+1, 150*stride):
            end = min(b, f+150*stride-1)
            subprocess.run(['bash', 'blenderjob', str(SCENE), '-P', 'draft.py', '--',
                            '6', str(f), str(end), str(stride)], cwd=HERE, check=True)


def restore():
    """Expand the lossless picture reference in a new frame folder."""
    master = HERE.parent / 'checks/Unit-06-R6-poses.mkv'
    if POSES.is_dir() and any(POSES.iterdir()):
        raise FileExistsError('Restore only into an empty frame folder.')
    POSES.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=POSES.parent) as tmp:
        subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-threads','2',
                        '-i', str(master), '-an', '-fps_mode','passthrough', '-pix_fmt',
                        'rgb24', '-threads','2', '-start_number','1', str(Path(tmp)/'%05d.png')], check=True)
        files = sorted(Path(tmp).glob('*.png'))
        if len(files) != len(FRAMES):
            raise ValueError('Incomplete picture reference.')
        for frame, src in zip(FRAMES, files):
            src.rename(POSES / f'{frame:05d}.png')


def picture(f, timeout):
    path = POSES / f'{f:05d}.png'
    deadline = time.monotonic() + timeout
    while True:
        data = path.read_bytes() if path.is_file() else b''
        if len(data)>200 and data[-8:-4] == b'IEND':
            return data
        if time.monotonic() >= deadline:
            raise ValueError(f'Missing or incomplete frame {f}')
        time.sleep(.5)


def encode(out=PICTURE, wait=0):
    """Assign each pose its exact presentation time before filling held intervals."""
    starts = [a-1 for a,b,stride in RANGES]
    counts = [len(range(a,b+1,stride)) for a,b,stride in RANGES]
    at = 0
    exprs = []
    for start, count, (_,_,stride) in zip(starts, counts, RANGES):
        exprs.append((at+count, f'{start}+(N-{at})*{stride}'))
        at += count
    clock = exprs[-1][1]
    for stop, expr in reversed(exprs[:-1]):
        clock = f'if(lt(N,{stop}),{expr},{clock})'
    vf = ("nlmeans=s=4:p=5:r=9,scale=1280:720:flags=lanczos:out_color_matrix=bt709,"
          f"format=yuv420p,setpts='{clock}',fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={LENGTH}")
    hashes = {}
    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        scratch = Path(tmp)/out.name
        cmd = ['ffmpeg','-nostdin','-loglevel','error','-xerror','-filter_threads','4',
               '-f','image2pipe','-framerate','30','-vcodec','png','-i','pipe:0',
               '-vf',vf,'-an','-c:v','libx264','-threads','4','-preset','fast',
               '-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
               '-pix_fmt','yuv420p','-video_track_timescale','15360','-movie_timescale','48000',
               '-movflags','+faststart',str(scratch)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
            for f in FRAMES:
                png = picture(f,wait)
                encoder.stdin.write(png)
                hashes[str(f)] = hashlib.sha256(png).hexdigest()
                if f%100 == 1:
                    print('Encoded through frame',f,flush=True)
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError('Encoding failed.')
        v = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                                                '-of','json',str(scratch)]))['streams'][0]
        if (int(v['nb_frames']),v['avg_frame_rate'],v['width'],v['height']) != (LENGTH,'30/1',1280,720):
            raise RuntimeError('Incorrect frame count, timing or dimensions.')
        os.replace(scratch,out)
    return hashes


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=('render','restore','encode'))
    action = cli.parse_args().action
    if action == 'render':
        render()
    elif action == 'restore':
        restore()
    else:
        encode()
