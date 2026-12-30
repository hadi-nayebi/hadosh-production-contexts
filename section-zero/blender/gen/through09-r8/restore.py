"""Mux the eighteen verified R7 picture intervals and the revised R8 listening track."""
from pathlib import Path
import hashlib,json,subprocess,tempfile
root=Path(__file__).resolve().parent
for row in (root/'CONTENTS.sha256').read_text().splitlines():
 h,key=row.split('  ',1)
 if hashlib.sha256((root/key).read_bytes()).hexdigest()!=h:raise ValueError(key)
lines=['ffconcat version 1.0']
for p in json.loads((root/'picture.json').read_text()):
 lines.extend(["file 'pictures09/%05d.mp4'"%p['first'],f"duration {(p['last']+1-p['first'])/30:.9f}"])
with tempfile.NamedTemporaryFile('w',suffix='.ffconcat',dir=root) as f:
 f.write('\n'.join(lines)+'\n');f.flush()
 subprocess.run(['ffmpeg','-v','error','-nostdin','-xerror','-n','-copyts','-f','concat','-safe','0','-auto_convert','0','-i',f.name,'-i','u9/Monitor.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-metadata','title=Direction · 9 · Language space','-video_track_timescale','90000','-movie_timescale','48000','-avoid_negative_ts','disabled','-movflags','+faststart','Direction-Unit-09-R8.mp4'],cwd=root,check=True)
