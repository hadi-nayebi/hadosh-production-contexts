import subprocess as sp, numpy as np
W,H=1280,720
def frames(path,start,n):
    # start: 0-based frame index
    out=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',path,'-vf',f'select=between(n\\,{start}\\,{start+n-1})','-fps_mode','passthrough','-frames:v',str(n),'-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(out,np.uint8).reshape(-1,H,W,3).astype(float)
c14='cut14-build/out/Direction-Units-01-06-Cut-14.mp4'; c15='cut15-build/out/Direction-Units-01-06-Cut-15.mp4'
u2f='unit2-final/Unit-02-FINAL.mp4'; u2c14='cut14-build/out/Direction-02-Cut-14.mp4'
a=frames(u2f,2744,4); b=frames(u2c14,2778,4)
print('U2 FINAL last4 vs C14 U2 last4 meandiff',[round(np.abs(x-y).mean(),2) for x,y in zip(a,b)],'signed',[round((x-y).mean(),2) for x,y in zip(a,b)])
print('U2FINAL last mean',a[-1].mean(axis=(0,1)).round(2),'C14U2 last mean',b[-1].mean(axis=(0,1)).round(2))
u3_14=frames(c14,4200,3); u3_15=frames(c15,4166,3)
print('U3 first mean c14',u3_14[0].mean(axis=(0,1)).round(2),'c15',u3_15[0].mean(axis=(0,1)).round(2))
l15=frames(c15,4100,6)
print('c15 4101..4106 means',[x.mean().round(2) for x in l15])
l14=frames(c14,4196,6)
print('c14 4197..4202 means',[x.mean().round(2) for x in l14])
# where does U2 FINAL tone differ from C14 U2: sample frames
for f in (2400,2500,2600,2700):
    x=frames(u2f,f,1)[0]; y=frames(u2c14,f+34,1)[0]
    print('U2 local',f,'vs c14',f+34,'signed diff',round((x-y).mean(),2),'abs',round(np.abs(x-y).mean(),2))
