"""Produce a phone copy from an audited full master, retaining its exact AAC."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess as sp
import tempfile

from assemble09 import encode, frames09, movie, probe
from prepare_through08 import frames as picture_hashes
from cumulative_audio import FF, SPF, SRC, check_clock, digest, need, packets

LIMIT = 100*1024**2

def bitrate(frames,audio_size):
    # Reserve space for the sample tables, headers and rate control tolerance.
    usable = LIMIT-2*1024**2-audio_size
    need(usable>0 and frames>0, 'Review the upload budget')
    return usable*8*30//frames

def compare(master,copy,frames):
    data = sp.check_output([*FF,'-i',master,'-threads','2','-i',copy,
                            '-filter_complex','[0:v:0][1:v:0]ssim=stats_file=-:shortest=1[check]',
                            '-map','[check]','-an','-f','null','-'])
    scores = []
    for line in data.splitlines():
        entry = re.search(rb'n:\s*(\d+)\s+Y:\s*([0-9.-]+)',line)
        if not entry:
            continue
        index = int(entry[1])
        value = float(entry[2])
        need(index == len(scores)+1 and math.isfinite(value), 'Missing frame comparison')
        scores.append(value)
    need(len(scores)==frames,'Short phone copy or failed comparison')
    # Rank the weakest pictures for inspection. This metric cannot approve a lesson.
    worst = sorted(range(frames),key=scores.__getitem__)[:12]
    return dict(mean_luma_ssim=sum(scores)/frames,
                inspect_frames_1_based=[(i+1,scores[i]) for i in worst])

def encode_phone(master,out,root,rate):
    """Keep the two-pass encoding settings identical in the motion test and film."""
    base = ['-i',master,'-map','0:v:0','-fps_mode','cfr','-r:v','30','-c:v','libx264','-threads','4','-preset','slow',
            '-b:v',str(rate),'-profile:v','high','-level:v','3.1','-pix_fmt','yuv420p',
            '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
            '-passlogfile',root/'x264']
    encode(*base,'-pass','1','-an','-f','null','-')
    encode(*base,'-pass','2','-map','0:a:0','-c:a','copy','-movie_timescale','48000',
           '-video_track_timescale','90000','-avoid_negative_ts','disabled','-movflags','+faststart',out)

def build(master,pictures,sound,stage):
    picture = json.loads(pictures.read_text())
    audio = json.loads(sound.read_text())
    frames = SRC//SPF + frames09()
    total = frames*SPF
    source = digest(master)
    need(picture['master_sha256']==source==audio['output_sha256'], 'Use both full master audits')
    need(picture['joined_frames_verified']==frames==audio['frames'], 'Master frame count mismatch')
    need(audio['packet_identity_verified'] and audio['pcm_identity_verified'], 'Check cumulative audio')
    movie(master,frames)
    check_clock(master,total)
    stage.mkdir(parents=True,exist_ok=False)
    dest = stage/'Direction-Units-01-09-R3-Review.mp4'
    with tempfile.TemporaryDirectory(dir=stage) as tmp:
        root = Path(tmp)
        out = root/dest.name
        adts = root/'size.aac'
        encode('-i',master,'-map','0:a:0','-c:a','copy','-f','adts',adts)
        rate = bitrate(frames,adts.stat().st_size)
        encode_phone(master,out,root,rate)
        movie(out,frames)
        check_clock(out,total)
        v = probe(out,'v:0')
        need((v['codec_name'],v['profile'],v['pix_fmt'],v['level'])==('h264','High','yuv420p',31),'Wrong phone profile')
        need(len(picture_hashes(out))==frames,'Phone clock or frame count changed')
        need(out.stat().st_size <= LIMIT,'Review copy exceeds upload limit')
        need(packets(out,total)==packets(master,total),'AAC packets or timestamps changed')
        sp.run([*FF,'-i',out,'-map','0:a:0','-f','null','-'],check=True)
        report = dict(master_sha256=source,review_sha256=digest(out),frames=frames,stereo_samples=total,
                      bytes=out.stat().st_size,video_bps=rate,**compare(master,out,frames))
        out.rename(dest)
    (stage/'review.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for k in ('master','pictures','sound','stage'):
        p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
