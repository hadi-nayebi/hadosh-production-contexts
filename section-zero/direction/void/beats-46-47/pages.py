from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
D=Path(__file__).resolve().parent
for name,weight in [('Open','Regular'),('OpenBold','Semibold')]:
 pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/open-sans/OpenSans-'+weight+'.ttf'))
def page(number,title,time,script,poses,visuals,layers):
 c=canvas.Canvas(str(D/f'Beat-{number}-production.pdf'),pagesize=(720,810));c.setTitle(f'Section Zero | Beat {number} | {title}')
 c.setFillColor(HexColor('#0b1c20'));c.rect(0,0,720,810,fill=1,stroke=0)
 def words(y,text,size=12,font='Open',color='#dfebe3',width=648):
  c.setFillColor(HexColor(color));c.setFont(font,size)
  for line in simpleSplit(text,font,size,width):
   c.drawString(36,y,line);y-=size*1.43
  return y
 words(769,'HADOSH ACADEMY   /   SECTION ZERO   /   DIRECTION',10,'OpenBold','#a8cec1')
 words(724,f'Beat {number}   {title}',23,'OpenBold')
 words(693,time,11,'Open','#bbd7d0')
 words(649,script,18,'OpenBold')
 for i,(n,caption) in enumerate(poses):
  x=36+(i%2)*330;y=408-(i//2)*166
  c.drawImage(str(D/f'pose-{n}.jpg'),x,y,308,144,preserveAspectRatio=True,anchor='c')
  c.setFillColor(HexColor('#c3d4ce'));c.setFont('Open',10);c.drawString(x+8,y-12,caption)
 y=words(194,'Picture and timing',12,'OpenBold');y=words(y-2,visuals,11)
 y=words(y-13,'Background and independent scene objects',12,'OpenBold');words(y-2,layers,11)
 c.showPage();c.save()
page(46,'A dial for home','5:09.967 to 5:17.867    /    237 frames    /    7.90 s',
'You can hear what a houseboat was built for in its name. What would one tick on a dial for home mean?',
[(1,'Continue from the speed reading.'),(45,'The familiar houseboat returns.'),(154,'The dial has a word and no scale.'),(205,'Hold for the viewer to try a unit.')],
'Bring in the houseboat on its name. Warm the cabin windows as its purpose is recalled. Withdraw the needle, scale and numerals as the narrator asks about a tick. Hold the unmarked face through the end of the question.',
'Use the locked dark volume and the existing two arrows. The ceramic houseboat has a separate hull, roof, cabin and glazed portholes. The dial casing, graduations, numerals, needle and unit remain independently editable.')
page(47,'One arrow, two relationships','5:17.867 to 5:26.467    /    258 frames    /    8.60 s',
'A houseboat is a home like a cottage, and a vessel like a cutter. How could one arrow show both?',
[(238,'The dial begins to recede.'),(284,'Match the warm windows.'),(334,'Compare the two hulls.'),(395,'Return the eye to the houseboat arrow.')],
'Replace the dial with the cottage. Match its window light to the houseboat cabin, then introduce the cutter and pick out both hulls. On the final question, light the houseboat arrow; leave the two vessels in place while the viewer considers it.',
'The same dark background and camera carry through. Cottage, nameplate, window light, cutter, houseboat, hull accents and arrow emphasis have independent controls. Both arrows retain their original coordinates.')
