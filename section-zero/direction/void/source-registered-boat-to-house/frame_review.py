"""Make a dated-by-time picture review from the actual encoded, captioned section."""
from pathlib import Path
import sys
import json
import cv2 as cv
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

PAGES = [
 ('Two saved photographs', [('45',.06,'Continuous entry'),('45',.66,'Workshop photograph'),('46',.20,'Same pivot, independent speed'),('46',.78,'Speed photograph')]),
 ('One group in a larger space', [('47',.72,'Local speed pose'),('48',.65,'Receding local origin'),('49',.33,'First signs of shaft length'),('49a',.60,'Wider bundle')]),
 ('What the boats share', [('50',.15,'Shared direction emerges'),('50',.76,'Boatness and vessel wireframes'),('51',.67,'Shaft resolves into the tip'),('52',.87,'Workshop measurements return')]),
 ('Purpose and the houseboat', [('54',.94,'Purpose arrangement settles'),('54a',.72,'Two ways to stay aboard'),('55',.78,'Local houseboat displacement'),('56',.79,'Parallel copy on its way back')]),
 ('Home as another cluster', [('57',.52,'House direction'),('58',.78,'Approach to the cluster'),('59',.53,'Size and age of twelve homes'),('60b',.71,'Wood construction tier')]),
 ('Back from the homes', [('61',.64,'Brick and stone tiers'),('63',.50,'Leaving the home examples'),('63a',.60,'Tracing the common origin'),('64',.72,'Boat arrangement recovered')]),
 ('Tracing the other differences', [('65',.66,'Cutter and the patrol direction'),('65a',.58,'Sport and transport'),('66',.60,'The two home examples recur'),('66a',.74,'Material directions emerge')]),
 ('Local property windows', [('67a',.09,'Two local charts within the map'),('67a',.37,'Boat grouping changes to purpose'),('67a',.75,'House grouping changes to location'),('68',.48,'Local fans begin to resolve')]),
 ('Concept regions', [('68',.31,'Natural materials'),('68',.81,'Things built and properties'),('69',.62,'Activities join'),('69',.95,'Four visible regions')]),
 ('Language space', [('70',.80,'English direction'),('71',.95,'Twelve local maps'),('72',.88,'Spanish boat direction'),('73',.98,'Settled language map')]),
 ('Relationships and translation', [('74',.40,'First offset'),('74',.88,'Two parallel offsets'),('75',.72,'Translation examples'),('76',.50,'Translation comparison')])
]

def build(movie, output):
    info=json.loads(Path('review-clock.json').read_text())
    poses={}
    start=7
    for beat,duration in info:
        poses[beat]=(start,duration)
        start+=duration
    cap=cv.VideoCapture(str(movie))
    assert cap.isOpened(),movie
    pdf=Canvas(str(output),pagesize=(1100,810))
    pdf.setTitle('Direction | frames from the section review')
    for title,entries in PAGES:
        pdf.setFillColorRGB(.032,.055,.071);pdf.rect(0,0,1100,810,fill=1,stroke=0)
        pdf.setFillColorRGB(.94,.94,.92);pdf.setFont('Helvetica-Bold',23);pdf.drawString(27,765,title)
        for idx,(beat,fraction,label) in enumerate(entries):
            s,d=poses[beat]
            frame=round((s+d*fraction)*30)
            cap.set(cv.CAP_PROP_POS_FRAMES,frame)
            ok,img=cap.read()
            assert ok,(beat,frame)
            picture=Image.fromarray(cv.cvtColor(img,cv.COLOR_BGR2RGB))
            x=27+(idx%2)*533;y=404-(idx//2)*360
            pdf.drawImage(ImageReader(picture),x,y,width=510,height=510*img.shape[0]/img.shape[1])
            pdf.setFillColorRGB(.94,.94,.92);pdf.setFont('Helvetica',14)
            secs=frame/30
            pdf.drawString(x,y-20,f'{int(secs)//60}:{secs%60:04.1f}   {label}')
        pdf.showPage()
    pdf.save()
    cap.release()

if __name__=='__main__':
    build(Path(sys.argv[1]),Path('Direction-local-to-concept-frames.pdf'))
