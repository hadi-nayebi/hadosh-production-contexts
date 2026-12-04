# From the 8837-frame master run this script with MASTER first.mp4 7957 8023 8077 8837
# Then run with first.mp4 FINAL.mp4 7957 8155 8203 8783 in the same temporary edit directory.
"""Apply one hold trim to a 30 fps Section Zero master, retaining the encoded picture before a known keyframe."""
import subprocess as sp, sys
from pathlib import Path
src, output = map(Path, sys.argv[1:3])
key, start, end, total = map(int, sys.argv[3:])
def run(*args):
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
def count(p):
    return int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(p)]))
assert count(src)==total
run('-i',src,'-map','0:v','-c','copy','-f','segment','-segment_frames',key,'-reset_timestamps','1','v%d.mp4')
assert count('v0.mp4')==key
run('-i','v1.mp4','-vf',f"select='lt(n,{start-key})+gte(n,{end-key})',setpts=N/(30*TB)",'-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','14','-bf','0','-g','30','-video_track_timescale','15360','tail.mp4')
assert count('tail.mp4')==total-key-(end-start)
Path('list.txt').write_text(f"file 'v0.mp4'\nduration {key/30:.9f}\nfile 'tail.mp4'\n")
# Blend the music over 20 ms and keep spoken cue positions frame-accurate.
filt=(f'[1:a]asplit=2[l][r];[l]atrim=end_sample={start*1600},asetpts=PTS-STARTPTS[a];'
      f'[r]atrim=start_sample={end*1600-960}:end_sample={total*1600},asetpts=PTS-STARTPTS[b];'
      '[a][b]acrossfade=ns=960:o=1:c1=tri:c2=tri[m]')
run('-f','concat','-safe','0','-i','list.txt','-i',src,'-filter_complex',filt,'-map','0:v','-map','[m]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',output)
assert count(output)==total-(end-start)
