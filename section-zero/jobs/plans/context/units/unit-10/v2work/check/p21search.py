import numpy as np, json
D=json.load(open('data_u10_v2.json')); nd={k:np.array(v['p']) for k,v in D['nodes'].items()}; L={l['name']:l for l in D['leaves']}
I=nd['inventions']; aI=I-nd['ideas']; aI/=np.linalg.norm(aI)
names=[l['name'] for l in D['leaves'] if l['node']=='inventions']; tips={n:np.array(L[n]['tip']) for n in names}
print(names, {n:round(L[n]['R'],2) for n in names})
def proj(eye,target,lens,p):
    f=target-eye; f/=np.linalg.norm(f); u=np.array([0,0,1.]); x=np.cross(f,u); x/=np.linalg.norm(x); y=np.cross(x,f)
    v=p-eye; z=v@f; return np.array([0.5+(v@x)/z*lens/36, 0.5+(v@y)/z*lens/36*16/9]), z, f
res=[]
for d in (4,5,6,7):
  for az in range(0,360,10):
    for el in range(-60,80,10):
      a,e=np.radians(az),np.radians(el); dv=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]); eye=I+d*dv
      o,_,f=proj(eye,I,32,I); ok=True; angs=[]; mins=9e9; deps=[]
      for n in names:
        q,z,_=proj(eye,I,32,tips[n])
        if z<0.3 or not(0.06<q[0]<0.94 and 0.08<q[1]<0.92): ok=False;break
        w=(q-o)*[2048,1152]; mins=min(mins,np.linalg.norm(w)); angs.append(np.degrees(np.arctan2(w[1],w[0]))%360)
        deps.append((tips[n]-I)@f/np.linalg.norm(tips[n]-I))
      if not ok or mins<260: continue
      if np.degrees(np.arccos(abs(dv@aI)))<30: continue
      s=sorted(angs); gaps=[(s[(i+1)%len(s)]-s[i])%360 for i in range(len(s))]
      if max(deps)<0.3 or min(deps)>-0.3: continue   # one toward, one away from viewer
      res.append((round(max(gaps)),round(mins),d,az,el,[round(v,3) for v in eye]))
res.sort(); print(res[:6])
