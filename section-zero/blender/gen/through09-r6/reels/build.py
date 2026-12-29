"""Construct lossless review reels while retaining unchanged complete GOPs in the earlier master."""
from pathlib import Path
from dataclasses import dataclass
import os,hashlib,json,subprocess as sp,sys,time
P=Path(__file__).resolve().parent;R=P.parent
sys.path.insert(0,str(R))
MASTER=R/'audio/Original.mp4'
FOURCC='SHA256:fe59bb6c2a020a7569fd75290e34299a1d8c3efe1213174c516677fc7208ae28'
start=[0,1356,4104,8188,10150,13306,15652,18812,22106]
FF=['ffmpeg','-nostdin','-v','error','-xerror','-filter_threads','1','-filter_complex_threads','1','-y','-threads','1']
X264=['-vf','setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-threads','2','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','90000','-movie_timescale','48000','-preset','veryfast','-qp','0']
FMT=['-pix_fmt','yuv420p','-video_size','1280x720','-framerate','30','-f','rawvideo']
def sha(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def info(path):
 return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,profile,level,has_b_frames,codec_type,pix_fmt,width,height,r_frame_rate,avg_frame_rate,time_base,nb_frames,start_pts,duration_ts,extradata_hash,color_space,color_transfer,color_primaries','-show_data_hash','sha256','-of','json',path]))['streams'][0]
def check(path,n):
 q=info(path)
 assert int(q['nb_frames'])==n and q['time_base']=='1/90000' and q['start_pts']==0 and q['duration_ts']==3000*n,(path,q)
 assert q['extradata_hash']==FOURCC and q['has_b_frames']==0,(path,q)
 assert q['width']==1280 and q['height']==720 and q['r_frame_rate']==q['avg_frame_rate']=='30/1'
 assert q['color_space']==q['color_primaries']==q['color_transfer']=='bt709' and q['pix_fmt']=='yuv420p'
def t(i):return f'{i/30:.12f}'
def file_reel(k,src,begin,end):
 n=end-begin
 file=P/(k+'.mp4')
 record=P/(k+'.json')
 tmp=file.with_suffix('.partial.mp4')
 digest=sha(src)if src!=MASTER else 'approved R5'
 if file.exists()and record.exists():
  prev=json.loads(record.read_text())
  assert prev['source']==digest and prev['frames']==n and prev['input_start']==begin and prev['file_sha']==sha(file)
  check(file,n);return file
 log=P/(k+'.raw')
 then=time.time()
 # Hash the actual input YUV in the same process that creates the lossless reel.
 cmd=FF+['-ss',t(begin),'-i',str(src),'-map','0:v:0','-an','-frames:v',str(n)]+X264+[str(tmp),'-map','0:v:0','-an','-frames:v',str(n),'-threads','1','-pix_fmt','yuv420p','-f','hash','-hash','SHA256',str(log)]
 sp.run(cmd,check=True)
 check(tmp,n)
 data=dict(unit=k,file_sha=sha(tmp),source=digest,input_start=begin,frames=n,input_yuv=log.read_text().strip().split('=')[1],bytes=tmp.stat().st_size,filename=src.name)
 record.write_text(json.dumps(data,indent=2)+'\n')
 tmp.replace(file);log.unlink()
 print('REEL',k,n,data['bytes'],round(time.time()-then,2),flush=True)
 return file
def five_six():
 for unit,n in [(5,2808),(6,2346)]:
  src=R/f'u56/Picture-{unit:02}.mp4'
  assert int(info(src)['nb_frames'])==n
  file_reel(f'unit-{unit:02}',src,0,n)
if __name__=='__main__':five_six()
