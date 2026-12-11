from PIL import Image, ImageDraw, ImageFont
import math, random
W=1080
F='/usr/share/fonts/truetype/noto/'
def f(s,b=False): return ImageFont.truetype(F+('NotoSans-Bold.ttf' if b else 'NotoSans-Regular.ttf'),s)
BG=(18,22,30); TX=(236,238,242); MU=(170,178,190)
cols=[(96,165,250),(52,211,153),(250,204,21),(244,114,182),(167,139,250)]
rungs=[
 ("1","Local spaces","Inside a family, small directions sort kinds","sport · transport · home · patrol","Today B057–061, B073–077 · ADD one line"),
 ("2","Concept space","What the arrows share = boatness; the step to houseboat = house","boatness, then house","Today B051–065 · strong, keep"),
 ("3","Concept sphere  (NEW)","Ignore length: every tip sits on a ball. 100,000+ meanings; families light up one at a time","nature · things people make · things people do","Replaces flat chart B079–082 · about 45 s"),
 ("4","Language space","Same globe, other words: boat / barco land in the same place","boat · barco · …","B083–086 · weak visual, job P007"),
 ("5","Token space","Back again, renamed: boat + ness, a phrase, a sentence, a prompt add up to directions","boat + ness = boatness","B087–099 · ADD rename + prompt line"),
]
H=4200
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
def wrap(t,font,w):
    out=[];line=''
    for wd in t.split():
        tt=(line+' '+wd).strip()
        if d.textlength(tt,font=font)<=w: line=tt
        else: out.append(line); line=wd
    out.append(line); return out
y=50
d.text((60,y),"The concept ladder",font=f(72,True),fill=TX); y+=100
for l in wrap("Hadi's idea: each step up shows that the arrows below share a direction.",f(38),W-120):
    d.text((60,y),l,font=f(38),fill=MU); y+=52
y+=30
for i,(n,t,desc,eg,where) in enumerate(rungs):
    c=cols[i]; top=y
    lines=wrap(desc,f(36),W-260)
    h=90+len(lines)*50+60+60+30
    d.rounded_rectangle((40,top,W-40,top+h),28,fill=(28,34,46),outline=c,width=4)
    d.ellipse((70,top+28,150,top+108),fill=c); d.text((110,top+68),n,font=f(50,True),fill=BG,anchor='mm')
    d.text((180,top+38),t,font=f(50,True),fill=TX)
    yy=top+110
    for l in lines: d.text((180,yy),l,font=f(36),fill=TX); yy+=50
    d.text((180,yy+6),eg,font=f(34,True),fill=c); yy+=60
    d.text((180,yy+4),where,font=f(32),fill=MU)
    y=top+h
    if i<4:
        d.polygon([(W//2-26,y+14),(W//2+26,y+14),(W//2,y+54)],fill=MU); y+=70
    if i==2:
        pass
# sphere sketch
y+=40
d.text((60,y),"Step 3, seen like a satellite",font=f(48,True),fill=TX); y+=80
cx,cy,R=W//2,y+300,280
d.ellipse((cx-R,cy-R,cx+R,cy+R),outline=(90,110,140),width=3)
for k in range(1,6):
    ry=R*math.sin(k*math.pi/6); yy=cy-R*math.cos(k*math.pi/6)
    d.ellipse((cx-ry,yy-ry*0.18,cx+ry,yy+ry*0.18),outline=(60,76,100),width=2)
for k in range(1,4):
    rx=R*math.cos(k*math.pi/8)
    d.ellipse((cx-rx,cy-R,cx+rx,cy+R),outline=(60,76,100),width=2)
random.seed(7)
for _ in range(700):
    a=random.uniform(0,2*math.pi); r=R*math.sqrt(random.random())*0.97
    d.point((cx+r*math.cos(a),cy+r*math.sin(a)),fill=(120,135,160))
clusters=[(-120,-110,cols[1],"nature"),(110,-40,cols[2],"things people make"),(-40,140,cols[3],"things people do")]
for dx,dy,c,lab in clusters:
    x,yv=cx+dx,cy+dy
    for _ in range(60):
        a=random.uniform(0,2*math.pi); r=random.uniform(0,38)
        d.ellipse((x+r*math.cos(a)-3,yv+r*math.sin(a)-3,x+r*math.cos(a)+3,yv+r*math.sin(a)+3),fill=c)
    tw=d.textlength(lab,font=f(32,True))
    lx=min(max(x-tw/2,50),W-50-tw)
    d.rounded_rectangle((lx-12,yv-82,lx+tw+12,yv-36),12,fill=BG)
    d.text((lx,yv-80),lab,font=f(32,True),fill=c)
y=cy+R+40
for l in wrap("One family lifts at a time, opens its little local map, then settles. Calm, never crowded.",f(36),W-120):
    d.text((60,y),l,font=f(36),fill=TX); y+=50
y+=30
d.rounded_rectangle((40,y,W-40,y+330),28,fill=(40,34,20),outline=cols[2],width=4)
d.text((70,y+24),"Two choices for Hadi",font=f(46,True),fill=cols[2])
yy=y+96
for l in ["A. Where the sphere goes: after house (B065)","     or after families (B081)  (recommended)","B. 'Every prompt is a direction': this video,","     or plant here, pay off next  (recommended)"]:
    d.text((70,yy),l,font=f(34),fill=TX); yy+=54
y+=370
d.text((60,y),"Proposal only · OBS-P006 · not approved",font=f(30),fill=MU); y+=60
im=im.crop((0,0,W,y)); im.save('/home/hatch/workspace/section-zero/polish/plans/observe/concept-ladder/concept_ladder.png'); print(im.size)
