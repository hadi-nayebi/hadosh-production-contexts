import sys,json
from PIL import Image
import numpy as np
def word(img,box,thr=90):
    a=np.asarray(Image.open(img).convert('L').crop(box)).astype(int)
    rows=np.where((a<thr).sum(1)>=1)[0]; cols=np.where((a<thr).sum(0)>=1)[0]
    if len(rows)==0: return None
    return dict(h=int(rows[-1]-rows[0]+1),top=int(rows[0]+box[1]),bot=int(rows[-1]+box[1]),l=int(cols[0]+box[0]),r=int(cols[-1]+box[0]))
# descender-free words with ascenders: houseboat, coracle, carrack, hovercraft, runabout; also trireme (t), longship excluded (g,p)
S={
 'u3-last':('review/fr/u3-last.png',{'houseboat':(495,515,665,550),'coracle':(240,302,370,335),'carrack':(910,120,1050,155),'hovercraft':(915,610,1090,645),'runabout':(250,525,425,560)}),
 'u4-f1':('checks/speed-f1.png',{'houseboat':(490,515,665,550),'coracle':(252,302,355,333),'carrack':(878,130,980,162),'hovercraft':(933,558,1088,592),'runabout':(296,525,435,558)}),
 'u4-f300':('checks/axis-f300.png',{'houseboat':(738,570,890,602)}),
 'u4-f1139':('checks/speed-f1139.png',{'houseboat':(650,545,800,580),'coracle':(262,382,358,412),'carrack':(870,172,972,203),'hovercraft':(946,402,1075,432),'runabout':(208,456,325,487)}),
}
out={}
for k,(img,bx) in S.items():
    out[k]={w:word(img,b) for w,b in bx.items()}
    print(k,{w:(v['h'] if v else None) for w,v in out[k].items()})
json.dump(out,open('review/asc.json','w'),indent=1)
