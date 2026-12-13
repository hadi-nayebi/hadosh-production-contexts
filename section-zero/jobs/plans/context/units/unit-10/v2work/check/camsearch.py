import json,sys
sys.argv=['x','q']; exec(open('check/routechk.py').read())
tip=curve('boat',1.0); bd=(tip-curve('boat',0.92)); bd/=np.linalg.norm(bd)
def inframe(eye,tg,lens,p,m=0.06):
    q,z=proj(eye,tg,lens,p); return z>0.2 and m<q[0]<1-m and m<q[1]<1-m
out={}
# P6: low beside boat tip, looking back toward the center
r=[]
for back in (0.6,1.0,1.5):
  for a in np.linspace(-1.2,1.2,9):
    for b in (-0.4,-0.2,0.1,0.3):
      eye=tip+bd*back+side*a+N*b
      for tg in (nd['G'],nd['ideas'],(nd['ideas']+nd['inventions'])/2):
        if not all(inframe(eye,tg,24,p) for p in (tip,nd['inventions'],nd['ideas'])): continue
        w,n=sharp(eye,tg,24); r.append((w,back,round(a,2),b,[round(v,3) for v in tg]))
r.sort(key=lambda x:x[0]); print('P6',r[:4])
r=[]
for t in (1.0,1.15,1.3):
  for a in np.linspace(-2,2,9):
    for b in (-1,-0.5,0,0.5):
      eye=curve('boat',t)+side*a+N*b; tg=nd['inventions']
      d=np.linalg.norm(eye-tg)
      if not(2.2<d<3.8): continue
      if not all(inframe(eye,tg,28,p) for p in (nd['inventions'],nd['ideas'],curve('boat',0.5))): continue
      w,n=sharp(eye,tg,28); r.append((w,t,round(a,2),b,round(d,2)))
r.sort(key=lambda x:x[0]); print('P7',r[:4])
s=[x for x in S if x['panel']==13][0]; base=np.array(s['eye']); tg=np.array(s['target']); r=[]
for a in np.linspace(-1.5,1.5,7):
  for b in np.linspace(-1,1,5):
    eye=base+side*a+N*b; w,n=sharp(eye,tg,s.get('lens',35))
    if n>50 and inframe(eye,tg,s.get('lens',35),nd['ideas']) and inframe(eye,tg,s.get('lens',35),nd['inventions']): r.append((w,round(a,2),round(b,2),n))
r.sort(); print('P13',r[:4])
