"""Prove each pause edit point is a true still in the source picture (Cut 16 film, Unit 3 = film frames +4104):
frames P .. P+|d|+1 (trim) or P, P+1 (hold) must be pixel-identical within encoding noise (no pixel > 6/255 at 640x360)."""
import subprocess as sp, numpy as np, json
FILM='/home/hatch/workspace/projects/section-zero-blender/cut16-build/out/Direction-Units-01-06-Cut-16.mp4'
PAUSES=[(420,-9),(855,-12),(1098,11),(1648,-10),(3235,-8),(3480,-16),(4070,-17)]
W,H=640,360; out=[]
for p,d in PAUSES:
    a=p-1; b=p+abs(d)+2 if d<0 else p+2      # one frame margin each side
    raw=sp.run(['ffmpeg','-v','error','-ss','%.5f'%((4104+a-1-1)/30),'-i',FILM,'-vf','select=between(n\\,1\\,%d),scale=%d:%d,format=gray'%(b-a+1,W,H),'-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE,check=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W).astype(int)
    dif=[int((np.abs(fr[i]-fr[i-1])>6).sum()) for i in range(1,len(fr))]
    out.append(dict(after=p,delta=d,frames='%d-%d'%(a,b),changed_px=dif,still=max(dif)==0))
    print(p,d,len(fr),dif)
json.dump(out,open('logs/still_check.json','w'),indent=1)
