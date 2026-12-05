from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader,simpleSplit
from render import frame,durations
beats=[
    (
        'Remember this photograph? We gave each boat two numbers, one for size and one for history. Together, they gave its arrow a direction.',
        [5.1, 9.4],
        'The dot grows steadily into the first photograph. The photographed names take their identity colors. They dissolve with the tile, revealing the colored arrows and a diffuse halo at their origin.',
    ),
    (
        'Then we added a third number for speed. From the side, we could see the arrows rise above the plane or dip below it.',
        [12.4, 16.0],
        'The colored arrows turn around the fixed junction with their names hidden. Hold the registered speed photograph, then dissolve its background.',
    ),
    (
        'In our local boat space, some arrows point in opposite directions. If similar things point the same way, what makes these all boats?',
        [21.8, 26.6],
        'Return to the original radial view. Give the viewer time to look for the common direction. Hold the bare pattern before the origin retreats.',
    ),
    (
        'Seen head-on, we can only see how the boats differ. Imagine their shared starting point much farther back.',
        [29.25, 34.7],
        'The front view shows local differences. Keep the local halo visible as its radius shrinks continuously from 124 to 24.8 pixels at the retreating origin. Hold the small halo before turning.',
    ),
    (
        'From the side, we see how far they travel together. Their tips spread apart by only a little.',
        [38.4, 41.8],
        'Turn around the distant origin. Hold the entire shaft in frame. The independent wireframe hulls move right to left in a single procession.',
    ),
    (
        'This middle arrow is their average. Here in concept space, its direction stands for what these boats share. We’ll call it boatness.',
        [46.1, 51.8],
        'Ease the individual shafts to 60% opacity as the thicker, pale average grows from the common origin. The same procession continues above the complete shafts as the word boatness appears.',
    ),
    (
        'Look back along boatness. Those little differences at the tips give us the pattern we saw in our first photograph.',
        [55.3, 59.9],
        'Follow the fully visible average through the return turn. The camera reframes the cluster as a unit, and the shaft foreshortens to the arithmetic center of its projected tips. Keep that tip as the local origin through the next turn.',
    ),
    (
        'Here’s where our workshop map reached its limit. The houseboat and the cutter came close on size, age, and speed.',
        [64.7, 68.3],
        'Recover the workshop speed view. Identify houseboat and cutter at their neighboring tips. Reveal size, age and speed in sequence on the recorded words. End before purpose regrouping.',
    ),
    (
        'One was designed to be a home. The other was built to patrol. Where could we put that difference on our three axes?',
        [70, 76],
        'Hold the photographed houseboat and cutter and show the measurement references.',
    ),
    (
        'Inside the computer, we can choose different directions for our map. Let’s arrange these same boats by what they were built to do.',
        [80, 84],
        'Fade the old measurement labels, regroup by purpose with the camera locked, then hold all thirteen boat names beside their four purpose categories. Dissolve the names and categories before the local turn.',
    ),
    (
        'Start at the tip of boatness and look toward the houseboat. What does that little step tell us?',
        [89, 93],
        'After the local orientation is restored, retreat and turn. Draw the displacement from the boat mean to the houseboat tip.',
    ),
    (
        'Let’s take a copy of that step back to the common origin. As it grows, keep an eye on which way it points.',
        [97, 102],
        'Keep the original step visible. Translate and lengthen a parallel copy as it moves back to the shared origin.',
    ),
    (
        'At this scale, it lines up with the average direction of a whole family of homes. That little step pointed toward house.',
        [106, 110],
        'Reveal the house vectors around that direction and name their mean. Hold both clusters in the wide view.',
    ),
    (
        'Look along the house direction. Just as we found different boats at the tip of boatness, we find different homes here.',
        [115, 120.7],
        'Carry the distant-origin halo to the house focus as the camera turns down its mean. It expands into the new local-origin halo at arrival.',
    ),
]
if __name__=='__main__':
 c=canvas.Canvas('Direction-from-boat-to-house.pdf',pagesize=(640,750))
 for index,(words,times,note) in enumerate(beats):
  c.setFont('Helvetica-Bold',21);c.drawString(32,710,f'Direction / Beat {45+index} / {durations[index]:g} seconds')
  for msg,y in [(words,670),(note,98)]:
   c.setFont('Helvetica',15)
   for line in simpleSplit(msg,'Helvetica',15,570):c.drawString(32,y,line);y-=20
  for j,t in enumerate(times):
   im=Image.fromarray(frame(round(30*t))[:,:,::-1]);c.drawImage(ImageReader(im),32,390-j*246,width=421,height=237)
  c.showPage()
 c.save()
