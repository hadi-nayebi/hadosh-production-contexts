"""cmp.py seg.mp4 first_local_frame : compare rendered seg frames with Cut 16 film Unit 6 frames (yuv luma+chroma mean abs diff)."""
import sys, subprocess as sp, numpy as np
FILM='/home/hatch/workspace/projects/section-zero-blender/cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; OFF=13232
FS=1280*720*3//2
def frames(path, start=None, n=None):
    if start is None: cmd=['ffmpeg','-v','error','-threads','1','-i',path,'-f','rawvideo','-pix_fmt','yuv420p','-']
    else: cmd=['ffmpeg','-v','error','-threads','1','-ss','%.6f'%((start-2)/30),'-i',path,'-vf','select=between(n\\,2\\,%d)'%(n+1),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p','-']
    r=sp.run(cmd,stdout=sp.PIPE,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,FS)
if __name__=='__main__':
    seg=frames(sys.argv[1]); f0=int(sys.argv[2])
    ref=frames(FILM, OFF+f0-1, len(seg))
    for i,(a,b) in enumerate(zip(seg,ref)):
        d=np.abs(a[:1280*720].astype(int)-b[:1280*720]); print(f0+i, round(d.mean(),3), int(d.max()), 'mean', round(a[:921600].mean(),2), round(b[:921600].mean(),2))
