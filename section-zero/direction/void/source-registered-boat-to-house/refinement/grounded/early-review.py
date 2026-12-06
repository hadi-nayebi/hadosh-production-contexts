"""Write the per-beat review of the retained picture passage."""
import json
from pathlib import Path

OBSERVED={
"45":"The centered point gives way to the original two-dimensional photo. Size and history still have a visual referent.",
"46":"Speed has its own axis and the photographed plane gives the up/down move a reference.",
"47":"The motion holds the same example boats while the narration changes the question from differences to what makes them boats.",
"48":"The origin moves back while the individual tips remain legible. The span of the rays teaches the new view.",
"49":"The additional-direction thought experiment keeps the existing examples. Use the encoded version of the reading in the transcript.",
"49a":"The tips hold long enough to compare their spread to the distance from the origin.",
"50":"The center ray comes from the actual fan of workshop boats. The timing lets the viewer distinguish it from the members.",
"51":"The same shaft is used to recall the second photograph. There is no unrelated camera reset just to introduce the boat group.",
"52":"The two close workshop measurements remain on the houseboat and cutter comparisons.",
"53":"The houseboat and cutter remain the two specific examples while the narration shifts from the measurements to purpose.",
"53a":"The three original properties stay available as the narration explains why only three were chosen.",
"54":"The colors separate purposes and keep the change readable while the camera holds.",
"54a":"The ceramic cruise ship and houseboat give the live-on-board edge of the purpose map an actual example.",
"55":"The short houseboat step remains visible at its original origin before the larger copy appears.",
"56":"The parallel copy preserves its direction on the move to the common origin.",
"57":"The visual house arrow lands. The previous explanation leaned on unclear pronouns and an awkward neologism handoff. Replace the voice.",
"58":"The house ray broadens into the smaller local group the viewer was just asked to inspect.",
"59":"The house examples and their independent comparisons by area and age are legible together.",
"60":"The earlier speed axis gives the house comparison a concrete question to answer.",
"60b":"The wood examples rise from their registered positions on the equivalent part of the new demonstration.",
"61":"Brick and stone occupy distinct levels while the speaker explains what the levels stand for.",
"62":"The speaker names other possible properties without making the visual claim that these are all the dimensions.",
"63":"The house fan contracts around the original mean rather than dissolving into another unrelated example.",
"63a":"The boats and homes recover a shared starting point in the wider map.",
"64":"The late camera instruction preceded a repeated recap of the houseboat. Replace it with the purpose contrast and question.",
"65":"The cutter's actual offset moves back in sight of the shared origin. Name the action and destination plainly.",
"65a":"Past cutter and houseboat results give the smaller sport and transport offsets a prior reference.",
"66":"The cabin and manor pairing keeps house a recognizable category before making material comparisons.",
"66a":"The materials named in speech have their own visibly related directions.",
"67":"The technical descriptors turn into directions on the same map, keeping the examples in one world.",
"67a":"The actual local tip shapes remain available independently; this is the image the ending now recalls.",
"67b":"The early training-text seed was worth keeping. Its promise to return later interrupted the grouping and duplicated the prior end narration.",
"68":"Three map neighborhoods become legible in the picture. Replace the non-specific prompt and fragmented categories with direct audible groups.",
"69":"The active-use cluster completes the family list started one beat earlier.",
"70":"The common English map becomes the source for the next language comparison.",
"71":"The original approach to more languages continues the same common-origin geometry.",
"72":"The viewer can follow the same familiar meaning from boat to barco.",
"73":"The twelve-language map settles in view, giving the revised missing-word puzzle a fixed starting point."
}
base=Path(__file__).parent
data=json.loads((base/'prefix-audit.json').read_text())
assert set(data)==set(OBSERVED)
print('# Early computer passage · before the rebuilt dictionary sequence\n')
print('These beats retain their encoded picture. The five updated readings sit in three bounded audio windows. Times use the computer cut.\n')
print('| Beat | Computer time | Reviewed observation |\n|---|---|---|')
for beat,p in data.items():
    t=p['start']
    print(f'| {beat} | {int(t)//60}:{t%60:06.3f} | {OBSERVED[beat]} |')
