"""Rebuild the Unit 6 R8 picture from its editable scene and locked Unit 6 source."""
from contextlib import contextmanager
from pathlib import Path
import argparse, hashlib, json, os, struct, subprocess, tempfile

ROOT = Path(__file__).resolve().parent
SCENE = ROOT / 'unit6-build/Picture-06-GEN.blend'
BASE = ROOT / 'sources/Picture-06-R6.mp4'
REFERENCE = ROOT.parent / 'checks/Unit-06-R8-revisions.mkv'
CHECK = ROOT.parent / 'checks/native-reference.json'
POSES = ROOT / 'frames/06'
PICTURE = ROOT / 'export/Picture-06.mp4'
LENGTH = 2346
RANGES = ((56,410),(976,1340),(2021,LENGTH))
FRAMES = tuple(f for a,b in RANGES for f in range(a,b+1))
REVISED = set(FRAMES)
assert len(REVISED)==len(FRAMES)==1046
WIDTH, HEIGHT = 1280,720
YUV = WIDTH*HEIGHT*3//2
SOURCE_SHA = '9aacac16943cc0629154ffefb050264f93f9520bc69bf445e478179a92b5be71'
FF = ['ffmpeg','-nostdin','-v','error','-xerror','-n','-threads','2','-filter_threads','2']


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as src:
        for part in iter(lambda:src.read(1<<20),b''):
            h.update(part)
    return h.hexdigest()


def frame(f):
    return POSES / f'{f:05d}.png'


def native(path):
    with path.open('rb') as src:
        buf=src.read(26)
        src.seek(-8,2)
        tail=src.read(4)
    if len(buf)!=26 or buf[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>IIBB',buf[16:])!=(WIDTH,HEIGHT,8,2) or tail!=b'IEND':
        raise ValueError(f'Expected complete native 1280 by 720 RGB frame at {path}')


def render():
    POSES.mkdir(parents=True,exist_ok=True)
    stamp=POSES/'source'
    sha=digest(SCENE)
    if any(POSES.glob('*.png')) and (not stamp.is_file() or stamp.read_text().split()[0]!=sha):
        raise ValueError('Start a fresh frame directory for a different scene.')
    stamp.write_text(sha+'  unit6-build/Picture-06-GEN.blend\n')
    env=dict(os.environ,SIZE='100',SAMPLES='3')
    env.setdefault('THREADS','4')
    for a,b in RANGES:
        pending=[]
        for f in range(a,b+1):
            if frame(f).exists():
                native(frame(f))
            else:
                pending.append(str(f))
        if pending:
            subprocess.run(['bash','blenderjob',str(SCENE),'-P','native06.py','--',str(POSES),*pending],
                           cwd=ROOT,env=env,check=True)


@contextmanager
def files():
    """Present the new native renders to FFmpeg consecutively, in their real shot order."""
    with tempfile.TemporaryDirectory() as temp:
        work=Path(temp)
        for i,f in enumerate(FRAMES,1):
            source=frame(f)
            native(source)
            (work/f'{i:05d}.png').symlink_to(source.resolve())
        yield ['-framerate','30','-start_number','1','-i',str(work/'%05d.png')]


def rgb_hash(source):
    return subprocess.check_output(FF+source+['-map','0:v:0','-an','-fps_mode','passthrough',
        '-pix_fmt','rgb24','-c:v','rawvideo','-threads','1','-f','hash','-hash','sha256','-']).decode().strip()


def archive():
    if digest(SCENE)!=(POSES/'source').read_text().split()[0]:
        raise ValueError('The render folder belongs to a different source scene.')
    REFERENCE.parent.mkdir(exist_ok=True,parents=True)
    with files() as args, tempfile.TemporaryDirectory(dir=REFERENCE.parent) as tmp:
        target=Path(tmp)/REFERENCE.name
        plain=rgb_hash(args)
        subprocess.run(FF+args+['-an','-c:v','libx264rgb','-threads','3','-crf','0','-preset','fast',
                       '-pix_fmt','rgb24','-fps_mode','passthrough',str(target)],check=True)
        if rgb_hash(['-i',str(target)])!=plain:
            raise ValueError('The lossless archive changed the rendered RGB planes.')
        target.replace(REFERENCE)
    doc=dict(frame_ranges=RANGES,native_frames=len(FRAMES),source_frames=LENGTH-len(FRAMES),
             r7_native_frames=sum(f<=2085 for f in FRAMES),r8_native_frames=sum(f>2085 for f in FRAMES),
             scene_sha256=digest(SCENE),reference_sha256=digest(REFERENCE),rgb24=plain,
             size=[WIDTH,HEIGHT],samples=3,engine='Cycles',source_picture_sha256=digest(BASE))
    CHECK.write_text(json.dumps(doc,indent=2)+'\n')
    print(json.dumps(doc,indent=2))


def restore():
    """Use the exact RGB pictures approved for this cut."""
    record=json.loads(CHECK.read_text())
    if digest(REFERENCE)!=record['reference_sha256'] or digest(SCENE)!=record['scene_sha256']:
        raise ValueError('The reviewed picture reference and source scene must match.')
    if POSES.exists() and any(POSES.iterdir()):
        raise FileExistsError('Restore only into an empty frame directory.')
    POSES.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=POSES.parent) as temp:
        pattern=str(Path(temp)/'%05d.png')
        subprocess.run(FF+['-i',str(REFERENCE),'-an','-pix_fmt','rgb24','-threads','2',
                       '-fps_mode','passthrough','-start_number','1',pattern],check=True)
        poses=sorted(Path(temp).glob('*.png'))
        if len(poses)!=len(FRAMES) or rgb_hash(['-framerate','30','-start_number','1','-i',pattern])!=record['rgb24']:
            raise ValueError('The restored RGB frames differ from the reviewed source.')
        for f,p in zip(FRAMES,poses):
            native(p)
            p.replace(frame(f))
    (POSES/'source').write_text(digest(SCENE)+'  unit6-build/Picture-06-GEN.blend\n')
    print('Reconstructed',len(FRAMES),'native frames. RGB verification passed.')


@contextmanager
def decoded(args):
    cmd=FF+args+['-map','0:v:0','-an','-c:v','rawvideo','-threads','1','-pix_fmt','yuv420p',
                 '-fps_mode','passthrough','-f','rawvideo','pipe:1']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as pipe:
        try:
            yield pipe.stdout
            if pipe.stdout.read(1) or pipe.wait()!=0:
                raise RuntimeError('Unexpected extra frames or decode failure.')
        finally:
            if pipe.poll() is None:
                pipe.terminate()


def packet(src,f):
    frame_data=src.read(YUV)
    if len(frame_data)!=YUV:
        raise RuntimeError(f'Incomplete decoded picture at frame {f}')
    return frame_data


def sequence():
    """Emit every original YUV sample or a single full-size render at that frame."""
    if digest(BASE)!=SOURCE_SHA:
        raise ValueError('The original Unit 6 picture track has changed.')
    # Identical to Unit 7. iw and ih preserve the native dimensions.
    filt='scale=iw:ih:out_color_matrix=bt709,setsar=1,format=yuv420p'
    with files() as args, decoded(args+['-vf',filt]) as fresh, decoded(['-i',str(BASE)]) as old:
        for f in range(1,LENGTH+1):
            original=packet(old,f)
            yield f,packet(fresh,f) if f in REVISED else original


def encode():
    PICTURE.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=PICTURE.parent) as temp:
        target=Path(temp)/PICTURE.name
        cmd=FF+['-f','rawvideo','-pix_fmt','yuv420p','-video_size',f'{WIDTH}x{HEIGHT}',
                '-framerate','30','-i','pipe:0','-vf','setsar=1','-an','-c:v','libx264',
                '-threads','4','-preset','fast','-crf','14','-colorspace','bt709',
                '-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',
                '-video_track_timescale','15360','-movie_timescale','48000',
                '-movflags','+faststart',str(target)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as pipe:
            for f,data in sequence():
                pipe.stdin.write(data)
                if f%250==0:print('Encoded',f,flush=True)
            pipe.stdin.close()
            if pipe.wait()!=0:raise RuntimeError('H.264 encode failed.')
        v=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                     '-of','json',str(target)]))['streams'][0]
        if (int(v['nb_frames']),v['avg_frame_rate'],v['width'],v['height'])!=(LENGTH,'30/1',WIDTH,HEIGHT):
            raise RuntimeError('Incorrect frame count, timing or dimensions.')
        target.replace(PICTURE)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    tasks={'render':render,'restore':restore,'archive':archive,'encode':encode}
    cli.add_argument('action',choices=tasks)
    tasks[cli.parse_args().action]()
