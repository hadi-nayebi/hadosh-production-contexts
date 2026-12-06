"""Small independent ceramic props for settled comparisons in the void."""
from functools import lru_cache
from pathlib import Path
import cv2 as cv
import numpy as np

@lru_cache(maxsize=12)
def cutout(name,width):
    raw=cv.imread(str(Path(__file__).parent/'ceramics'/f'{name}.png'),cv.IMREAD_UNCHANGED)
    rgba=raw.astype(np.float32)/255
    rgba[:,:,:3]*=rgba[:,:,3,None]
    return cv.resize(rgba,(width,round(width*raw.shape[0]/raw.shape[1])),interpolation=cv.INTER_AREA)

def prop(im,name,center,width,opacity):
    if opacity<.001:return
    pixels=cutout(name,width);h,w=pixels.shape[:2]
    x=round(center[0]-w/2);y=round(center[1]-h/2)
    target=im[y:y+h,x:x+w]
    target[:]=pixels[:,:,:3]*(245*opacity)+target*(1-pixels[:,:,3,None]*opacity)

def window(clock,start,end,ease,fade=.6):
    return ease(clock,start,start+fade)*(1-ease(clock,end-fade,end))
