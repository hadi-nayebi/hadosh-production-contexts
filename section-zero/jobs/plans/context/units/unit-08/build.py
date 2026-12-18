"""Unit 8 push80 builder — SEG-IMAGE lettering + ASSEMBLE layout (fix pass 2026-12-17 ~22:45).
Balloons: cream rounded balloons with tails to subject, PatrickHand >=12pt at page scale (144 dpi page => 2 px/pt).
Labels: tags with leader lines placed beside what they name. No new image generation (panels = push80-panels/)."""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import os
P='/home/hatch/workspace/section-zero/polish/plans'
OUT=P+'/context/units/unit-08'
PAN=OUT+'/push80-panels'
FONT=P+'/context/units/unit-01/fonts/PatrickHand-Regular.ttf'
f=lambda s: ImageFont.truetype(FONT,s)
DJ=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
CREAM=(255,248,224); INK=(18,18,18); TAGF=(250,232,170)
FS=27   # 13.5 pt
# balloons: (text, anchor, maxw, tail_target(fx,fy) or None, fontsize)
B={
'P01':[("Now add every concept we know, each with a direction of its own.",'tl',600,(0.42,0.45),FS)],
'P02':[("Together, they shape a ball. Not an ordinary ball: a hypersphere.",'tl',560,(0.62,0.30),FS)],
'P03':[("Remember giving every word one number? Language models like GPT, the model behind ChatGPT, give every word, or piece of a word, about twelve thousand.",'tl',740,(0.55,0.50),26),
       ("Each number is its own direction, and almost all of them are perpendicular.",'br',420,(0.62,0.62),26)],
'P04':[("From out here, each arrow shows up as a single point, where it reaches the surface.",'tl',600,(0.58,0.40),FS)],
'P05':[("But every arrow is a whole path through those twelve thousand dimensions.",'tl',520,(0.62,0.38),FS),
       ("Where it begins, and the local maps it passes through on the way, stay hidden.",'bl',520,(0.45,0.58),FS)],
'P06':[("Seeing inside takes a new way of looking, and we'll build it later. For now, let's stay on the surface.",'tl',600,(0.60,0.42),FS)],
'P07':[("Some neighborhoods up here, we can already read.",'tl',560,(0.40,0.62),FS)],
'P08':[("In one, a small step takes man to woman.",'tl',330,(0.22,0.60),FS),
       ("Far across the sphere, brother to sister. Somewhere else, king to queen.",'tr',400,(0.76,0.44),FS)],
'P09':[("Different places, the same step. Each one points toward the idea of gender.",'tl',560,(0.50,0.45),FS)],
'P10':[("Other steps repeat too. Boat to boats, house to houses: one direction, toward plurality.",'tl',600,(0.36,0.46),FS)],
'P11':[("( silence )",'br',200,None,24)],
'P12':[("Look back at a few of these concepts. Up close, each seems to point its own way.",'tl',600,(0.50,0.50),FS)],
'P13':[("But just like our boats, from far enough away, they've been leaning the same way all along.",'tl',600,(0.40,0.52),FS)],
'P14':[("( silence )",'br',200,None,24)],
'P15':[("What they share is English. And English is only one language.",'mr',560,(0.41,0.66),36)],
}
# tags: (text, centre fx,fy, leader target (fx,fy) or None, fontsize)
TAGS={
'P03':[("12,000 directions",0.84,0.52,(0.68,0.50),30)],
'P08':[("man → woman",0.22,0.55,None,30),("brother → sister",0.80,0.59,None,30),("king → queen",0.61,0.92,None,30)],
'P09':[("man → woman",0.307,0.925,(0.307,0.84),26),("brother → sister",0.50,0.925,(0.50,0.81),26),("king → queen",0.693,0.925,(0.693,0.84),26)],
'P10':[("boat → boats",0.24,0.80,None,30),("house → houses",0.75,0.80,None,30)],
'P15':[("English",0.20,0.93,(0.20,0.83),34)],
}
def wrap(d,text,font,maxw):
    words=text.split();lines=[];cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur);cur=w
    lines.append(cur);return lines
def balloon(d,PW,PH,text,anchor,maxw,tgt,fs):
    font=f(fs); padx=20; pady=12
    lines=wrap(d,text,font,maxw-2*padx); lh=int(fs*1.2)
    w=int(max(d.textlength(l,font=font) for l in lines))+2*padx; h=lh*len(lines)+2*pady+2
    m=12
    x=m if anchor[1]=='l' else PW-m-w
    y=m if anchor[0]=='t' else ((PH-h)//2 if anchor[0]=='m' else PH-m-h)
    if anchor[0]=='m': x=PW-int(PW*0.08)-w
    r=min(h//2,26)
    d.rounded_rectangle([x,y,x+w,y+h],radius=r,fill=CREAM,outline=INK,width=3)
    if tgt:
        tx,ty=tgt[0]*PW,tgt[1]*PH
        if anchor[0]=='m':
            ex=x+2; by=y+h/2; a=(ex,by-14);b=(ex,by+14); px,py=ex+(tx-ex)*0.35,by+(ty-by)*0.35
            d.polygon([a,b,(px,py)],fill=CREAM); d.line([a,(px,py)],fill=INK,width=3); d.line([b,(px,py)],fill=INK,width=3)
            tgt=None
    if tgt:
        tx,ty=tgt[0]*PW,tgt[1]*PH
        down = ty>y+h/2
        ey = y+h-2 if down else y+2
        bx = min(max(tx, x+r+18), x+w-r-18)
        dx,dy=tx-bx,ty-ey; L=max((dx*dx+dy*dy)**.5,1)
        k=min(1.0,max(34,min(80,L*0.55))/L)
        px,py=bx+dx*k,ey+dy*k
        a=(bx-14,ey);b=(bx+14,ey)
        d.polygon([a,b,(px,py)],fill=CREAM)
        d.line([a,(px,py)],fill=INK,width=3); d.line([b,(px,py)],fill=INK,width=3)
    for i,l in enumerate(lines):
        d.text((x+padx,y+pady+i*lh),l,font=font,fill=INK)
def tag(d,PW,PH,text,fx,fy,tgt,fs):
    font=f(fs); af=DJ(int(fs*0.8))
    rows=text.split('\n')
    def rw(row):
        parts=row.split('→'); return sum(d.textlength(p,font=font) for p in parts)+(len(parts)-1)*d.textlength('→',font=af)
    w=int(max(rw(r) for r in rows))+20; lh=int(fs*1.15); h=lh*len(rows)+10
    x=int(min(max(fx*PW-w/2,6),PW-w-6)); y=int(min(max(fy*PH-h/2,6),PH-h-6))
    if tgt:
        tx,ty=tgt[0]*PW,tgt[1]*PH
        sx=min(max(tx,x+8),x+w-8); sy=y if ty<y else (y+h if ty>y+h else y+h/2)
        d.line([(sx,sy),(tx,ty)],fill=(255,240,190),width=3)
        d.ellipse([tx-4,ty-4,tx+4,ty+4],outline=(255,240,190),width=2)
    d.rounded_rectangle([x,y,x+w,y+h],radius=8,fill=TAGF,outline=INK,width=2)
    for i,row in enumerate(rows):
        cx=x+(w-rw(row))/2; cy=y+5+i*lh
        for j,p in enumerate(row.split('→')):
            if j: d.text((cx,cy+fs*0.18),'→',font=af,fill=INK); cx+=d.textlength('→',font=af)
            d.text((cx,cy),p,font=font,fill=INK); cx+=d.textlength(p,font=font)
ZOOM={'P04':1.08}
BEAT={'P01':'B079.1','P02':'B079.2','P03':'B079.3','P04':'B079.4','P05':'B079.5','P06':'B079.6','P07':'B080','P08':'B080.1','P09':'B082.1','P10':'B082.2','P11':'B082.4','P12':'B082.5','P13':'B082.6','P14':'B082.7','P15':'B082.8'}
STEPS={'P08':[((0.1845,0.672),(0.2520,0.644)),((0.7435,0.502),(0.795,0.492)),((0.5737,0.826),(0.6468,0.798))]}
def step_arrow(d,a,b):
    import math
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy);ux,uy=dx/L,dy/L
    g=7;s0=(a[0]+ux*g,a[1]+uy*g);e=(b[0]-ux*g,b[1]-uy*g)
    hl=17;hw=10;base=(e[0]-ux*hl,e[1]-uy*hl)
    head=[e,(base[0]-uy*hw,base[1]+ux*hw),(base[0]+uy*hw,base[1]-ux*hw)]
    d.line([s0,base],fill=(20,10,0),width=9);d.polygon(head,fill=(20,10,0),outline=(20,10,0),width=3)
    d.line([s0,base],fill=(255,140,20),width=6);d.polygon(head,fill=(255,140,20))
def panel(k,PW,PH):
    im=Image.open(f'{PAN}/{k}.png').convert('RGB')
    if k=='P15':  # hold on English only: crop the English cluster, fit (no crop of arrows), cluster left, balloon right
        bgc=im.crop((0,0,40,40)).resize((1,1),Image.BOX).getpixel((0,0))
        cx0,cy0,cx1,cy1=90,370,650,740
        src=im.crop((cx0,cy0,cx1,cy1)); r=(PH-10)/src.height; src=src.resize((int(src.width*r),int(src.height*r)),Image.LANCZOS)
        bg=Image.new('RGB',(PW,PH),bgc); ox=int(PW*0.10); oy=(PH-src.height)//2
        mk=Image.new('L',src.size,255); dm=ImageDraw.Draw(mk)
        for i in range(40): dm.rectangle([i,i,src.width-1-i,src.height-1-i],outline=int(255*i/40))
        bg.paste(src,(ox,oy),mk); im=bg
        SW,SH=im.width*im.width/(src.width/r*r) if False else PW,PH; l,t=0,0
        m=lambda fx,fy:((ox+(fx*1536-cx0)*r)/PW,(oy+(fy*864-cy0)*r)/PH)
    elif PW/PH>1.9:  # wide strip: contain-fit, extend the dark backdrop sideways (no cropping of arrows)
        from PIL import ImageFilter
        r=PH/im.height; src=im.resize((int(im.width*r),PH),Image.LANCZOS)
        bg=Image.new('RGB',(PW,PH),im.resize((1,1),Image.BOX).getpixel((0,0)) if False else im.crop((0,0,40,40)).resize((1,1),Image.BOX).getpixel((0,0)))
        ox=(PW-src.width)//2; mk=Image.new('L',src.size,255); dm=ImageDraw.Draw(mk)
        for i in range(80): dm.line([(i,0),(i,PH)],fill=int(255*i/80)); dm.line([(src.width-1-i,0),(src.width-1-i,PH)],fill=int(255*i/80))
        bg.paste(src,(ox,0),mk); im=bg; SW,SH=src.width,PH; l,t=-ox,0
    else:
        r=max(PW/im.width,PH/im.height)*ZOOM.get(k,1.0); im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
        SW,SH=im.width,im.height
        l=(SW-PW)//2;t=(SH-PH)//2; im=im.crop((l,t,l+PW,t+PH))
    # source-image fractions -> panel fractions
    if k!='P15': m=lambda fx,fy: ((fx*SW-l)/PW,(fy*SH-t)/PH)
    if False:  # lift the faint second-language cluster (soft ellipse) so it reads
        x0,y0=m(0.77,0.58); x1,y1=m(0.92,0.79)
        bx=(int(x0*PW),int(y0*PH),int(x1*PW),int(y1*PH))
        reg=ImageEnhance.Brightness(im.crop(bx)).enhance(2.0)
        mk=Image.new('L',reg.size,0); ImageDraw.Draw(mk).ellipse([0,0,reg.width,reg.height],fill=255)
        from PIL import ImageFilter; mk=mk.filter(ImageFilter.GaussianBlur(12))
        im.paste(reg,bx[:2],mk)
    d=ImageDraw.Draw(im)
    for a,b in STEPS.get(k,[]):
        (ax,ay),(bx_,by_)=m(*a),m(*b); step_arrow(d,(ax*PW,ay*PH),(bx_*PW,by_*PH))
    for (s_,fx,fy,tg,fs) in TAGS.get(k,[]):
        cx,cy=m(fx,fy); tg=m(*tg) if tg else None
        tag(d,PW,PH,s_,cx,cy,tg,fs)
    for (s_,a,mw,tg,fs) in B[k]: balloon(d,PW,PH,s_,a,mw,m(*tg) if tg else None,fs)
    d.rectangle([0,0,PW-1,PH-1],outline=(10,10,10),width=4)
    return im
PGW,PGH=1684,1190
PW,PH=790,468; CAP=30
pages=[['P01','P02','P03','P04'],['P05','P06','P07','P08'],['P09','P10','P11','P12'],['P13','P14','P15']]
def put(pg,k,w,h,x,y):
    pg.paste(panel(k,w,h),(x,y)); d=ImageDraw.Draw(pg)
    d.rectangle([x,y+h,x+w-1,y+h+CAP-4],fill=(232,218,184),outline=(150,120,80),width=1)
    d.text((x+10,y+h+4),BEAT[k],font=DJ(17),fill=(60,45,25))
outs=[]
for pi,ks in enumerate(pages):
    pg=Image.new('RGB',(PGW,PGH),(243,232,204));d=ImageDraw.Draw(pg)
    d.rectangle([14,14,PGW-15,PGH-15],outline=(150,120,80),width=3)
    d.text((40,30),f"Section Zero · Unit 8 · storyboard {pi+1}/4",font=f(32),fill=(25,25,25))
    gx=40;gut=24;top=90;rowh=PH+CAP+18
    if pi==3:
        for n,k in enumerate(['P13','P14']): put(pg,k,PW,PH,gx+n*(PW+gut),top)
        W2=PGW-2*gx; H2=PGH-40-(top+rowh)-CAP; put(pg,'P15',W2,H2,gx,top+rowh)
    else:
        for n,k in enumerate(ks):
            c=n%2;r=n//2; put(pg,k,PW,PH,gx+c*(PW+gut),top+r*rowh)
    outs.append(pg)
os.makedirs(OUT+'/push80-pages',exist_ok=True)
pdf=OUT+'/unit-08-push80-20261217.pdf'
[o.save(OUT+f'/push80-pages/page-{i+1:02d}.png') for i,o in enumerate(outs)]
outs[0].save(pdf,save_all=True,append_images=outs[1:],resolution=144)
print(pdf)
