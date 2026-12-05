from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import cv2 as cv
import numpy as np
from reveal import pose,fleet_order
from render import flat,ease
review=Path('Direction-from-boat-to-house.mp4')
capture=cv.VideoCapture(str(review))
shots=[(5.7,'Entering the computer'),(12.4,'The first photograph'),(16.3,'The extracted radial pattern'),(18.5,'Turning into the speed view'),(23,'The second photograph'),(32,'The radial view returns'),(36.2,'Near halo at full size'),(41.5,'Distant halo at one fifth'),(44.6,'Turning to see depth'),(49.3,'The complete shafts'),(53.5,'The average direction'),(59.2,'Boatness'),(62.0,'Looking along the mean'),(66.5,'The radial pattern recovered'),(70.7,'The workshop speed view'),(75.4,'Houseboat and cutter'),(81,'Three measurements'),(90,'Purpose groups'),(97.5,'Change of scale'),(100.7,'The short houseboat difference'),(105.7,'The parallel copy in motion'),(113,'The distant house cluster'),(122,'Approaching house'),(127.8,'Looking along house')]
pdf=canvas.Canvas('Boat-and-house-screenshots.pdf',pagesize=(960,640))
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
orig,tips,retreat=pose(13.5,flat[:-1],ease)
assert retreat==1 and orig[0]>20 and tips[:,0].max()<1260
assert np.linalg.norm(tips.mean(0)-orig)>800
assert len(set(fleet_order))==15
# Recover the half-brightness radius from the encoded halo in a ray-free sector.
from render import void
def measured_radius(at):
 capture.set(cv.CAP_PROP_POS_FRAMES, round(at*30))
 ok,pic=capture.read();assert ok
 from render import frame as render_frame
 import render
 saved=render.glow
 try:
  render.glow=lambda *args: None
  background=render_frame(round(at*30)-210)
 finally:
  render.glow=saved
 yy,xx=np.ogrid[-120:121,-120:121]
 rings=np.rint(np.hypot(xx,yy)).astype(int)
 delta=pic[240:481,520:761,1].astype(float)-background[240:481,520:761,1]
 # Exclude arrow silhouettes. Estimate scale from the whole falloff;
 # a tiny halo has too few unobstructed pixels near half brightness.
 clear=(np.abs(background[240:481,520:761].astype(float)-void[240:481,520:761]).max(axis=2)<2)
 radii=np.arange(7,101)
 valid=np.array([np.count_nonzero((rings==r)&clear)>=6 for r in radii])
 radii=radii[valid]
 levels=np.array([np.median(delta[(rings==r)&clear]) for r in radii])
 support=np.arange(15.,151.,.25)
 q=np.minimum(1,radii[:,None]/support)
 profiles=83*(.42*np.exp(-12*q*q)+.58*np.exp(-4*q*q))*(1-q**6)**2
 residual=np.mean((profiles-levels[:,None])**2,axis=0)
 return support[np.argmin(residual)]
near,far=measured_radius(36.2),measured_radius(41.5)
assert 4.4<near/far<5.7,(near,far)
print('Fitted decoded halo radii:',near,far)
