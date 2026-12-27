import subprocess as sp, numpy as np, os
from PIL import Image, ImageDraw, ImageFont
P=os.path.expanduser('~/workspace/projects/section-zero-blender/'); W=P+'unit3-ravi-v1/'; W2=P+'unit3-ravi-v2/'
segs=[]
for line in open(W+'scripts/render_full.sh'):
    p=line.split()
    if len(p)==4 and p[0][0]=='f' and p[1].isdigit(): segs.append((W+'work/seg/full/%s.mp4'%p[0],int(p[1]),int(p[2])))
def grab(f,i):
    r=sp.run(['ffmpeg','-v','error','-threads','2','-ss','%.6f'%(max(i-2,0)/30),'-i',f,'-vf','select=eq(n\\,%d)'%(2 if i>=2 else i),'-fps_mode','passthrough','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE,check=True).stdout
    return Image.frombytes('RGB',(1280,720),r)
def v1(g):
    f,s,e=[x for x in segs if x[1]<=g<=x[2]][0]; return grab(f,g-s)
SEG={'s1':1508,'s2':2905,'s3':3958}
def v2(seg,g): return grab(W2+'work/seg/%s.mp4'%seg,g-SEG[seg])

import json
C={'c1':1508,'c2':2905,'c3':3958}
def v2c(seg,g): return grab(W2+'contrast-fix/seg/%s.mp4'%seg,g-C[seg])
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24); f20=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
q=json.load(open(W2+'contrast-fix/qa_contrast.json'))
items=[('C1-galleon-glow','Galleon arrow glow on "direction."','s1','c1',[1514,1516,1518,1520,1524],(560,180,1000,380),'glow','rest 9.7:1'),
 ('C2-arrowheads-deep-honey','Canoe + hovercraft heads, one shared colour on "both"','s2','c2',[2913,2918,2923,2933,2944],(380,180,1000,560),'arrowheads','rest 5.9:1'),
 ('C3-speedboat-shimmer','Shimmer along speedboat arrow on "perpendicular"','s3','c3',[3970,3973,3976,3979,3982],(560,330,820,560),'shimmer','rest 3.9:1')]
os.makedirs(W2+'contrast-fix/strips',exist_ok=True)
for name,title,so,sn,fr,box,key,rest in items:
    cells=[]
    for g in fr:
        a=v1(g).crop(box); b=v2(so,g).crop(box); c=v2c(sn,g).crop(box); sc=300/a.width
        cells.append((g,[im.resize((300,int(im.height*sc))) for im in (a,b,c)]))
    h=cells[0][1][0].height; S=Image.new('RGB',(200+len(cells)*310,80+3*(h+36)),'white'); d=ImageDraw.Draw(S)
    pk=q[key]['peak']; d.text((10,10),title+f'   contrast vs cream at peak: {rest}, old v2 → new {pk["ratio"]}:1 (min over accent {q[key]["min_ratio"]}:1)',fill='black',font=F)
    for r,lab,col in [(0,'v1 (rest)','black'),(1,'old v2','gray'),(2,'NEW',(180,40,20))]:
        d.text((10,60+r*(h+36)+h//2),lab,fill=col,font=F)
    for i,(g,ims) in enumerate(cells):
        x=200+i*310
        for r,im in enumerate(ims): S.paste(im,(x,60+r*(h+36)))
        d.text((x,60+3*(h+36)-30),'scene frame %d'%g,fill='black',font=f20)
    S.save(W2+'contrast-fix/strips/%s.png'%name); print(name)
