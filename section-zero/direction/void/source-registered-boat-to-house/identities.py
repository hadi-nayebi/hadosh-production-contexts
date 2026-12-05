from functools import lru_cache
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
# Boat order is bound explicitly to the photographed names.
palette=dict(canoe='#77d4ae',kayak='#b6a4fc',galleon='#efb26a',yacht='#70ceef',runabout='#f28ca7',coracle='#c4d981',longship='#8dacf5',carrack='#e9d584',trireme='#cba4d4',speedboat='#79e0dc',houseboat='#efa17e',hovercraft='#c9cad2',cutter='#bbd180')
color={n:tuple(bytes.fromhex(h[1:])[::-1]) for n,h in palette.items()}
flat_labels=np.array([(254,127),(174,130),(497,101),(514,217),(177,218),(156,102),(302,91),(432,72),(385,94),(310,226),(416,249),(520,243),(380,249)],float)
side_labels=np.array([(169,165),(161,130),(520,175),(286,77),(94,53),(180,194),(344,53),(464,196),(415,66),(170,17),(185,239),(354,25),(291,247)],float)
width3=[51,48,61,46,73,58,66,61,57,78,79,78,47]
font=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf',21)
@lru_cache(None)
def sticker(n):
 w=round(font.getlength(n))+16
 bg=color[n][::-1]
 img=Image.new('RGB',(w,29),bg);ImageDraw.Draw(img).text((w/2,14),n,font=font,anchor='mm',fill=(20,26,32))
 return np.asarray(img)[:,:,::-1].copy()
def cleaned_speed_photo(cell):
 pic=cell[55:-55,28:-28,:3].copy()
 mask=np.zeros(pic.shape[:2],np.uint8)
 cleaned=pic.copy()
 # Suppress the old baked speed colors within the shaft silhouettes.
 from workshop_geometry import origin3,offsets
 origin=tuple(np.rint(origin3).astype(int));rays=np.zeros_like(mask)
 _,ends=offsets(list(palette),1,1)
 for point in origin3+ends:
  cv.line(rays,origin,tuple(np.rint(point).astype(int)),255,21)
 neutral=cv.cvtColor(cv.cvtColor(cleaned,cv.COLOR_BGR2GRAY),cv.COLOR_GRAY2BGR)
 alpha=cv.GaussianBlur(rays,(9,9),2).astype(float)[:,:,None]/255
 cleaned=np.uint8(cleaned*(1-alpha)+neutral*alpha)
 for name,face in photographed_faces(pic,True):
  color_face(cleaned,pic,name,face)
 cell[55:-55,28:-28,:3]=cleaned
 return cell
def draw_ids(im,names,tips,progress,center,amount,cutter_alpha,spread=1.34):
 if amount<=0:return im
 a=(flat_labels-[339,192])*1132/640*.84
 b=(side_labels-[249,119.5])*2*.64
 pos=center+((1-progress)*a+progress*b)*spread
 active=[i for i,n in enumerate(names) if n!='cutter' or cutter_alpha>0]
 # Spread nearby stickers vertically without changing the position of a boat.
 for _ in range(12):
  for k,i in enumerate(active):
   for j in active[k+1:]:
    if abs(pos[i,0]-pos[j,0])>(sticker(names[i]).shape[1]+sticker(names[j]).shape[1])/2+5:continue
    overlap=35-abs(pos[i,1]-pos[j,1])
    if overlap<=0:continue
    push=(1 if pos[i,1]>=pos[j,1] else -1)*overlap*.51
    pos[i,1]+=push;pos[j,1]-=push
 overlay=im.copy()
 for i in active:
  n=names[i];xy=np.rint(pos[i]).astype(int)
  v=cutter_alpha if n=='cutter' else 1.
  if v<.04:continue
  cv.line(overlay,tuple(np.rint(tips[i]).astype(int)),tuple(xy),tuple(int(c*.72*v) for c in color[n]),1,cv.LINE_AA)
 cx,cy=np.rint(center).astype(int)
 overlay[cy-5:cy+6,cx-5:cx+6]=im[cy-5:cy+6,cx-5:cx+6]
 for i in active:
  n=names[i];pix=sticker(n);h,w=pix.shape[:2];x,y=np.rint(pos[i]-[w/2,h/2]).astype(int)
  roi=overlay[y:y+h,x:x+w]
  v=cutter_alpha if n=='cutter' else 1.
  roi[:]=roi*(1-v)+pix*v
 return cv.addWeighted(overlay,amount,im,1-amount,0)

# Centers identify the existing objects; the mask follows their actual ceramic outline.
FLAT_CENTERS={'canoe':(450,224),'kayak':(307,231),'galleon':(877,178),
 'yacht':(910,384),'runabout':(312,386),'coracle':(275,181),'longship':(537,159),
 'carrack':(765,126),'trireme':(680,163),'speedboat':(547,398),
 'houseboat':(737,439),'hovercraft':(921,430)}
SPEED_CENTERS={'speedboat':(344,34),'houseboat':(371,478),'cutter':(583,494),
 'canoe':(338,329),'galleon':(1041,350),'yacht':(574,153),'kayak':(322,259),
 'runabout':(187,104),'coracle':(359,387),'longship':(690,106),'carrack':(930,390),
 'trireme':(832,131),'hovercraft':(707,49)}

def photographed_faces(pic,speed):
    if speed:
        # Original workshop art.py plaque geometry and stage_render.py placements.
        original_font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf',84)
        for name,(cx,cy) in SPEED_CENTERS.items():
            w=round(original_font.getlength(name)/3)+18
            x=round(cx-9-w/2)+9;y=round(cy-26.5)+9
            poly=np.array([(3,1),(w-5,0),(w-2,2),(w,31),(w-3,34),(1,35),(-1,33),(1,4)])+[x,y]
            face=np.zeros(pic.shape[:2],np.uint8)
            for lift in (3,2,1,0):
                cv.fillConvexPoly(face,np.rint((poly+[lift*.2,lift])*16).astype('int32'),255,cv.LINE_AA,4)
            yield name,face
    else:
        gray=cv.cvtColor(pic,cv.COLOR_BGR2GRAY)
        _,components,stats,_=cv.connectedComponentsWithStats(np.uint8(gray>205))
        for name,(x,y) in FLAT_CENTERS.items():
            nearby=components[y-8:y+8,x-15:x+15]
            obj=np.bincount(nearby[nearby>0]).argmax()
            assert 28<=stats[obj,cv.CC_STAT_HEIGHT]<=39,name
            ys,xs=np.where(components==obj)
            outline=cv.convexHull(np.column_stack([xs,ys]).astype('int32'))
            face=np.zeros_like(gray)
            for shift in (2,1,0):
                cv.fillConvexPoly(face,outline+[0,shift],255,cv.LINE_AA)
            yield name,cv.dilate(face,np.ones((3,3),np.uint8))

def color_face(dest,original,name,face):
    x,y,w,h=cv.boundingRect(face)
    # Replace the ceramic pigment through its bevel. Keep the inscription,
    # cast shadow and photographed light response in their native positions.
    roi=original[y:y+h,x:x+w]
    lum=cv.cvtColor(roi,cv.COLOR_BGR2GRAY).astype(float)
    tone=np.clip((lum-28)/197,.085,1.09)[:,:,None]*np.array(color[name])
    a=face[y:y+h,x:x+w,None].astype(float)/255
    dr=dest[y:y+h,x:x+w]
    dr[:]=np.clip(dr*(1-a)+tone*a,0,255)

def tint_flat_nameplates(cell,pivot,scale):
    tinted=cell.copy()
    src=cell[55:-55,28:-28,:3].copy()
    dest=src.copy()
    for name,face in photographed_faces(src,False):color_face(dest,src,name,face)
    tinted[55:-55,28:-28,:3]=dest
    return tinted

def popped_sticker(name, amount):
    chip=sticker(name)
    scale=.91+.09*amount
    return cv.resize(chip,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA) if amount<1 else chip
