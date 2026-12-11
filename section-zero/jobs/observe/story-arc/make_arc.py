from PIL import Image, ImageDraw, ImageFont
W=1080;F='/usr/share/fonts/truetype/noto/'
def f(s,b=False): return ImageFont.truetype(F+('NotoSans-Bold.ttf' if b else 'NotoSans-Regular.ttf'),s)
BG=(18,22,30);TX=(236,238,242);MU=(170,178,190);CARD=(28,34,46)
C={'keep':(52,211,153),'new':(250,204,21),'rew':(96,165,250),'dive':(167,139,250),'cut':(244,114,182)}
steps=[
('keep','Concept space','boatness, house, local maps · + one "kinds" line','B049–078 · keep · ~203 s'),
('new','Concept sphere + islands','tips settle on a ball; satellite flight; 12,288 dims; brief lattice glimpse inside','replaces B079–082 · ~48 s'),
('rew','Back to the few, look through','concept space becomes a glass sheet "English"; camera turns 90°','B083 · P007 Sheets · ~10 s'),
('rew','Language space','parallel language sheets, same arrows: boat runs parallel to barco','B084–086 · P007 · ~14 s'),
('new','Text calculator = translation','the same step takes house to casa','new · ~14 s'),
('rew','Token space: boat + ness','the step to boatness is tiny','B090–091 · ~14 s'),
('dive','The ness dive (zooms)','house-ness > things people made > small/swift/new > -ness','new · ~18 s · shown once'),
('rew','Dictionary','covered word · two definitions land · change one word','B087–093 · ~34 s'),
('rew','Sentence > paragraph > book','one moving arrow; book = average of journeys','B094–099 · ~36 s'),
('cut','Cut: B100–101, B103, B104','islands + sphere already show this','minus 34 s · keep B102 "borrow"'),
('keep','Bank > river','bank sits between two islands > Attention next','B105–107 · ~24 s'),
]
H=4300;im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
def wrap(t,font,w):
    o=[];l=''
    for x in t.split():
        tt=(l+' '+x).strip()
        if d.textlength(tt,font=font)<=w:l=tt
        else:o.append(l);l=x
    o.append(l);return o
y=50;d.text((60,y),"Story arc after concepts",font=f(66,True),fill=TX);y+=96
for l in wrap("Hadi's 23:07 + 23:10 direction, mapped onto Beats 49–107.",f(36),W-120):d.text((60,y),l,font=f(36),fill=MU);y+=50
y+=20
for i,(k,t,desc,where) in enumerate(steps):
    c=C[k];top=y;ls=wrap(desc,f(34),W-230);h=84+len(ls)*46+56+24
    d.rounded_rectangle((40,top,W-40,top+h),24,fill=CARD,outline=c,width=4)
    d.ellipse((62,top+26,132,top+96),fill=c);d.text((97,top+61),str(i+1),font=f(40,True),fill=BG,anchor='mm')
    d.text((160,top+30),t,font=f(44,True),fill=TX);yy=top+92
    for l in ls:d.text((160,yy),l,font=f(34),fill=TX);yy+=46
    d.text((160,yy+6),where,font=f(30),fill=c);y=top+h+18
y+=20;d.text((60,y),"The ness dive, zoom by zoom",font=f(48,True),fill=TX);y+=80
# nested frames
import math
cx,cy=150,y+170;s=150
cols=[(250,204,21),(96,165,250),(52,211,153),(167,139,250)];labs=['×1','×10','×100','×1000']
for j in range(4):
    ox=cx+j*230;oy=cy-j*20;ln=s*(1-j*0.12)
    a=(1-j*0.2)
    col=tuple(int(v*a+BG[n]*(1-a)) for n,v in enumerate(cols[j]))
    d.line((ox,oy,ox+ln*0.8,oy),fill=col,width=4);d.line((ox,oy,ox,oy-ln*0.8),fill=col,width=4);d.line((ox,oy,ox-ln*0.35,oy+ln*0.35),fill=col,width=4)
    d.ellipse((ox-8,oy-8,ox+8,oy+8),fill=col);d.text((ox,oy+70),labs[j],font=f(32,True),fill=cols[j],anchor="mm")
    if j<3: d.line((ox+ln*0.55,oy-ln*0.3,ox+230,oy-20),fill=(200,200,210),width=2)
y=cy+120
for l in wrap("Each zoom makes the tiny step full size and shows new axes at right angles, drawn from a starting point set further back. Real models share one origin: this is a way to draw depth.",f(34),W-120):
    d.text((60,y),l,font=f(34),fill=TX);y+=48
y+=30;top=y
qs=["Six islands as the recurring set","Translation as the calculator's first use","Ness dive stops as listed, shown once","Book = average of journeys, drop chapter","Cut B100–101, B103, B104; keep B102","Lattice glimpse: sphere > lattice > zooms","Sphere after B081; plant 'prompt' idea"]
h=90+len(qs)*50+30
d.rounded_rectangle((40,top,W-40,top+h),24,fill=(40,34,20),outline=C['new'],width=4)
d.text((70,top+24),"Questions for Hadi (my picks: yes to all)",font=f(40,True),fill=C['new']);yy=top+90
for q in qs:d.text((80,yy),"• "+q,font=f(34),fill=TX);yy+=50
y=top+h+30;d.text((60,y),"Proposal only · OBS-P016 · not approved · about 4 s shorter overall",font=f(30),fill=MU);y+=70
im.crop((0,0,W,y)).save('story_arc.png');print(y)
