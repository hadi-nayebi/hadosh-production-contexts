import subprocess as sp, numpy as np, json
def frs(p,idx):
    sel='+'.join(f'eq(n\\,{i})' for i in idx)
    o=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-i',p,'-an','-vf',f'select={sel}','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(o,np.uint8).reshape(-1,720,1280,3).astype(float)
c16='cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; c15='cut15-build/out/Direction-Units-01-06-Cut-15.mp4'
idx=[600,1354,1355,1356,1357,2000,4102,4103,4104,4105,6000,8248,8249,9000,10156,10157,12000,13231,13232,14000]
a=frs(c16,idx); b=frs(c15,idx); out={}
for k,i in enumerate(idx): out[i+1]=dict(signed=round((a[k]-b[k]).mean(),3),abs=round(np.abs(a[k]-b[k]).mean(),3),mean16=round(a[k].mean(),2),mean15=round(b[k].mean(),2))
for k,v in out.items(): print(k,v)
seams={}
for name,(x,y) in {'1-2':(1355,1356),'2-3':(4103,4104),'3-4':(8248,8249),'4-5':(10156,10157),'5-6':(13231,13232)}.items():
    i,j=idx.index(x),idx.index(y)
    seams[name]=dict(c16=round(abs(a[j].mean()-a[i].mean()),3),c15=round(abs(b[j].mean()-b[i].mean()),3))
print(seams); json.dump(dict(frames=out,seams=seams),open('cut16-build/logs/tone_compare.json','w'),indent=1)
