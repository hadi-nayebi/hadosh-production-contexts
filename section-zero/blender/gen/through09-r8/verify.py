"""Check the exact R8 film, track lengths and release identity. Use Python 3.11 and ffprobe."""
from pathlib import Path
import argparse, json, hashlib, subprocess
ROOT=Path(__file__).resolve().parent

def check(film,kind=None):
    films=json.loads((ROOT/'R8-Assembly.json').read_text())
    with film.open('rb') as f:
        sha=hashlib.file_digest(f,'sha256').hexdigest()
    keys=[k for k in ('solo','review','master') if sha==films[k]['sha256']]
    if len(keys)!=1 or kind and keys[0]!=kind:
        raise SystemExit('Wrong film or revision')
    k=keys[0]
    ref=films[k]
    cmd=['ffprobe','-v','error','-show_streams','-of','json',str(film)]
    streams=json.loads(subprocess.check_output(cmd))['streams']
    v,a=streams
    frames=ref['video_packets']
    samples=ref['audio_samples']
    if (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['time_base'],v['duration_ts'],v['start_pts'],int(v['nb_frames']))!=('h264',1280,720,'30/1','1/90000',frames*3000,0,frames):
        raise SystemExit('Wrong picture clock')
    if samples!=frames*1600 or (a['codec_name'],a['time_base'],a['channels'],a['duration_ts'],a['start_pts'])!=('aac','1/48000',2,samples,0):
        raise SystemExit('Wrong audio clock')
    print(k,frames,samples,sha)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--film',required=True,type=Path)
    p.add_argument('--kind',choices=['master','review','solo'])
    args=p.parse_args()
    check(args.film,args.kind)
