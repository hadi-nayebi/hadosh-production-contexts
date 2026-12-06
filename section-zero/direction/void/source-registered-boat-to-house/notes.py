from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader,simpleSplit
from render import frame,durations,beat_ids
beats=[
    (
        'Remember this photograph? We gave each boat two numbers, one for size and one for history. Together, they gave its arrow a direction.',
        [5.1, 9.4],
        'The dot grows steadily into the first photograph. The photographed names take their identity colors. They dissolve with the tile, revealing the colored arrows and a diffuse halo at their origin.',
    ),
    (
        'Then we gave speed its own axis. That third number lifted some arrows above the plane and sent others below it.',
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
        'As we pierce the plane of the local boat map, a higher dimension comes into view. The arrows travel almost together.',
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
        'Our workshop map had a limit. The houseboat and the cutter came close on size, age, and speed.',
        [64.7, 68.3],
        'Recover the workshop speed view. Identify houseboat and cutter at their neighboring tips. Reveal size, age and speed in sequence on the recorded words. End before purpose regrouping.',
    ),
    (
        'One was designed to be a home. The other was built to patrol. Where could we put that difference on our three axes?',
        [70, 76],
        'Hold the photographed houseboat and cutter and show the measurement references.',
    ),
    ('A boat has many more properties. We chose three because we can picture three dimensions at once.', [78,83], "Keep the three measured axes visible while the voice establishes the limit of this view."),
    (
        'Here we can choose a different view. Group the boats by purpose, and similar directions now mean similar uses.',
        [80, 84],
        'Fade the old measurement labels, regroup by purpose with the camera locked, then hold the fourteen boat names beside their four purpose categories. Dissolve the names and categories before the local turn.',
    ),
    ("Some boats carry goods. Others are built for sport or patrol. A cruise ship and a houseboat both make room for people to stay aboard.", [85,90], "Hold the purpose arrangement and cue each category as it is spoken."),
    (
        'Here’s the houseboat. That little step from the tip of boatness sets it apart. Where does that direction come from?',
        [89, 93],
        'After the local orientation is restored, retreat and turn. Draw the displacement from the boat mean to the houseboat tip.',
    ),
    (
        'Let’s take a copy of that step back to the common origin. As it grows, keep an eye on which way it points.',
        [97, 102],
        'Keep the original step visible. Translate and lengthen a parallel copy as it moves back to the shared origin.',
    ),
    (
        'That direction represents the concept of a house. In our map, boatness borrows a little of it to give us houseboat.',
        [106, 110],
        'Land on the house direction. Begin the approach before resolving its neighboring shafts.',
    ),
    (
        'As we draw closer, the house arrow resolves into a cluster. The direction we followed was its average.',
        [115, 120.7],
        'Carry the distant-origin halo to the house focus as the camera turns down its mean. It expands into the new local-origin halo at arrival.',
    ),
    ("Just as we did with boats, we can spread these homes out by size and age. Here, floor area measures size.", [123, 126], "Show example homes by floor area and age."),
    ("For the third value, let’s use the main building material. Watch the wooden homes rise to the same level.", [130, 135], "Tilt the plane. Raise the four wood examples to the wood level."),
    ("Brick and stone each get a level of their own. The height tells us which material, not how much.", [139, 143], "Reveal the brick and stone levels and their example homes."),
    ("We could record location or the number of rooms, too. We’re choosing three properties at a time so we can see them.", [148, 152], "Hold the three selected properties; suggest rooms and location."),
    ("Pull back from the homes. Their arrows draw together again, and the direction they share comes back into view.", [156, 161], "Restore the house snapshot orientation, recede along the house shafts, and reveal their shared mean."),
    ("Follow the boats into their local map again. The step toward the houseboat led us to homes. Where does the cutter’s step lead?", [164, 170], "Return from the common space to the local boats before the cutter question."),
    ("The cutter leads us toward patrol. Other boats point us toward sport and transport. Each small step opens into another cluster.", [174, 176], "Overlapping offsets lead from three boats to their purpose clusters."),

    ('Homes give us directions too. Follow the differences between their materials, and we find wood, brick, and stone.', [], 'Offset copies leave the house direction for the three materials.'),
    ('A home can also be described by its size or its age. For a boat, we measured speed as well.', [], 'Separate size, age, location and speed as directions in the same map.'),
    ('Now each cluster leaves one arrow behind. Wood and stone sit alongside things we build, activities, and even ideas like speed.', [], 'All twelve averages settle around one pivot.'),
    ('Turn this map and its depth comes into view. Each direction we can see once filled a whole map of its own.', [], 'Orbit the twelve concept directions with genuine depth parallax.'),
]
if __name__=='__main__':
 c=canvas.Canvas('Direction-from-boat-to-house.pdf',pagesize=(640,750))
 for index,(words,times,note) in enumerate(beats):
  c.setFont('Helvetica-Bold',21);c.drawString(32,710,f'Direction / Beat {beat_ids[index]} / {durations[index]:g} seconds')
  for msg,y in [(words,670),(note,98)]:
   c.setFont('Helvetica',15)
   for line in simpleSplit(msg,'Helvetica',15,570):c.drawString(32,y,line);y-=20
  start=sum(durations[:index])
  for j,t in enumerate([start+durations[index]*.24,start+durations[index]*.75]):
   im=Image.fromarray(frame(round(30*t))[:,:,::-1]);c.drawImage(ImageReader(im),32,390-j*246,width=421,height=237)
  c.showPage()
 c.save()
