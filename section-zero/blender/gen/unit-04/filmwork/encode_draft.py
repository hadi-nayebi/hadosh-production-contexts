"""Expand held Cycles frames on the original clock and finish a picture-only stream."""
from pathlib import Path
import os, sys, tempfile, subprocess, json
here=Path(__file__).resolve().parent
unit,length,step=map(int,sys.argv[1:4])
dst=here/'export'
dst.mkdir(exist_ok=True)
out=dst/('Picture-%02d.mp4'%unit)
with tempfile.TemporaryDirectory(dir=dst) as folder:
    for i,f in enumerate(range(1,length+1,step),1):
        source=here/'frames'/('%02d'%unit)/('%05d.png'%f)
        if not source.exists() or source.read_bytes()[-8:-4]!=b'IEND':
            raise ValueError('Missing or incomplete frame '+str(f))
        os.symlink(source,Path(folder)/('%05d.png'%i))
    work=Path(folder)/out.name
    vf=f'nlmeans=s=5.5:p=5:r=9,scale=1280:720:flags=lanczos:out_color_matrix=bt709,format=yuv420p,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={length}'
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-filter_threads','4','-framerate',f'30/{step}','-start_number','1','-i',str(Path(folder)/'%05d.png'),'-vf',vf,'-an','-c:v','libx264','-threads','4','-preset','fast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-video_track_timescale','15360','-movie_timescale','48000','-movflags','+faststart',str(work)],check=True)
    v=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json',str(work)]))['streams'][0]
    assert int(v['nb_frames'])==length and v['avg_frame_rate']=='30/1' and v['width']==1280 and v['height']==720,(v,length)
    os.replace(work,out)
    print(out,length,'frames')
