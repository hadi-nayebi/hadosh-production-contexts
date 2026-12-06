from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader,simpleSplit
from render import frame,durations,beat_ids
# Spoken text comes from the same alignment file as the review captions.
import json
shot_notes = {'45': 'The dot grows steadily into the first photograph. The photographed names take their identity colors. '
       'They dissolve with the tile, revealing the colored arrows and a diffuse halo at their origin.',
 '46': 'The colored arrows turn around the fixed junction with their names hidden. Hold the registered speed '
       'photograph, then dissolve its background.',
 '47': 'Keep the complete speed photograph projection. Orbit gently in depth and settle into its registered '
       'pose.',
 '48': 'Hold the same thirteen tips while the halo recedes.',
 '49': 'Let the halo finish its retreat. Start the turn almost imperceptibly, then reveal all thirteen long '
       'shafts from the speed view. Carry the wireframe boats across the top in one continuous procession.',
 '50': 'Ease the individual shafts to 60% opacity as the thicker, pale average grows from the common origin. '
       'The same procession continues above the complete shafts as the word boatness appears.',
 '51': 'Return to the registered speed projection around the arithmetic mean.',
 '52': 'Recover the workshop speed view. Identify houseboat and cutter at their neighboring tips. Reveal '
       'size, age and speed in sequence on the recorded words. End before purpose regrouping.',
 '53': 'Hold the photographed houseboat and cutter and show the measurement references.',
 '53a': 'Keep the three measured axes visible while the voice establishes the limit of this view.',
 '54': 'Fade the old measurement labels, regroup by purpose with the camera locked, then hold the fourteen '
       'boat names beside their four purpose categories. Dissolve the names and categories before the local '
       'turn.',
 '54a': 'Keep the purpose map settled. Show the cruise ship, then the houseboat, with the two ceramic '
        'examples next to their shared category. Fade the pair before the next turn.',
 '55': 'Draw the short dashed step from the mean tip to the houseboat. Let the viewer see both endpoints in '
       'the local pose before beginning the larger turn.',
 '56': 'Keep the original step visible. Translate and lengthen a parallel copy as it moves back to the '
       'shared origin.',
 '57': 'Land on the house direction. Begin the approach before resolving its neighboring shafts.',
 '58': 'Carry the distant-origin halo to the house focus as the camera turns down its mean. It expands into '
       'the new local-origin halo at arrival.',
 '59': 'Show example homes by floor area and age.',
 '60': 'Tilt the plane. Raise the four wood examples to the wood level.',
 '61': 'Reveal the brick and stone levels and their example homes.',
 '62': 'Hold the three selected properties; suggest rooms and location.',
 '63': 'Restore the house snapshot orientation, recede along the house shafts, and reveal their shared mean.',
 '64': 'Return from the common space to the local boats before the cutter question.',
 '65': 'Overlapping offsets lead from three boats to their purpose clusters.',
 '66': 'Recall the cabin and the manor beside the wide map. Their shared house direction stays visible '
       'before the material differences are traced.',
 '67': 'Separate size, age, location and speed as directions in the same map.',
 '68': 'Let the property keys close and let the clusters resolve into twelve means. The naturally occurring '
       'materials, manufactured examples and descriptive properties have distinct colors.',
 '69': 'Rotate the map after the twelve means have resolved. Fade the names during the turn, restore them in '
       'the settled view and leave the next discovery open.',
 '49a': 'Let the viewer compare the small spread at the tips with the shared distance traveled.',
 '56a': 'Hold the original dashed step at the boat. The parallel copy travels toward the common origin while '
        'the camera turns and the copy lengthens.',
 '63a': 'Withdraw along the house direction after restoring the local pose. The home fan contracts. House '
        'and boatness can be read from the common origin before approaching boats.',
 '65a': 'Keep the patrol path in view as sport and transport develop. Smaller, paler copies follow their own '
        'measured displacements.',
 '66a': 'Stagger wood, brick and stone transfers from the house cluster. Several stages of the journey are '
        'visible at once.',
 '67a': 'Open the boat and house tips. The boat view scrolls from size, history and speed to purpose. Then '
        'the house view switches material to location while retaining floor area and age. Keep the rest of '
        'the map in place.'}
shot_notes["60b"]="The wood tier rises on the spoken example after the viewer has considered the question."
shot_notes["60"]="Hold on the homes while the narrator asks which property to add. Leave time for an answer."
shot_notes["66"]="Approach the house tip and recover its twelve local examples before drawing material directions outward."
shot_notes.update({
 '68':'Rotate the individual means into natural materials, things built, and property regions in narration order.',
 '69':'Group patrol, sport and transport. Hold all four color regions before moving the origin.',
 '70':'Let the local halo recede. Reveal the long shared English direction while preserving its local chart.',
 '71':'Pull back from the English tip and reveal twelve named language charts around their shared origin.',
 '72':'Approach English boat, travel to the matching Spanish direction, and settle on barco.',
 '73':'Pull back from Spanish and hold all twelve language maps together.'})
shot_notes["74"]="Follow the two parallel illustrative word offsets in the English local map."
shot_notes["75"]="Recall the 2017 translation experiments. Return to the full language map and pulse the three languages." 
shot_notes["49"] += " Shade the taper and join the actual local endpoints as the imagined fourth axis is introduced."
shot_notes["67a"] += " The faceted surfaces change with the local samples." 
shot_notes["76"]="Show the boat word in English, German and French beside the three matching directions. Hold, then recover the full map." 
shot_notes["67b"]="Hold the English concept map as the narration connects these illustrative directions to learning from text. Let the local property labels settle before regrouping."
rows=json.loads(Path(__file__).with_name("review-word-timing.json").read_text())
beats=[(r["line"],[],shot_notes[r["beat"]]) for r in rows if r["beat"]!="entry"]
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
