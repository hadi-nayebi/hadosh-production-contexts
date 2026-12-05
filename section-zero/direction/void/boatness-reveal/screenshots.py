from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import cv2 as cv
import numpy as np
from reveal import pose,fleet_order
from render import flat,ease
review=Path('Direction-through-boatness.mp4')
capture=cv.VideoCapture(str(review))
shots=[(5.7,'Entering the computer'),(12.4,'The first photograph'),(16.3,'The extracted radial pattern'),(18.5,'Turning into the speed view'),(23,'The second photograph'),(32,'The radial view returns'),(36.1,'The near origin'),(41.3,'The distant origin'),(44.6,'Turning to see depth'),(49.3,'The complete shafts'),(53.5,'The average direction'),(59.2,'Boatness')]
pdf=canvas.Canvas('Boatness-review-screenshots.pdf',pagesize=(960,640))
for i,(t,title) in enumerate(shots):
 capture.set(cv.CAP_PROP_POS_FRAMES,round(t*30))
 ok,pic=capture.read();assert ok
 if i%4==0:
  pdf.setFont('Helvetica-Bold',20);pdf.drawString(25,602,'Direction  /  Frames from the review')
 x=26+(i%2)*462;y=332-(i%4//2)*287
 pdf.drawImage(ImageReader(Image.fromarray(pic[:,:,::-1])),x,y,width=445,height=250)
 pdf.setFont('Helvetica',13);pdf.drawString(x,y-20,f'{t:.1f} s    {title}')
 if i%4==3:pdf.showPage()
pdf.save()
# Inspect the moving strip on every encoded frame once the first hull has entered.
capture.set(cv.CAP_PROP_POS_FRAMES,round(42.4*30))
for _ in range(round((59.4-42.4)*30)):
 ok,frame=capture.read();assert ok and (frame[76:181].max(axis=2)>65).sum()>40
orig,tips,retreat=pose(13.3,flat[:-1],ease)
assert retreat==1 and orig[0]>20 and tips[:,0].max()<1260
assert np.linalg.norm(tips.mean(0)-orig)>800
assert len(set(fleet_order))==15
