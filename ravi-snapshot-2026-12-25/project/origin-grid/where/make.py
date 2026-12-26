from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F1=ImageFont.truetype(B,44); F2=ImageFont.truetype(R,34); F3=ImageFont.truetype(B,34)
cards=[
 ("proofs/u4v3-f176.png",None,"THE LOOK WE REUSE","Unit 4, 0:05","\"Let this grid mark a reference speed.\"","This is the workshop grid. It grows from the centre, fades at the edge, and a ring pulses out from the origin. Every local-origin grid copies this.", "ref"),
 ("proofs/u5v2-f400.png",None,"1. UNIT 5, 0:10 to 0:18","Restyle: a grid is already here","\"...lifted some arrows above the plane\"","The flat grid under the arrows gets the workshop look and one pulse on \"plane\".","A1"),
 ("where/u5-f718.png",None,"2. UNIT 5, 0:23 to 0:29","Restyle: a grid is already here","\"...how one differs from the next.\"","One pulse on \"next\". Quiet during the \"boats?\" question pause.","A2"),
 ("proofs/u5v2-f1684.png",None,"3. UNIT 5, 0:55 to 0:57","NEW: the clip you watched","\"Or bend them at the local origin.\"","Grid opens at the bend point, pulses on \"origin\", gone before \"identical\".","B"),
 ("proofs/u5v2-f2900.png",None,"4. UNIT 5, 1:36 to 1:40","NEW","\"Now look back down that arrow, toward the local origin.\"","Grid opens as the hub comes into view, pulses on \"origin\", gone before the end hold. Join to Unit 6 unchanged.","C"),
 ("where/u6-f450.png",None,"5. UNIT 6, 0:11 to 0:19","NEW: opens with the three axes","\"...picture three dimensions at once.\"","No pulse in the \"axes?\" question pause. One pulse with the axis glow on \"dimensions\". Leaves with the axes.","D2"),
 ("proofs/u6v2-f2200.png",None,"QUESTION: UNIT 6, 1:09 to 1:18","House local map, end of Unit 6","\"...the house arrow resolves into a cluster.\"","A (recommended): first grid at Unit 7's start, \"we have a local map again\". B: grid here on \"cluster\", gone before \"average\".","D4"),
 ("proofs/u6v2-f1300.png",None,"NO GRID: UNIT 6, 0:56 to 1:03","The common origin","\"...back to the common origin\"","Shared, global origin. Keeps its glow only, so local and global origins never look alike.","none"),
]
def hub(im):
    a=np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(9)),dtype=float)
    a[:60,:]=0; a[-40:,:]=0
    y,x=np.unravel_index(a.argmax(),a.shape); return x,y
out=[]
for path,_,t,sub,words,desc,tag in cards:
    im=Image.open(path).convert("RGB").resize((1280,720))
    d=ImageDraw.Draw(im)
    if tag not in("ref",):
        x,y={'D2':(638,358),'none':(640,365)}.get(tag) or hub(im); r=110
        col=(255,90,90) if tag=="none" else (255,214,90)
        for k in range(0,360,12):
            a0=math.radians(k);a1=math.radians(k+7)
            d.line([(x+r*math.cos(a0),y+r*math.sin(a0)),(x+r*math.cos(a1),y+r*math.sin(a1))],fill=col,width=6)
        print(tag,x,y)
    H=330; card=Image.new("RGB",(1280,720+H),(247,240,224)); card.paste(im,(0,0)); d=ImageDraw.Draw(card)
    d.text((30,735),t,font=F1,fill=(35,26,18)); d.text((30,792),sub,font=F3,fill=(177,109,25))
    d.text((30,842),words,font=F2,fill=(35,26,18))
    import textwrap
    yy=895
    for line in textwrap.wrap(desc,62):
        d.text((30,yy),line,font=F2,fill=(60,50,40)); yy+=42
    out.append(card)
sheet=Image.new("RGB",(1280,sum(c.height for c in out)+20*len(out)),(30,30,30)); y=0
for c in out: sheet.paste(c,(0,y)); y+=c.height+20
sheet.save("/home/hatch/workspace/goals/section-zero-blender-film/files/Where-the-grid-goes.png")
out[0].save("/home/hatch/workspace/goals/section-zero-blender-film/files/Where-the-grid-goes.pdf",save_all=True,append_images=out[1:],resolution=100)
