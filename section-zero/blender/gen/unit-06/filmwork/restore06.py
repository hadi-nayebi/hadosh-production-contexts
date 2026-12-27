"""Restore the first 268 approved Unit 6 poses from the lossless RGB master."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
master = root / 'sources/boat-view-R3.mkv'
folder = root / 'frames/06'
expected = 'SHA256=eb2bbe296a1c1d4bdc76e6a91301eea23ea2a039378e74c40c9548a97340bf4e'
ff = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-xerror', '-threads', '2']

def check_rgb(args):
    command = ff + args + ['-c:v','rawvideo','-pix_fmt','rgb24','-threads','1',
                           '-f','hash','-hash','sha256','-']
    if subprocess.check_output(command).decode().strip() != expected:
        raise ValueError('The boat map differs from the approved review.')

if __name__ == '__main__':
    if folder.exists() and any(folder.iterdir()):
        raise FileExistsError('Use an empty render folder. To resume, skip this restore step.')
    check_rgb(['-i', str(master)])
    folder.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=folder.parent) as tmp:
        pattern = str(Path(tmp) / '%05d.png')
        subprocess.run(ff + ['-i',str(master),'-pix_fmt','rgb24','-threads','2',
                             '-fps_mode','passthrough',pattern],check=True)
        check_rgb(['-start_number','1','-i',pattern])
        for i in range(268):
            (Path(tmp)/f'{i+1:05d}.png').rename(folder/f'{1+5*i:05d}.png')
    print('Restored 268 boat poses, through frame 1340.')
