import json,subprocess,numpy as np
R='/home/hatch/workspace/section-zero/polish/push/section-zero/muse-polish/system/scenes/'
d=json.load(open('../work/scene_v18.json'));A=d['assets'];A=A if isinstance(A,dict) else {a['id']:a for a in A}
V=[c for c in d['audio'] if c['id'].startswith(('voice','take','line'))]
V.sort(key=lambda c:c['time'][0]);out=[]
def act(c):
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',R+A[c['asset']]['src'],'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,dtype=np.float32)
    h=160;e=np.array([np.sqrt(np.mean(y[i:i+h]**2)) for i in range(0,len(y)-h,h)])
    thr=max(e.max()*0.03,1e-4);on=np.where(e>thr)[0];ss=c.get('sourceStart',0)
    t0=c['time'][0]-ss; s=t0+on[0]*0.01; en=t0+on[-1]*0.01
    return max(s,c['time'][0]),min(en,c['time'][1])
P=None
for c in V:
    s,e=act(c)
    if P and s<P[2]: out.append((P[0],c['id'],round(P[2],3),round(s,3),round(P[2]-s,3)))
    P=(c['id'],s,e)
print('speech overlaps:',out)
json.dump(out,open('voice_overlap.json','w'))
