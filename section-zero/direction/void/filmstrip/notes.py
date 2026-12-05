from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader,simpleSplit
from PIL import Image
from render import frame,durations
data=[
('Remember the first photograph we took? Each arrow on that tile gave a boat its direction in size and history.',[1.,4.3],'The original film cell grows from the center of the locked dot. Its sprockets reveal the void.'),
('We took a second photograph when we added speed. From the side, you could see the arrows rise above the grid or dip below it.',[10.2,14.0],'The speed snapshot fades in as a second film cell. The camera turns as the background fades from the arrows.'),
('The houseboat and the cutter came close on all three measures. Yet one was designed to be a home.',[16.5,20.5],'The two nameplates identify the neighboring tips. The houseboat brightens on the reference to home.'),
('We measure speed in knots. What would we measure for purpose? Look again at what all these boats have in common.',[24.,29.9],'Return from the speed view to the radial pattern. The comparison grid dissolves.'),
('Keep your eye on the tips. Imagine their starting point sliding far back behind the picture.',[31.2,36.3],'Track the XYZ reference as it recedes with the origin. Keep the tips near the original plane. The new common depth is three times the preceding cut.'),
('Now look from the side. See how far those arrows travel together, and how little their tips spread apart.',[38.0,42.4],'Start beside the tips. Turn and pull back to reveal the whole span and the distant axes.'),
('This middle arrow is their average. In our map, its direction stands for what these vessels share. We’ll call it boatness.',[45.2,49.3],'Grow the lavender average from the common origin to the arithmetic mean of the vessel tips.'),
('Look back along that arrow. The boats still differ, and those small differences give us the pattern in our first photograph.',[54.5,59.1],'Turn the viewing direction toward the mean and hold on the familiar end-on pattern.')]
def main():
 c=canvas.Canvas('Filmstrip-Beats-45-52-notes.pdf',pagesize=(640,750))
 for i,(line,times,note) in enumerate(data):
  c.setFont('Helvetica-Bold',22);c.drawString(32,700,f'Direction   /   Beat {45+i}   /   {durations[i]:g} s')
  for y,txt in [(661,line),(108,note)]:
   c.setFont('Helvetica',14)
   for phrase in simpleSplit(txt,'Helvetica',14,570):c.drawString(32,y,phrase);y-=19
  for j,t in enumerate(times):
   im=Image.fromarray(frame(round(30*t))[:,:,::-1])
   c.drawImage(ImageReader(im),32,394-j*246,width=405,height=228)
  c.showPage()
 c.save()
if __name__=='__main__':main()
