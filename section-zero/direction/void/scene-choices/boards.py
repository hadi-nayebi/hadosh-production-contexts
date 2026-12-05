from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
D=Path(__file__).resolve().parent
F='/usr/share/fonts/truetype/open-sans/'
def font(px,b=False):return ImageFont.truetype(F+('OpenSans-Semibold.ttf' if b else 'OpenSans-Regular.ttf'),px)
W=1080;M=40;SW=W-2*M;SH=round(SW*9/16)
BG='#f2eee4';TEXT='#163434';SMALL='#385654'
src=Image.open(D.parent/'work/src/Computer-void-start.png').convert('RGBA')
options={
'A':('Carry the tray inside','The ceramic tray keeps the map grounded through the first turn.',[
('The tabletop map returns','The celadon rim, amber speedboat and low green pair return together.'),
('Move closer to the pair','The camera follows the two low arrows. The other names recede.'),
('Turn around the tray','The rim gives the eye a fixed reference as the fan turns in depth.')]),
'B':('Carry the reference plane','A quiet grid takes the place of the tray and can turn with the map.',[
('The same map returns','The arrows keep their tabletop bearings. A thin plane crosses their origin.'),
('Find the houseboat and cutter','The camera eases closer. Both tips still sit below the speed reference.'),
('Lift and turn the view','The grid opens up as the camera rises. The vessel coordinates stay fixed.')]),
'C':('Start with the two neighbors','Only the pair returns at first. The wider family appears around it.',[
('Pick up the last comparison','The houseboat and cutter grow down from the dot at their tabletop angles.'),
('Bring back the family','The other arrows return around the pair. Only the two names stay visible.'),
('Look around the free-floating fan','A camera turn reveals depth. The two green tips remain neighbors.')])}
def make(title,sub,items,path):
 h=177+len(items)*(SH+104)+18
 im=Image.new('RGB',(W,h),BG);d=ImageDraw.Draw(im)
 d.text((M,28),'HADOSH ACADEMY   /   DIRECTION',font=font(19,1),fill=SMALL)
 d.text((M,60),title,font=font(48,1),fill=TEXT)
 d.text((M,131),sub,font=font(23),fill=SMALL)
 for k,(frame,lead,note) in enumerate(items):
  y=177+k*(SH+104)
  im.paste(frame.convert('RGB').resize((SW,SH),Image.Resampling.LANCZOS),(M,y))
  d.text((M,y+SH+10),lead,font=font(27,1),fill=TEXT)
  assert d.textlength(note,font=font(22))<=SW
  d.text((M,y+SH+50),note,font=font(22),fill=SMALL)
 im.save(path,quality=94,subsampling=0,optimize=True)
files=[]
for c,(title,sub,notes) in options.items():
 items=[(Image.alpha_composite(src,Image.open(D/f'{c}{i}.png').convert('RGBA')),lead,note) for i,(lead,note) in enumerate(notes,1)]
 path=D/f'Computer-scene-{c}.jpg';make(c+'   '+title,sub,items,path);files.append(path)
make('The transition we are revising','Three frames from the film. The computer begins at the centered dot.',[
 (Image.open(D/'table.jpg'),'The last tabletop map','The low green pair and the fan above the tray establish where to look.'),
 (src,'The approved entry','The camera has crossed the screen. A single dot holds in the dark.'),
 (Image.open(D/'previous47.jpg'),'The current inside scene','The pair now points up and right, with separate objects on either side.')],D/'reference.jpg')
pdf=canvas.Canvas(str(D/'Inside-the-computer-scene-choices.pdf'),pagesize=(540,h:=Image.open(files[0]).height/2))
pdf.setTitle('Section Zero | Three ways to continue the tabletop map')
for p in [D/'reference.jpg',*files]:
 pdf.drawImage(ImageReader(str(p)),0,0,540,h)
 pdf.showPage()
pdf.save()
