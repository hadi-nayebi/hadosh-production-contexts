"""Store lossless RGB poses or restore them at their actual Blender frame numbers."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import tempfile

from cadence07 import frames

FF = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-n', '-threads', '3', '-filter_threads', '2']


def digest(args):
    out = subprocess.check_output(FF + args + ['-an','-pix_fmt','rgb24','-threads','2','-f','framehash','-hash','sha256','-'])
    return [line.split(',')[-1].strip() for line in out.decode().splitlines() if line and not line.startswith('#')]


def link(folder, directory, numbers):
    for index, f in enumerate(numbers,1):
        src = folder / f'{f:05d}.png'
        if not src.is_file():
            raise FileNotFoundError(src)
        (directory / f'{index:05d}.png').symlink_to(src)
    return ['-framerate','30','-start_number','1','-i',str(directory / '%05d.png')]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['pack','restore','verify'])
    parser.add_argument('archive', type=Path)
    parser.add_argument('frames', type=Path, nargs='?')
    args = parser.parse_args()
    path = args.archive.resolve()
    manifest = path.with_suffix('.json')
    numbers = frames()
    mv = ['-i',str(path)]
    if args.action != 'verify':
        if args.frames is None:
            parser.error('Pass the frames directory as the last argument.')
        target = args.frames.resolve()
    if args.action == 'pack':
        if manifest.exists() or path.exists():
            raise FileExistsError(path)
        path.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            seq = link(target, Path(folder), numbers)
            subprocess.run(FF + seq + ['-an','-c:v','libx264rgb','-crf','0','-preset','fast',
                                       '-threads','4','-pix_fmt','rgb24',str(path)], check=True)
            original = digest(seq)
            assert len(original)==len(numbers) and digest(mv)==original
            data = dict(frames=3160,fps=30,width=1280,height=720,
                        rgb24_sha256={str(k):v for k,v in zip(numbers,original)})
            manifest.write_text(json.dumps(data,indent=1)+'\n')
    else:
        data = json.loads(manifest.read_text())
        assert list(map(int,data['rgb24_sha256'])) == numbers
        hashes = list(data['rgb24_sha256'].values())
        assert digest(mv) == hashes
        if args.action == 'restore':
            if target.exists() and any(target.iterdir()):
                raise ValueError('Restore to a fresh directory')
            target.mkdir(exist_ok=True,parents=True)
            with tempfile.TemporaryDirectory(dir=target) as folder:
                work = Path(folder)
                subprocess.run(FF+mv+['-an','-fps_mode','passthrough','-pix_fmt','rgb24',
                                      '-threads','3','-compression_level','2',str(work / '%05d.png')],check=True)
                for index,f in enumerate(numbers,1):
                    (work / f'{index:05d}.png').replace(target / f'{f:05d}.png')
                assert digest(link(target,work,numbers))==hashes
    print(args.action, len(numbers), 'RGB frames verified', hashlib.sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    main()
