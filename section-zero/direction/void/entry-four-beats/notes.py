from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader,simpleSplit
from render import frame,durations
beats=[
 ('Remember the first photograph we took? We gave each boat two numbers, one for size and one for history. Together, they gave its arrow a direction.',[5.5,9.6],'The first photograph grows from the dot. The film and tile dissolve in place, leaving the directions on the plane.'),
 ('We took a second photograph when we added a third number for speed. From the side, you could see the arrows rise above the grid or dip below it.',[12.2,15.5],'The boat tips move into the speed view around a single fixed origin. The registered second photograph appears, holds and dissolves to the same three-dimensional arrows.'),
 ('Place a passenger catamaran beside our houseboat. In this example, they’re close in size, age, and speed.',[21,24],'After the saved photo dissolves, add a separate passenger catamaran near the houseboat. The proximity is a choice in this teaching model.'),
 ('We measure speed in knots. What would we measure for purpose? Look again at what all these boats have in common.',[27.5,33.4],'Let the question land. Ease back to the radial view and hold it before the distant-origin beat.')]
beats.extend([
 ('Keep your eye on the tips. Imagine their starting point sliding far back behind the picture.',[35.8,40.6],'Move the origin away with the tips fixed; shrink its halo.'),
 ('Now look from the side. See how far those arrows travel together, and how little their tips spread apart.',[44,48.2],'After the retreat, turn the camera and widen the shot to show the full shafts.'),
 ('This middle arrow is their average. In our map, its direction stands for what these vessels share. We’ll call it boatness.',[50.8,55.8],'Grow the mean in a distinct color.'),
 ('Look back along that arrow. The boats still differ, and those small differences give us the pattern in our first photograph.',[59,64],'Turn back with the tips fixed. Restore the near origin only after the camera settles. Hold the registered radial pattern.'),
 ('Now group the boats by purpose. Our houseboat was designed to be a home. This catamaran was built to carry passengers.',[66,72],'Hold the camera still. Follow both named tips from their previous positions into distinct purpose groups. End here before adding directions from other concepts.')
])
if __name__=='__main__':
 c=canvas.Canvas('Two-three-numbers-beat-notes.pdf',pagesize=(640,750))
 for index,(words,times,note) in enumerate(beats):
  c.setFont('Helvetica-Bold',21);c.drawString(32,710,f'Direction / Beat {45+index} / {durations[index]:g} seconds')
  for msg,y in [(words,670),(note,98)]:
   c.setFont('Helvetica',15)
   for line in simpleSplit(msg,'Helvetica',15,570):c.drawString(32,y,line);y-=20
  for j,t in enumerate(times):
   im=Image.fromarray(frame(round(30*t))[:,:,::-1]);c.drawImage(ImageReader(im),32,390-j*246,width=421,height=237)
  c.showPage()
 c.save()
