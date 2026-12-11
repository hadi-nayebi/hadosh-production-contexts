import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1080; BG=(14,18,26); rnd=np.random.default_rng(7)
F='/usr/share/fonts/truetype/noto/'
def f(s,b=False): return ImageFont.truetype(F+('NotoSans-Bold.ttf' if b else 'NotoSans-Regular.ttf'),s)
yaw,pit=math.radians(32),math.radians(18)
def P(p):
    x,y,z=p; x,z=x*math.cos(yaw)-z*math.sin(yaw), x*math.sin(yaw)+z*math.cos(yaw)
    y,z=y*math.cos(pit)-z*math.sin(pit), y*math.sin(pit)+z*math.cos(pit)
    s=1350/(z+9); return (W/2+x*s, H*0.55-y*s, s)
def rbasis():
    q,_=np.linalg.qr(rnd.normal(size=(3,3))); return q
# hierarchy: root -> 6 islands -> children
isl={'things people make':((-1.6,0.3,0.4),(250,204,21)),'nature':((1.4,1.4,-0.6),(52,211,153)),'things people do':((0.6,-1.6,1.0),(244,114,182)),
'qualities':((2.6,-0.4,1.8),(167,139,250)),'people':((-2.2,-1.5,-1.2),(96,165,250)),'time & places':((-0.6,2.1,-1.8),(214,190,140))}
faint=Image.new('RGB',(W,H),BG); fd=ImageDraw.Draw(faint)
sharp=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sharp)
def frame(d,o,B,L,col,w):
    a=P(o)
    for k in range(3):
        b=P(np.array(o)+B[k]*L); d.line((a[0],a[1],b[0],b[1]),fill=col,width=w)
    return a
def dim(c,a): return tuple(int(c[i]*a+BG[i]*(1-a)) for i in range(3))
root=(0,0,0); frame(fd,root,np.eye(3),0.9,dim((200,205,215),.35),3)
kids={}
for n,(o,c) in isl.items():
    a=P(root); b=P(o); fd.line((a[0],a[1],b[0],b[1]),fill=dim(c,.18),width=2)
    Bi=rbasis(); frame(fd,o,Bi,0.5,dim(c,.45),3)
    kids[n]=[]
    for j in range(9):
        co=np.array(o)+rnd.normal(scale=0.55,size=3)
        p1=P(o);p2=P(co); fd.line((p1[0],p1[1],p2[0],p2[1]),fill=dim(c,.12),width=1)
        frame(fd,co,rbasis(),0.2,dim(c,.30),2); kids[n].append(co)
        for _ in range(4):
            gc=co+rnd.normal(scale=0.22,size=3); frame(fd,gc,rbasis(),0.08,dim(c,.2),1)
faint=faint.filter(ImageFilter.GaussianBlur(1.6))
# lit path: root -> things people make -> boat & house share cluster origin; qualities -> ness far away
amb=isl['things people make'][1]; vio=isl['qualities'][1]
mk=np.array(isl['things people make'][0]); boat=mk+np.array([0.35,0.55,-0.3]); house=mk+np.array([-0.45,0.35,0.35])
ql=np.array(isl['qualities'][0]); ness=ql+np.array([0.3,0.5,0.2])
def arrow(p,q,c,w=6):
    a=P(p);b=P(q); sd.line((a[0],a[1],b[0],b[1]),fill=c+(255,),width=w)
    ang=math.atan2(b[1]-a[1],b[0]-a[0]); L=18
    sd.polygon([(b[0],b[1]),(b[0]-L*math.cos(ang-0.4),b[1]-L*math.sin(ang-0.4)),(b[0]-L*math.cos(ang+0.4),b[1]-L*math.sin(ang+0.4))],fill=c+(255,))
arrow(root,mk,amb,4); arrow(mk,boat,amb); arrow(mk,house,dim(amb,.7),5)
frame(sd,boat,rbasis(),0.35,amb+(255,),3)
arrow(root,ql,vio,4); arrow(ql,ness,vio)
frame(sd,ness,rbasis(),0.35,vio+(255,),3)
# sum: boat + ness -> boatness, drawn as ness step copied at boat tip
bn=boat+(ness-ql)*1.6
arrow(boat,bn,(255,255,255),4)
def plaque(p,t,c,dx=14,dy=-24):
    a=P(p); ft=f(30,True); w=sd.textlength(t,font=ft)
    x,y=a[0]+dx,a[1]+dy; sd.rounded_rectangle((x-8,y-6,x+w+8,y+38),8,fill=(14,18,26,235),outline=c+(255,),width=2); sd.text((x,y-2),t,font=ft,fill=(240,240,245,255))
plaque(boat,'boat',amb,dx=-100,dy=-10); plaque(house,'house',amb,dx=-120); plaque(ness,'-ness',vio); plaque(bn,'boatness',(255,255,255),dx=16,dy=-50)
plaque(mk,'things people make',amb,dx=-150,dy=40); plaque(ql,'qualities',vio,dx=20,dy=30)
im=faint.convert('RGBA'); im.alpha_composite(sharp); im=im.convert('RGB')
d=ImageDraw.Draw(im); d.text((40,30),"Lattice glimpse (mock-up)",font=f(44,True),fill=(236,238,242))
d.text((40,88),"faint nested frames · lit: boat + -ness",font=f(30),fill=(170,178,190))
d.text((40,H-60),"Drawing method, not measured positions · OBS-P016",font=f(26),fill=(150,158,170))
im.save('lattice_glimpse.png')
