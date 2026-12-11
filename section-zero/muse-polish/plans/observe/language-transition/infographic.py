from PIL import Image, ImageDraw, ImageFont
import math
D='/home/hatch/workspace/section-zero/polish/plans/observe/'
B='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'; R='/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
CJK='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
f=lambda p,s:ImageFont.truetype(p,s)
W,H=1080,2480
im=Image.new('RGB',(W,H),(18,22,26)); d=ImageDraw.Draw(im)
CREAM=(242,232,205); INK=(30,30,30); MUT=(170,180,185); GOLD=(236,200,110); BLUE=(120,190,230); RED=(235,110,95); GREEN=(120,210,150)
y=40
d.text((50,y),'Language-space transition',font=f(B,56),fill=CREAM); y+=78
d.text((50,y),'P007 observation · proposal, not built',font=f(R,32),fill=MUT); y+=70
# BEFORE
d.text((50,y),'NOW (ChatGPT cut, B084-086)',font=f(B,40),fill=RED); y+=60
bef=Image.open(D+'frames/B086z.jpg').resize((980,551)); im.paste(bef,(50,y)); y+=561
for t in ['12 languages, 12 different directions:','the picture says "different", the words say "same"',
          'labels 5-7 px on a phone, ~9 s with nothing moving']:
    d.text((50,y),t,font=f(R,32),fill=CREAM); y+=44
y+=30
d.text((50,y),'PROPOSED: "Sheets"',font=f(B,40),fill=GREEN); y+=60
# draw schematic: sheets in depth
X0,Y0=50,y; w,h=980,560
d.rectangle((X0,Y0,X0+w,Y0+h),fill=(10,13,16))
def sheet(cx,cy,s,col,tag,word,cjk=False,bright=1.0):
    pts=[(cx-150*s,cy+60*s),(cx+90*s,cy+60*s),(cx+150*s,cy-60*s),(cx-90*s,cy-60*s)]
    d.polygon(pts,outline=tuple(int(c*bright) for c in col),fill=(int(25*bright)+10,int(35*bright)+12,int(45*bright)+14))
    o=(cx-30*s,cy+20*s)
    for ang,l,c in [(-28,120,GOLD),(-75,80,BLUE),(-150,90,MUT)]:
        a=math.radians(ang); e=(o[0]+l*s*math.cos(a),o[1]+l*s*0.55*math.sin(a))
        d.line((o,e),fill=tuple(int(cc*bright) for cc in c),width=max(2,int(5*s)))
    a=math.radians(-28); e=(o[0]+120*s*math.cos(a),o[1]+120*s*.55*math.sin(a))
    if word:
        fn=f(CJK if cjk else B,int(34*s)); tw=d.textlength(word,font=fn)
        d.rounded_rectangle((e[0]+8,e[1]-26*s,e[0]+tw+28,e[1]+20*s),8,fill=CREAM)
        d.text((e[0]+18,e[1]-24*s),word,font=fn,fill=INK)
    d.text((cx-150*s,cy+66*s),tag,font=f(R,int(26*s)),fill=tuple(int(c*bright) for c in MUT))
    return e
sheets=[(300,420,1.15,'English','boat',False,1.0),(470,330,1.0,'Spanish','barco',False,1.0),
        (620,250,.85,'French','',False,.55),(745,185,.72,'Chinese','',True,.45)]
tips=[]
for s in reversed(sheets): tips.append(sheet(X0+s[0],Y0+s[1],s[2],BLUE,s[3],s[4],s[5],s[6]))
# language axis dashed
for i in range(14):
    x1=X0+170+i*45; y1=Y0+500-i*30
    d.line((x1,y1,x1+25,y1-17),fill=MUT,width=3)
d.text((X0+700,Y0+470),'new dimension:',font=f(R,28),fill=MUT); d.text((X0+700,Y0+505),'languages',font=f(B,30),fill=MUT)
y=Y0+h+20
steps=[('S1','Pull back to the familiar few: boat, house, boatness'),
       ('S2','Look through another dimension: parallel sheets,'),
       ('','  same arrows, same directions'),
       ('S3','Glide English -> Spanish: boat ... barco, arrows parallel'),
       ('S4','"Both languages": link + pulse, slow orbit (no static)'),
       ('S5','That one step = translation, the first text-calculator'),
       ('','  step: same step from house lands on casa'),
       ('S6','Widen: bateau, Boot, 船 light one at a time (max 3 labels)')]
for k,t in steps:
    if k: d.text((50,y),k,font=f(B,32),fill=GOLD)
    fn=f('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',32) if '船' in t else f(R,32)
    d.text((120,y),t,font=fn,fill=CREAM); y+=46
y+=20
d.text((50,y),'Targets',font=f(B,36),fill=GREEN); y+=54
for t in ['boat vs barco angle: 29° -> under 5°','labels at once: 12+ -> 3 max','label cap: ~17 px -> 34 px at 720p',
          'longest still hold: 9 s -> 3 s','~40 s total (+13 s, 8 s is the new calculator step)']:
    d.text((70,y),'• '+t,font=f(R,32),fill=CREAM); y+=46
y+=20
d.text((50,y),'Basis: Chang, Tu & Bergen 2022 - languages share the same',font=f(R,26),fill=MUT); y+=36
d.text((50,y),'arrangement, offset along separate language axes.',font=f(R,26),fill=MUT); y+=50
im=im.crop((0,0,W,y)); im.save(D+'language-transition/OBS_language-transition_infographic.png'); print(im.size)
