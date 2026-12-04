from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for family,style in [('OpenSans','Regular'),('OpenSansBold','Bold')]:
 pdfmetrics.registerFont(TTFont(family,'/usr/share/fonts/truetype/open-sans/OpenSans-'+style+'.ttf'))
D=Path(__file__).resolve().parent
c=canvas.Canvas(str(D/'Beat-45-production.pdf'),pagesize=(700,780))
c.setFillColor(HexColor('#0c2024'));c.rect(0,0,700,780,fill=1,stroke=0)
def line(y,text,size=12,bold=False,color='#e4e9df'):
 c.setFont('OpenSansBold' if bold else 'OpenSans',size);c.setFillColor(HexColor(color));c.drawString(36,y,text)
line(733,'Direction / Beat 45',26,True)
line(704,'5:04.567 to 5:09.967     |     162 frames at 30 fps     |     Editorial review')
line(659,'On the cutter or the houseboat, a dial marked in knots',18,True)
line(634,'could tell you how fast you\'re going.',18,True)
for x,y,n,t in [(36,409,23,'Cutter emerges'),(359,409,47,'Houseboat joins'),(36,198,83,'The speed dial becomes readable'),(359,198,130,'Both tips hold while the needle settles')]:
 c.drawImage(str(D/f'pose-{n}.jpg'),x,y,305,171.56)
 c.setFillColor(HexColor('#c4ddcb'));c.setFont('OpenSans',11);c.drawString(x,y-17,t)
line(141,'Background and independent objects',14,True)
line(117,'The approved dark volume and centered dot form the background. Both solid arrows share')
line(98,'one chart root. Each owns its mesh, tip, leader, ceramic nameplate and text. The dial and')
line(79,'needle have separate controls. Rotate the plot root or orbit the camera for later views.')
line(46,'First new frame 9137   |   Last displayed frame 9298   |   Next frame 9299',11,False,'#9ab4ad')
c.save()
