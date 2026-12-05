from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader,simpleSplit
from render import frame,durations
beats=[
 ("Remember this photograph? We gave each boat two numbers, one for size and one for history. Together, they gave its arrow a direction.",[5.1,9.4],"The dot grows steadily into the first photograph. The tile dissolves, leaving the flat arrows exactly in place."),
 ("Then we added a third number for speed. From the side, we could see the arrows rise above the plane or dip below it.",[12.4,16.0],"The same arrows turn at one fixed junction. Hold the registered speed photograph, then dissolve its background."),
 ("Those directions helped us tell the boats apart. But they’re all boats. Where in this picture can we see what they share?",[21.8,26.6],"Return to the original radial view. Give the viewer time to look for the common direction. Hold the bare pattern before the origin retreats.")
]
beats.extend([
 ("Keep your eye on the tips. Imagine their starting point sliding far back behind the picture.",[29.25,34.6],"Hold the photographed radial tips fixed. The local halo shrinks with the receding origin."),
 ("Now look from the side. See how far those arrows travel together, and how little their tips spread apart.",[38.4,41.8],"Turn around the distant origin. Hold the entire shaft in frame. The independent wireframe hulls move right to left in a single procession."),
 ("This middle arrow is their average. Here in concept space, its direction stands for what these boats share. We’ll call it boatness.",[46.1,51.8],"Draw the arithmetic mean from the common origin. The same procession continues above the complete shafts as the word boatness appears.")
])
if __name__=='__main__':
 c=canvas.Canvas('Direction-through-boatness.pdf',pagesize=(640,750))
 for index,(words,times,note) in enumerate(beats):
  c.setFont('Helvetica-Bold',21);c.drawString(32,710,f'Direction / Beat {45+index} / {durations[index]:g} seconds')
  for msg,y in [(words,670),(note,98)]:
   c.setFont('Helvetica',15)
   for line in simpleSplit(msg,'Helvetica',15,570):c.drawString(32,y,line);y-=20
  for j,t in enumerate(times):
   im=Image.fromarray(frame(round(30*t))[:,:,::-1]);c.drawImage(ImageReader(im),32,390-j*246,width=421,height=237)
  c.showPage()
 c.save()
