from PIL import Image,ImageDraw,ImageFont
R='origin-grid/build-final/review-B040/'
S={'old v2':'unit5-ravi-v2/photos/B040-exposure-v2.png','new v3':'origin-grid/build-final/B040-exposure-v3.png','film U4v3 f697':R+'u4v3-f697.png'}
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
def strip(box,z,name):
  ims=[Image.open(p).convert('RGB').crop(box).resize(((box[2]-box[0])*z,(box[3]-box[1])*z),Image.NEAREST) for p in S.values()]
  W=ims[0].width;H=ims[0].height
  out=Image.new('RGB',(W,(H+26)*3),(20,20,20));d=ImageDraw.Draw(out)
  for i,(k,im) in enumerate(zip(S,ims)):
    out.paste(im,(0,i*(H+26)+26));d.text((6,i*(H+26)+3),f'{k}  crop {box}  zoom {z}x nearest',fill=(255,230,160),font=f)
  out.save(R+name)
strip((1000,320,1280,400),4,'crop-grid-right-4x.png')
strip((60,320,340,400),4,'crop-grid-left-4x.png')
strip((360,380,700,450),3,'crop-grid-lowcentre-3x.png')
strip((170,370,520,500),2,'crop-cards-left-2x.png')
strip((600,390,1120,600),2,'crop-cards-right-2x.png')
