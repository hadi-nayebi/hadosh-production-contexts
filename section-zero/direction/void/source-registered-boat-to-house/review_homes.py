"""Check the black clearance around concept callouts and inspect frames decoded from the review."""
from pathlib import Path
import sys
from unittest.mock import patch
import cv2 as cv
import numpy as np
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
import render
import home_space as homes

def check_callouts():
    original=homes.callout
    counts={}
    def record(name,box,pixels):
        assert pixels==0,(frame_index,name,box,pixels)
        counts[name]=counts.get(name,0)+1
    def checked(*args,**kw):return original(*args,log=record,**kw)
    with patch.object(homes,'callout',checked):
        for frame_index in range(round((68.8+16)*30),render.N):
            render.frame(frame_index)
    assert {'wood','brick','stone','house','boatness','patrol','sport','transport','location','size','speed','age'}<=counts.keys()
    assert len(homes.HOMES)==12
    for q in np.arange(0,35.25,1/30):
        _,points,_=homes.local_geometry(q,render.ease)
        assert np.linalg.norm(points.mean(0))<1e-8
    print('Callout clearance and house centroid verified:',counts)

def check_plates():
    from identities import photographed_faces,color
    for filename,cell,speed,number in [('Radial-map-snapshot.png',render.tinted_flat,False,12),
                                       ('Radial-3D-snapshot.png',render.cell3,True,13)]:
        src=cv.imread(filename);dst=cell[55:-55,28:-28,:3]
        faces=list(photographed_faces(src,speed));assert len(faces)==number
        for name,mask in faces:
            solid=np.uint8(mask==255)
            inner=cv.erode(solid,np.ones((7,7),np.uint8))
            rim=(solid>inner)&(src.mean(2)>140)
            pigment=np.array(color[name],float);pigment/=pigment.sum()
            pixels=dst[rim].astype(float)
            assert len(pixels)>40,name
            error=abs(pixels/pixels.sum(1)[:,None]-pigment).max(1)
            assert np.quantile(error,.99)<.025,(filename,name,error.max())
    print('Photographed pigment checked across the perimeter of all 25 sticker faces.')

def proof():
    cap=cv.VideoCapture('Direction-from-boat-to-house.mp4')
    assert int(cap.get(cv.CAP_PROP_FRAME_COUNT))==render.N+210
    pages=[(12.6,'Two coordinates'),(23,'Speed added'),(72.8,'Workshop limit'),(103,'Similar purposes'),
           (111,'The dashed local difference'),(120,'Copy growing through the turn'),(130,'The house mean'),
           (154,'The nominal material levels'),(170,'Leaving the houses'),(178,'Restoring local boats'),
           (185,'Overlapping purpose differences'),(192,'Material displacements'),
           (199,'Property directions'),(205,'The twelve concepts'),(210,'Depth during the turn'),(213.7,'The settled concept map')]
    pdf=Canvas('Direction-frame-review.pdf',pagesize=(960,580))
    for t,title in pages:
        cap.set(cv.CAP_PROP_POS_FRAMES,round(t*30));ok,im=cap.read();assert ok,(t,title)
        pdf.setFont('Helvetica',13);pdf.drawString(15,557,f'{int(t)//60}:{int(t)%60:02d}   {title}')
        pdf.drawImage(ImageReader(Image.fromarray(im[:,:,::-1])),0,0,960,540)
        pdf.showPage()
    pdf.save()
if __name__=='__main__':
    check_plates()
    if '--frames' in sys.argv:proof()
    else:check_callouts()
