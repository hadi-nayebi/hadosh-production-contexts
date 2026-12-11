#!/usr/bin/env python3
# J0057 assemble: concat blocks -> loudness -> MP4/MP3, timeline.json, doc HTML
import os, sys, json, subprocess, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spec import *
OUT = os.path.dirname(os.path.abspath(__file__))
FPS, SR = 30, 48000
N = lambda c: subprocess.run(['nice', '-n', '19'] + c, check=True, capture_output=True, text=True)

def frames(mp4):
    return int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries',
                               'stream=nb_read_packets', '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout)
def vt(f): s = f / FPS; return f"{int(s // 60)}:{int(s % 60):02d}"

def main():
    segs, tl, pos = [], [], 0
    for bi in range(len(BLOCKS)):
        names = open(f'{OUT}/blk/b{bi:02d}.txt').read().split()
        start = pos; seginfo = []
        for si, n in enumerate(names):
            fr = frames(f'{OUT}/seg/{n}.mp4')
            wl = os.path.getsize(f'{OUT}/seg/{n}.wav')
            seginfo.append(dict(name=n, start=pos, frames=fr, t=BLOCKS[bi]['segs'][si]['t']))
            segs.append(n); pos += fr
        tl.append(dict(block=bi, name=BLOCKS[bi]['name'], start_f=start, end_f=pos, start=vt(start), segs=seginfo))
    json.dump(tl, open(f'{OUT}/timeline.json', 'w'), indent=1)
    with open(f'{OUT}/concat_v.txt', 'w') as f:
        for n in segs: f.write(f"file 'seg/{n}.mp4'\n")
    with open(f'{OUT}/concat_a.txt', 'w') as f:
        for n in segs: f.write(f"file 'seg/{n}.wav'\n")
    N(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/concat_v.txt', '-c', 'copy', f'{OUT}/v_all.mp4'])
    N(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/concat_a.txt', '-c', 'pcm_s16le', f'{OUT}/a_all.wav'])
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{OUT}/a_all.wav', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); I = float(j['input_i'])
    g = -16.0 - I
    N(['ffmpeg', '-y', '-v', 'error', '-i', f'{OUT}/a_all.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:level=false',
       '-ar', str(SR), '-c:a', 'pcm_s16le', f'{OUT}/a_final.wav'])
    N(['ffmpeg', '-y', '-v', 'error', '-i', f'{OUT}/v_all.mp4', '-i', f'{OUT}/a_final.wav', '-map', '0:v', '-map', '1:a',
       '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
       f'{OUT}/J0057_wording_review_in_context_720p.mp4'])
    N(['ffmpeg', '-y', '-v', 'error', '-i', f'{OUT}/a_final.wav', '-c:a', 'libmp3lame', '-b:a', '160k',
       f'{OUT}/J0057_wording_review_in_context_audio.mp3'])
    print('pre-gain I', I, 'gain', round(g, 2), 'frames', pos, vt(pos))

if __name__ == '__main__':
    main()
