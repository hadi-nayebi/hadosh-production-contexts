"""Landmark comparison old vs new exposure. Usage: landmarks.py OLD NEW OUTPNG LABEL"""
import sys,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
old,new,outp,label=sys.argv[1:5]
A=np.asarray(Image.open(old).convert('RGB')).astype(float)
B=np.asarray(Image.open(new).convert('RGB')).astype(float)
def phase(a,b):
    a=a.mean(2);b=b.mean(2);a-=a.mean();b-=b.mean()
    F=np.fft.fft2(a)*np.conj(np.fft.fft2(b));R=np.fft.ifft2(F/(abs(F)+1e-9)).real
    y,x=np.unravel_index(R.argmax(),R.shape)
    if y>R.shape[0]//2:y-=R.shape[0]
    if x>R.shape[1]//2:x-=R.shape[1]
    return int(x),int(y),float(R.max())
res={}
# background regions (left window column, right shelves), shift of whole image
for name,(x0,y0,x1,y1) in {'bg_left':(0,0,240,600),'bg_right':(1000,0,1280,600),'full':(0,0,1280,720)}.items():
    res[name]=phase(A[y0:y1,x0:x1],B[y0:y1,x0:x1])
# cream viewfinder corners: bright cream thin strokes in the four corner zones
def corner_pts(I):
    pts={}
    cream=(I[:,:,0]>215)&(I[:,:,1]>200)&(I[:,:,2]>150)&(I[:,:,2]<235)
    for nm,(x0,y0,x1,y1) in {'TL':(40,30,200,140),'TR':(1080,30,1240,140),'BL':(40,560,200,700),'BR':(1080,560,1240,700)}.items():
        ys,xs=np.nonzero(cream[y0:y1,x0:x1])
        if len(xs)<20: pts[nm]=None;continue
        # outermost corner of the L
        px = xs.min()+x0 if nm in('TL','BL') else xs.max()+x0
        py = ys.min()+y0 if nm in('TL','TR') else ys.max()+y0
        pts[nm]=(int(px),int(py))
    return pts
ca,cb=corner_pts(A),corner_pts(B)
res['corners_old'],res['corners_new']=ca,cb
def sep(c):
    if None in c.values():return None
    return (c['TR'][0]-c['TL'][0], c['BL'][1]-c['TL'][1])
res['scale']=None
if sep(ca) and sep(cb):
    res['scale']=(sep(cb)[0]/sep(ca)[0], sep(cb)[1]/sep(ca)[1])
# origin: orange ball centroid near centre
def origin(I):
    x0,y0,x1,y1=560,280,720,440
    sub=I[y0:y1,x0:x1]
    m=(sub[:,:,0]>200)&(sub[:,:,1]>110)&(sub[:,:,1]<190)&(sub[:,:,2]<90)
    ys,xs=np.nonzero(m)
    return None if len(xs)<5 else (round(xs.mean()+x0,1),round(ys.mean()+y0,1))
res['origin_old'],res['origin_new']=origin(A),origin(B)
# badge: dark navy pill top-left
def badge(I):
    sub=I[30:110,100:230];m=(sub.sum(2)<120)
    ys,xs=np.nonzero(m)
    return None if len(xs)<50 else (int(xs.min()+100),int(ys.min()+30),int(xs.max()+100),int(ys.max()+30))
res['badge_old'],res['badge_new']=badge(A),badge(B)
d=[]
for k in ca:
    if ca[k] and cb[k]: d.append(max(abs(ca[k][0]-cb[k][0]),abs(ca[k][1]-cb[k][1])))
if res['origin_old'] and res['origin_new']:
    d.append(max(abs(res['origin_old'][0]-res['origin_new'][0]),abs(res['origin_old'][1]-res['origin_new'][1])))
res['max_landmark_px']=max(d) if d else None
res['pass']=bool(d) and max(d)<=3 and (res['scale'] is None or all(abs(s-1)<=0.005 for s in res['scale'])) and abs(res['bg_left'][0])<=3 and abs(res['bg_left'][1])<=3
print(json.dumps(res,indent=1))
# side by side
W=Image.new('RGB',(2560+30,720+70),(30,30,30));W.paste(Image.open(old).convert('RGB'),(0,70));W.paste(Image.open(new).convert('RGB'),(1310,70))
dr=ImageDraw.Draw(W)
try:f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
except: f=None
dr.text((10,10),f'{label}  OLD (left)  vs  NEW (right)   max landmark shift {res["max_landmark_px"]} px   scale {res["scale"]}   bg shift {res["bg_left"][:2]}   {"PASS" if res["pass"] else "CHECK"}',fill=(255,240,200),font=f)
for c,off in ((ca,0),(cb,1310)):
    for p in c.values():
        if p: dr.ellipse((p[0]+off-6,p[1]+70-6,p[0]+off+6,p[1]+70+6),outline=(255,0,255),width=2)
for o,off in ((res['origin_old'],0),(res['origin_new'],1310)):
    if o: dr.ellipse((o[0]+off-8,o[1]+70-8,o[0]+off+8,o[1]+70+8),outline=(0,255,255),width=2)
W.save(outp)
json.dump(res,open(outp.rsplit('.',1)[0]+'.json','w'),indent=1)
