"""Local entry point for standalone Unit 9. Blender 4.3.2, FFmpeg, Python 3.11+."""
from pathlib import Path
import os,sys,json,subprocess,hashlib,argparse
P=Path(__file__).resolve().parent
wd=P/'filmwork'; blend=wd/'unit9-final/Picture-09-GEN.blend'; audio=wd/'audio/Unit-09.wav'
def sha(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def blender(script,*rest,empty=False):
 os.environ.setdefault('MALLOC_CONF','dirty_decay_ms:80,muzzy_decay_ms:80,narenas:3')
 cmd=[os.getenv('BLENDER','blender'),'-b','--factory-startup','--disable-autoexec']
 if not empty:cmd.append(str(blend))
 cmd.extend(['--python-exit-code','1','-t',os.getenv('THREADS','8'),'-P',str(script)])
 if rest:cmd+=['--',*map(str,rest)]
 subprocess.run(cmd,check=True,cwd=wd)
def info():return json.loads((wd/'unit9-build/spec/timing.json').read_text())
def mux(frames,out):
 t=info();count=t['frames'];fps=t['fps']
 assert t['samples']==count*1600 and fps==30
 import render_stamp09 as stamp
 from assemble09 import movie
 if stamp.verify(frames)['SIZE']!=100:raise ValueError('Use full-size stills')
 inputs=stamp.digest(frames/'render-inputs.json')
 numbers={p.name for p in frames.glob('*.png') if p.stem.isdigit()}
 if numbers!={f'{i:05d}.png' for i in range(1,count+1)}:
  raise ValueError('Missing or extra stills for the current timeline')
 for i in range(1,count+1):
  p=frames/f'{i:05d}.png'
  if not stamp.intact(p,i,inputs):raise ValueError('Unverified still '+p.name)
 if out.exists():raise FileExistsError(out)
 out.parent.mkdir(parents=True,exist_ok=True)
 cmd=['ffmpeg','-v','error','-xerror','-nostdin','-n','-framerate',str(fps),'-start_number','1','-t',str(count/fps),'-i',str(frames/'%05d.png'),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','6','-crf','15','-preset','medium','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-ar','48000','-ac','2','-b:a','320k','-movie_timescale','48000','-movflags','+faststart','-metadata','title=Direction · Unit 9 · Language space',str(out)]
 subprocess.run(cmd,check=True)
 movie(out,count)
 print('Review',out,sha(out))
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 sub=parser.add_subparsers(dest='action',required=True)
 for name in ['build','audit','export','handoff']:sub.add_parser(name)
 for name in ['render','edit-test','encode']:
  cmd=sub.add_parser(name);cmd.add_argument('directory',type=Path)
  if name=='render':cmd.add_argument('poses',nargs='*',default=['1:'])
  if name=='encode':cmd.add_argument('output',type=Path)
 a=parser.parse_args();action=a.action
 if action=='build':
  blender(wd/'build09.py',empty=True)
 elif action=='render':blender(wd/'render09.py',a.directory.resolve(),*a.poses)
 elif action=='edit-test':blender(P/'edit_test.py',a.directory.resolve())
 elif action=='audit':blender(wd/'check09.py','--require-audio')
 elif action=='export':blender(P/'continuity.py','--write')
 elif action=='handoff':blender(P/'continuity.py','--verify')
 elif action=='encode':mux(a.directory.resolve(),a.output.resolve())
if __name__=='__main__':main()

