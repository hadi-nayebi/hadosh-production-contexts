from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader,simpleSplit
from render import frame,durations
beats=[
    (
        'Remember this photograph? We gave each boat two numbers, one for size and one for history. Together, they gave its arrow a direction.',
        [5.1, 9.4],
        'The dot grows steadily into the first photograph. The tile dissolves, leaving the flat arrows exactly in place.',
    ),
    (
        'Then we added a third number for speed. From the side, we could see the arrows rise above the plane or dip below it.',
        [12.4, 16.0],
        'The same arrows turn at one fixed junction. Hold the registered speed photograph, then dissolve its background.',
    ),
    (
        'In our local boat space, some arrows point in opposite directions. If similar things point the same way, what makes these all boats?',
        [21.8, 26.6],
        'Return to the original radial view. Give the viewer time to look for the common direction. Hold the bare pattern before the origin retreats.',
    ),
    (
        'Seen head-on, we can only see how the boats differ. Imagine their shared starting point much farther back.',
        [29.25, 34.7],
        'The front view shows local differences. Hold a broad, soft halo before its radius shrinks continuously from 124 to 24.8 pixels at the retreating origin. Hold the small halo before turning.',
    ),
    (
        'From the side, we see how far they travel together. Their tips spread apart by only a little.',
        [38.4, 41.8],
        'Turn around the distant origin. Hold the entire shaft in frame. The independent wireframe hulls move right to left in a single procession.',
    ),
    (
        'This middle arrow is their average. Here in concept space, its direction stands for what these boats share. We’ll call it boatness.',
        [46.1, 51.8],
        'Draw the arithmetic mean from the common origin. The same procession continues above the complete shafts as the word boatness appears.',
    ),
    (
        'Look back along boatness. Those little differences at the tips give us the pattern we saw in our first photograph.',
        [55.3, 59.9],
        'Orbit back with the distant origin fixed. Once aligned, restore the near origin and the original radial snapshot. Hold the registered pose.',
    ),
    (
        'Here’s where our workshop map reached its limit. The houseboat and the cutter came close on size, age, and speed.',
        [64.7, 68.3],
        'Recover the workshop speed view. Identify the original photographed houseboat and cutter at their neighboring tips. End before purpose regrouping.',
    ),
]
if __name__=='__main__':
 c=canvas.Canvas('Direction-return-to-workshop-map.pdf',pagesize=(640,750))
 for index,(words,times,note) in enumerate(beats):
  c.setFont('Helvetica-Bold',21);c.drawString(32,710,f'Direction / Beat {45+index} / {durations[index]:g} seconds')
  for msg,y in [(words,670),(note,98)]:
   c.setFont('Helvetica',15)
   for line in simpleSplit(msg,'Helvetica',15,570):c.drawString(32,y,line);y-=20
  for j,t in enumerate(times):
   im=Image.fromarray(frame(round(30*t))[:,:,::-1]);c.drawImage(ImageReader(im),32,390-j*246,width=421,height=237)
  c.showPage()
 c.save()
