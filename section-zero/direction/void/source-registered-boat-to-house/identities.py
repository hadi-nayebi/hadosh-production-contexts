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
 for (x,y),w in zip(side_labels,width3):
  cv.rectangle(mask,(round(2*x-w-4),round(2*y-22)),(round(2*x+w+5),round(2*y+23)),255,-1)
 cleaned=pic.copy()
 # Tint the photographed nameplates in place, preserving their lettering and texture.
 for (x,y),w,n in zip(side_labels,width3,palette):
  cx,cy=round(2*x),round(2*y)
  patch=cleaned[cy-15:cy+15,cx-w+3:cx+w-3]
  brightness=cv.cvtColor(patch,cv.COLOR_BGR2GRAY).astype(float)
  strength=np.clip((brightness-95)/98,0,1)[:,:,None]*.92
  patch[:]=patch*(1-strength)+np.array(color[n])*strength
 # Suppress the old baked speed colors within the shaft silhouettes.
 from workshop_geometry import origin3,offsets
 origin=tuple(np.rint(origin3).astype(int));rays=np.zeros_like(mask)
 _,ends=offsets(list(palette),1,1)
 for point in origin3+ends:
  cv.line(rays,origin,tuple(np.rint(point).astype(int)),255,21)
 neutral=cv.cvtColor(cv.cvtColor(cleaned,cv.COLOR_BGR2GRAY),cv.COLOR_GRAY2BGR)
 alpha=cv.GaussianBlur(rays,(9,9),2).astype(float)[:,:,None]/255
 cell[55:-55,28:-28,:3]=cleaned*(1-alpha)+neutral*alpha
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

def tint_flat_nameplates(cell, pivot, scale):
    # Rectangles bounded inside the original photographed ceramic stickers.
    boxes = {
        'coracle': (322,214,411,241), 'kayak': (356,255,433,281),
        'canoe': (478,249,552,276), 'longship': (536,197,644,222),
        'trireme': (665,198,746,226), 'carrack': (732,166,826,194),
        'galleon': (828,210,917,238), 'runabout': (342,387,448,413),
        'speedboat': (534,394,654,422), 'houseboat': (691,436,811,460),
        'hovercraft': (850,423,970,447), 'yacht': (867,387,935,411),
    }
    tinted=cell.copy()
    for name,(x,y,r,b) in boxes.items():
        corners=np.rint((np.array([[x,y],[r,b]])-[640,360])/scale+pivot+[28,55]).astype(int)
        (left,top),(right,bottom)=corners
        patch=tinted[top:bottom,left:right,:3]
        shade=cv.cvtColor(patch,cv.COLOR_BGR2GRAY).astype(float)/255
        tone=np.array(color[name])*shade[:,:,None]
        patch[:]=.18*patch+.82*tone
    return tinted

def popped_sticker(name, amount):
    chip=sticker(name)
    scale=.91+.09*amount
    return cv.resize(chip,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA) if amount<1 else chip
