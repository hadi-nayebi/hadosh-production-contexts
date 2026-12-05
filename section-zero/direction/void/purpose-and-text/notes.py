from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader,simpleSplit
from PIL import Image
from render import frame,durations
data=[
('Remember the first photograph we took? Each arrow on that tile gave a boat its direction in size and history.',[1.,4.3],'The original film cell starts growing as the bezel clears at 5:02.300; its width then increases linearly. Its sprockets reveal the void.'),
('We took a second photograph when we added speed. From the side, you could see the arrows rise above the grid or dip below it.',[10.2,14.0],'The speed snapshot fades in as a second film cell. The camera turns as the background fades from the arrows.'),
('The houseboat and the cutter came close on all three measures. Yet one was designed to be a home.',[16.5,20.5],'The two nameplates identify the neighboring tips. The houseboat brightens on the reference to home.'),
('We measure speed in knots. What would we measure for purpose? Look again at what all these boats have in common.',[24.,29.9],'Return from the speed view to the radial pattern. The comparison grid dissolves.'),
('Keep your eye on the tips. Imagine their starting point sliding far back behind the picture.',[31.2,36.3],'Track the XYZ reference as it recedes with the origin. Keep the tips near the original plane. The new common depth is three times the preceding cut.'),
('Now look from the side. See how far those arrows travel together, and how little their tips spread apart.',[38.0,42.4],'Start beside the tips. Turn and pull back to reveal the whole span and the distant axes.'),
('This middle arrow is their average. In our map, its direction stands for what these vessels share. We’ll call it boatness.',[45.2,49.3],'Grow the lavender average from the common origin to the arithmetic mean of the vessel tips.'),
('Look back along boatness. This time, group the tips by what each boat was built to do.',[55.2,58.6],'Rotate the local tip view. Color the teaching examples by their assigned purpose: home, patrol, sport or transport.'),
 ]
import json
speech=json.loads(Path(__file__).with_name('speech.json').read_text())
for i in (49,50):data[i-45]=(speech[str(i)],*data[i-45][1:])
for n,poses,note in [
 (53,[62.2,67.1],'A wider projection makes the region for human-made objects visible.'),
 (54,[69.8,75.7],'Natural objects and actions occupy other regions. Turn the view until each family forms a bundle.'),
 (55,[79.3,83.8],'Zoom into the house cluster. Rotate to reveal distance from the coast. The example cottage and farmhouse have similar sizes and construction years.'),
 (56,[86.2,91.0],'Move to bridges. Illustrative specimens compare length, construction year and span count.'),
 (57,[94.3,99.0],'Pull back through the cluster. Show the three family directions together.'),
 (58,[103.2,108.7],'Split the whole expression into five cl100k_base tokens. A bracket and separate arrow mark the contextual phrase.'),
 (59,[110.4,114.2],'Replace boatness with house. The resulting expression has four tokens.'),
 (60,[119,123.4],'Return to the boat direction and attach a shortened copy of the house vector at its tip.'),
 (61,[126,131.8],'Attach a shortened patrol vector at the same starting point to reach the cutter.'),
 (62,[134.4,139.7],'Complete the illustrated approximate sum, then name the text calculator.')]:
 data.append((speech[str(n)],poses,note))
def main():
 c=canvas.Canvas('Direction-Beats-45-62-notes.pdf',pagesize=(640,750))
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
