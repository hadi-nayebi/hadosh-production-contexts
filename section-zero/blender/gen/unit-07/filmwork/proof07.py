"""Verify every production picture at the native size against its decoded frame.

Run once with --record in a new location to establish a trusted manifest.
Without --record, a render must match that manifest at every supplied index.
"""
import argparse, json, subprocess, struct, tempfile
from pathlib import Path
from cadence07 import frames

def native(path):
    with path.open('rb') as f:
        header=f.read(33)
    if header[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>IIBB', header[16:26])!=(1280,720,8,2):
        raise ValueError('Expected native RGB8 at 1280 x 720: '+str(path))
def digest(lookup):
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-filter_threads','1',
         '-framerate','30','-start_number','1','-i',str(lookup/'%05d.png'),'-an',
         '-pix_fmt','rgb24','-threads','2','-f','framehash','-hash','sha256','-']
    lines=subprocess.check_output(cmd,text=True).splitlines()
    return [r.split(',')[-1].strip() for r in lines if r and not r.startswith('#')]
def check(ok,msg):
    if not ok:raise ValueError(msg)
def run(paths,report,record=False):
    requested=sorted(int(p.stem)for p in paths.glob('[0-9][0-9][0-9][0-9][0-9].png'))
    check(bool(requested),'No frames')
    if record:
        check(not report.exists(),'A reference is already present')
        check(requested==frames()==list(range(1,2561)),'Wrong production frame numbers')
    with tempfile.TemporaryDirectory() as temp:
        temp=Path(temp)
        for j,i in enumerate(requested,1):
            p=paths/f'{i:05d}.png'
            native(p)
            (temp/f'{j:05d}.png').symlink_to(p.resolve())
        result=digest(temp)
    check(len(result)==len(requested),'Incorrect decoded frame count')
    hashes=dict(zip(map(str,requested),result,strict=True))
    if record:
        report.write_text(json.dumps(dict(fps=30,frames=len(result),resolution=[1280,720],distinct_rgb_frames=len(set(result)),rgb24_sha256=hashes),indent=1)+'\n')
    else:
        ref=json.loads(report.read_text())['rgb24_sha256']
        wrong=[n for n,v in hashes.items() if ref.get(n)!=v]
        check(not wrong,'RGB mismatch at frames '+str(wrong[:40]))
    print('RGB verified',len(requested),requested[:3],requested[-3:])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('frames',type=Path)
    p.add_argument('manifest',type=Path)
    p.add_argument('--record',action='store_true')
    args=p.parse_args()
    run(args.frames,args.manifest,args.record)
