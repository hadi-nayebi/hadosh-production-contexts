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
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
items=[('W3-galleon-glow','Galleon arrow glows on "direction."','s1',[1512,1516,1518,1522,1526],(380,100,1280,520)),
 ('W4b-arrowheads-honey','Canoe + hovercraft heads turn honey on "both"','s2',[2913,2918,2923,2933,2944],(150,0,1280,560)),
 ('W5-flash-on-keep','Flash moved onto "keep" (orig frame 2990)','s2',[2976,2984,2990,3000,3008],(0,0,1280,720)),
 ('W2b-speedboat-shimmer','Cream shimmer along speedboat arrow on "perpendicular"','s3',[3970,3973,3976,3979,3982],(380,250,1100,720))]
for name,title,seg,fr,box in items:
    tw=320; cw=int(tw*(box[2]-box[0])/(box[3]-box[1])) if False else 300
    cells=[]
    for g in fr:
        a=v1(g).crop(box); b=v2(seg,g).crop(box); sc=300/a.width
        cells.append((g,a.resize((300,int(a.height*sc))),b.resize((300,int(b.height*sc)))))
    h=cells[0][1].height; S=Image.new('RGB',(170+len(cells)*310,70+2*(h+40)),'white'); d=ImageDraw.Draw(S)
    d.text((10,10),title,fill='black',font=F)
    d.text((10,70+h//2),'BEFORE\n(v1)',fill='black',font=F); d.text((10,110+h+h//2),'AFTER\n(v2)',fill=(180,40,20),font=F)
    for i,(g,a,b) in enumerate(cells):
        x=170+i*310; S.paste(a,(x,70)); S.paste(b,(x,110+h)); d.text((x,70+h+4),'frame %d'%g,fill='black',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20))
    S.save(W2+'deliver/strips/%s.png'%name); print(name)
# zoom for W4b: locate changed pixels at 2923
import numpy as np
a=np.asarray(v1(2923)).astype(int); b=np.asarray(v2('s2',2923)).astype(int); m=np.abs(a-b).sum(2)>30
ys,xs=np.nonzero(m); print('changed px',m.sum(),'bbox',xs.min(),ys.min(),xs.max(),ys.max())
