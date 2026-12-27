"""Confirm the retained Unit 6 R7 edit and voice on a new standalone review."""
from pathlib import Path
import argparse, hashlib, json, subprocess
import verify
from review06 import LENGTH, FRAMES, POSES, digest, rgb_hash, files

def packet_table(path):
    fields='packet=pts,dts,duration,size,data_hash'
    doc=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries',fields,'-show_data_hash','sha256','-of','json',path]))
    rows=sorted(doc['packets'],key=lambda p:p['pts'])
    assert len(rows)==LENGTH and [r['pts'] for r in rows]==[i*512 for i in range(LENGTH)]
    return rows

def prefix(samples):
    return hashlib.sha256(json.dumps(samples,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def decoded(path):
    data=subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-threads','2',
       '-i',str(path),'-an','-frames:v','2020','-map','0:v:0','-pix_fmt','yuv420p',
       '-c:v','rawvideo','-threads','2','-f','hash','-hash','sha256','-'])
    return data.decode().strip()

def verify_prefix(path,baseline):
    audio=verify.inspect(path,'a',LENGTH)
    packet=packet_table(path)
    doc={'aac':audio,'decoded_first_2020':decoded(path),'first_2020_packets':prefix(packet[:2020]),
         'retained_frames':sum(f<=2085 for f in FRAMES)}
    assert doc['retained_frames']==785
    # PNG and reference MKV compression may differ. Compare decoded RGB.
    with files() as args:
        doc['source_rgb_hash']=rgb_hash(args+['-frames:v',str(doc['retained_frames'])])
    for k,v in doc.items():
        if v!=baseline[k]:
            raise ValueError('Mismatch against the previous cut. Check '+k)
    return {'previous_file_sha256':baseline['previous_file_sha256'],'file_sha256':digest(path),
        'verified_video_packets':2020,'verified_decoded_pictures':2020,
        'first_2020_packets':doc['first_2020_packets'],'decoded_first_2020':doc['decoded_first_2020'],
        'stream_identity':audio,'retained_rgb_pictures':doc['retained_frames']}

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('movie',type=Path)
    cli.add_argument('--report',type=Path)
    args=cli.parse_args()
    root=Path(__file__).resolve().parent.parent
    old=json.loads((root/'checks/prefix-R7.json').read_text())
    text=json.dumps(verify_prefix(args.movie,old),indent=2)+'\n'
    if args.report:args.report.write_text(text)
    print(text)
