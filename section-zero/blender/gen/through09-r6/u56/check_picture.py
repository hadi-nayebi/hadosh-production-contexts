"""Decode every exported picture and check for drops, blank shots or suspicious jumps."""
import sys, pathlib, subprocess as sp,json,hashlib
from PIL import Image
import numpy as np
p=pathlib.Path(__file__).resolve().parent
u=int(sys.argv[1]); movie=pathlib.Path(sys.argv[2]); out=p/'evidence';out.mkdir(exist_ok=True)
expected={5:2808,6:2346}[u];take={5:[1,85,200,240,360,460,480,504,620,800,1030,1213,1460,1680,1885,2100,2240,2400,2494,2508,2528,2530,2540,2545,2570,2600,2630,2670,2710,2760,2800,2808],6:[1,32,140,370,570,625,686,706,750,780,802,825,858,915,1010,1087,1190,1220,1300,1340,1420,1590,1740,1890,1931,1990,2100,2170,2240,2292,2320,2346]}[u]
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,nb_frames,r_frame_rate,width,height,pix_fmt,color_space,duration','-of','json',str(movie)]))
assert len(meta['streams'])==1
s=meta['streams'][0]
assert (s['width'],s['height'],s['pix_fmt'],s['color_space'],s['codec_name'],s['r_frame_rate'])==(1280,720,'yuv420p','bt709','h264','30/1')
assert int(s['nb_frames'])==expected and abs(float(s['duration'])-expected/30.)<1.e-6
dec=sp.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-filter_threads','1','-i',str(movie),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
montage=Image.new('RGB',(1440,1640),(12,26,32))
from PIL import ImageDraw
draw=ImageDraw.Draw(montage)
check={};prev=None;diff={};dark=[];cnt=0
n=1280*720*3
while True:
 block=dec.stdout.read(n)
 if not block:break
 assert len(block)==n
 cnt+=1
 if cnt in take:
  j=take.index(cnt);x=360*(j%4);y=205*(j//4)
  im=Image.frombytes('RGB',(1280,720),block)
  montage.paste(im.resize((336,189),Image.Resampling.LANCZOS),(x+12,y+1))
  draw.text((x+12,y+190),f'{cnt:04d}     {(cnt-1)/30:.3f} s',fill=(255,235,185))
  if cnt in ([85,480,2508,2545,2630,2808] if u==5 else [1,625,750,802,858,1190,1340,1590,1890,2170,2346]):im.save('inspect%d-%d.png'%(u,cnt),compress_level=2)
  check[cnt]=hashlib.sha256(block).hexdigest()
 data=np.frombuffer(block,np.uint8).reshape(720,1280,3)
 small=data[::5,::5,:].astype(np.int16)
 if np.max(small)<95:dark.append(cnt)
 if prev is not None:diff[cnt]=float(np.abs(small-prev).mean())
 prev=small
assert dec.wait()==0 and cnt==expected
montage.save(out/('review0%d.jpg'%u),quality=92,subsampling=0)
report={'filename':movie.name,'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'stream':s,'decoded':cnt,'reviewed_rgb_sha256':check,'dark_sampled_frames':dark,'largest_changes_5px_grid':sorted(diff.items(),key=lambda i:-i[1])[:10]}
(out/('picture0%d.json'%u)).write_text(json.dumps(report,indent=2)+'\n')
print('Decoded',cnt,'dark',dark[:10],'diff',report['largest_changes_5px_grid'])
