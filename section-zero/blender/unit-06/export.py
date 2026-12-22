"""Run in Blender. Read the actual scene from disk, including local Dope Sheet edits."""
from pathlib import Path
import sys,bpy,os,time,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"unit-05"))
import light
s=bpy.context.scene
r=light.Renderer(s)
a,b=map(int,os.getenv('SLOTS',f'1 {s.frame_end}').split())
out=os.environ.get('CLIP','Unit-06-picture.mp4')
cmd=['ffmpeg','-y','-nostdin','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-framerate',os.getenv('FILM_FPS','30'),'-i','pipe:0','-vf','setsar=0','-c:v','libx264','-preset','fast','-crf','17','-threads','2','-pix_fmt','yuv420p','-video_track_timescale','15360',out]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE);t=time.monotonic()
for f in range(a,b+1):
 s.frame_set(f)
 p.stdin.write(r.render())
 if (f-a)%125==0:print(f,round(time.monotonic()-t,2),flush=True)
p.stdin.close();assert p.wait()==0
r.close()
print('video',out,'seconds',time.monotonic()-t)
