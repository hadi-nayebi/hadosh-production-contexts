from pathlib import Path
from hashlib import sha256
import json,cv2 as cv,numpy as np
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from render import flat,side,names,C,p2,p3,s2,s3,turning_offsets,color
ref=json.loads(Path('workshop-reference.json').read_text())
for f,h in ref['hashes'].items():assert sha256(Path(f).read_bytes()).hexdigest()==h,f
assert sha256(Path('pins.json').read_bytes()).hexdigest()==ref['pins_sha256']
pdf=canvas.Canvas('Workshop-vector-registration.pdf',pagesize=(1000,670))
for idx,(key,pivot,scale,file,which,pose) in enumerate([
 ('flat',p2,s2,'Radial-map-snapshot.png',names[:-1],turning_offsets(0)[:-1]),
 ('spatial',p3,s3,'Radial-3D-snapshot.png',names,turning_offsets(1))]):
 assert set(which)==set(ref[key])
 expected=np.array([ref[key][n] for n in which])
 assert np.allclose(pivot,ref[['flat_origin','side_origin'][idx]],atol=1e-9)
 err=np.linalg.norm(pivot+pose/scale-expected,axis=1)
 assert err.max()<1e-8
 im=cv.imread(file)
 for n,tip in zip(which,pivot+pose/scale):
  cv.line(im,tuple(np.rint(pivot*16).astype(int)),tuple(np.rint(tip*16).astype(int)),color[n],1,cv.LINE_AA,4)
  cv.circle(im,tuple(np.rint(tip*16).astype(int)),48,color[n],1,cv.LINE_AA,4)
 pdf.setFont('Helvetica-Bold',22);pdf.drawString(35,627,['Flat workshop photograph','Speed workshop photograph'][idx])
 pdf.setFont('Helvetica',14);pdf.drawString(35,600,f'{len(which)} original tips. Colored centerlines and tip rings are drawn from the archived workshop coordinates.')
 w=930;h=w*im.shape[0]/im.shape[1];pdf.drawImage(ImageReader(Image.fromarray(im[:,:,::-1])),35,565-h,w,h)
 pdf.showPage()
 print(key,len(which),'maximum native tip error in pixels',err.max())
pdf.save()
