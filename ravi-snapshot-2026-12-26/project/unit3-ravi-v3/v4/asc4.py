import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage
def letters(img, box, thr=90):
    a = np.asarray(Image.open(img).convert('L').crop(box)).astype(float)
    m = a < thr; lab, n = ndimage.label(m); hs = []
    for j, sl in enumerate(ndimage.find_objects(lab), 1):
        h = sl[0].stop-sl[0].start; w = sl[1].stop-sl[1].start
        if 8 <= h <= 40 and w <= 22: hs.append(h)
    return sorted(hs)[-3:]
W = {'houseboat':(495,512,670,552),'coracle':(235,300,380,338),'carrack':(905,118,1060,158),'hovercraft':(905,605,1100,650),'runabout':(245,520,430,562),'longship':(370,128,535,172)}
for tag in sys.argv[1:]:
    print(tag, {w: letters(tag, b) for w, b in W.items()})
