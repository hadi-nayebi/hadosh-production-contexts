import subprocess as sp, numpy as np
V1='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4'
FILM='/home/hatch/workspace/projects/section-zero-blender/cut16-build/out/Direction-Units-01-06-Cut-16.mp4'
U5START=10157  # 0-based film frame of Unit 5 frame 1 in Cut 16
W,H=1280,720
def read(path,first,n,offset=0):
    """first = 1-based frame number within clip (offset = 0-based start of clip in file)"""
    idx=offset+first-1
    cmd=['ffmpeg','-v','error','-threads','1','-ss','%.5f'%(idx/30),'-i',path,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-']
    b=sp.run(cmd,capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,H,W,3)
def v1(first,n): return read(V1,first,n)
def c16(first,n): return read(FILM,first,n,U5START)
def o2n(f): return f+(6 if f>821 else 0)+(4 if f>1439 else 0)
def lum(c):
    c=np.asarray(c,float)/255; c=np.where(c<=0.03928,c/12.92,((c+0.055)/1.055)**2.4); return c@[0.2126,0.7152,0.0722]
def cr(a,b):
    la,lb=lum(a),lum(b); return (max(la,lb)+0.05)/(min(la,lb)+0.05)
