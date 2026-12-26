import subprocess,numpy as np,sys
src,out=sys.argv[1],sys.argv[2]
W,H=320,180
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-vf',f'scale={W}:{H}','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.uint8).reshape(-1,H,W)
np.save(out,a); print(a.shape)
