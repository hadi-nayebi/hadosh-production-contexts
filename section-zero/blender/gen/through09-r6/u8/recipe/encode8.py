"""Validate a rendered interval, encode the mute review splice and decode every frame."""
from pathlib import Path
import hashlib,json,subprocess,sys,os
def sha(p):
 with open(p,'rb') as file:return hashlib.file_digest(file,'sha256').hexdigest()
def encode(dst,a,b):
 stem=f'{a:05d}-{b:05d}'
 cache=dst/stem
 digest=dst/(stem+'.render.sha256')
 path=dst/(stem+'.mp4')
 part=dst/(stem+'.part.mp4')
 assert not path.exists()
 expected={n:h for h,n in [row.split() for row in digest.read_text().splitlines()]}
 assert len(expected)==b-a+1
 for f in range(a,b+1):
  p=cache/('%05d.png'%f)
  assert expected[p.name]==sha(p)
 cmd=['ffmpeg','-v','error','-nostdin','-y','-threads','1','-framerate','30','-start_number',str(a),'-i',str(cache/'%05d.png'),'-frames:v',str(b-a+1),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-crf','15','-preset','medium','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movie_timescale','48000','-movflags','+faststart','-an',str(part)]
 subprocess.run(cmd,check=True)
 item=json.loads(subprocess.check_output(['ffprobe','-v','error','-threads','1','-count_frames','-show_streams','-of','json',str(part)]))['streams']
 assert len(item)==1
 v=item[0]
 assert (v['width'],v['height'],v['avg_frame_rate'],v['color_space'],v['pix_fmt'],int(v['nb_read_frames']))==(1280,720,'30/1','bt709','yuv420p',b-a+1)
 subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-i',str(part),'-f','null','-'],check=True)
 part.rename(path)
 print('INTERVAL',path,sha(path),flush=True)

if __name__=='__main__':
 d,pos=sys.argv[1:]
 segments=[(179,315),(821,914),(2396,2470),(2982,3086)]
 encode(Path(d).resolve(),*segments[int(pos)-1])
