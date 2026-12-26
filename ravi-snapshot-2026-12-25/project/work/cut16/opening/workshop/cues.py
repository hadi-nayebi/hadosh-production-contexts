"""Unit 1 editorial placements. Native scene markers remain editable after build."""
# Starts are exact for this 30 fps cut. Word onsets are estimates.
LEAD = 26
BASE_TAKES = [
  ('B001', 1, 147, 'Have you ever wondered how a language model turns words into numbers without losing their meaning?', [(2, 'Have'), (7, 'you'), (10, 'ever'), (15, 'wondered'), (26, 'how'), (35, 'a'), (40, 'language'), (47, 'model'), (59, 'turns'), (69, 'words'), (79, 'into'), (88, 'numbers'), (100, 'without'), (117, 'losing'), (127, 'their'), (133, 'meaning?')]),
  ('B002', 190, 302, 'Suppose I gave you every word in English, and asked you to do one thing.', [(191, 'Suppose'), (200, 'I'), (207, 'gave'), (211, 'you'), (216, 'every'), (225, 'word'), (233, 'in'), (238, 'English,'), (247, 'and'), (264, 'asked'), (270, 'you'), (275, 'to'), (279, 'do'), (283, 'one'), (290, 'thing.')]),
  ('B003', 319, 463, 'Turn each word into numbers in such a way that a computer could understand what they mean.', [(320, 'Turn'), (326, 'each'), (334, 'word'), (342, 'into'), (349, 'numbers'), (359, 'in'), (370, 'such'), (376, 'a'), (381, 'way'), (388, 'that'), (401, 'a'), (404, 'computer'), (413, 'could'), (421, 'understand'), (437, 'what'), (448, 'they'), (452, 'mean.')]),
  ('B004', 475, 506, 'Where would you begin?', [(476, 'Where'), (484, 'would'), (489, 'you'), (492, 'begin?')]),
  ('B005', 538, 632, 'At a few points, we will stop just where that idea runs into trouble.', [(540, 'At'), (544, 'a'), (547, 'few'), (552, 'points,'), (565, 'we'), (567, 'will'), (571, 'stop'), (579, 'just'), (586, 'where'), (594, 'that'), (598, 'idea'), (606, 'runs'), (615, 'into'), (621, 'trouble.')]),
  ('B006', 647, 744, 'Before the answer appears, try to find the next move.', [(650, 'Before'), (665, 'the'), (670, 'answer'), (678, 'appears,'), (708, 'try'), (715, 'to'), (719, 'find'), (726, 'the'), (731, 'next'), (737, 'move.')]),
  ('B007', 757, 1007, 'Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built.', [(761, 'Starting'), (773, 'with'), (776, 'what'), (781, 'you'), (790, 'already'), (805, 'know'), (816, 'about'), (824, 'words'), (838, 'and'), (841, 'numbers,'), (863, 'you'), (867, 'can'), (871, 'discover'), (881, 'some'), (887, 'of'), (889, 'the'), (896, 'reasoning'), (910, 'behind'), (922, 'the'), (927, 'language'), (939, 'model'), (951, 'that'), (959, 'researchers'), (976, 'at'), (981, 'Google'), (993, 'built.')]),
  ('B008', 1045, 1178, 'And the picture you develop here will be one of our tools throughout the rest of the series.', [(1047, 'And'), (1057, 'the'), (1067, 'picture'), (1075, 'you'), (1080, 'develop'), (1088, 'here'), (1099, 'will'), (1109, 'be'), (1114, 'one'), (1120, 'of'), (1123, 'our'), (1127, 'tools'), (1136, 'throughout'), (1146, 'the'), (1151, 'rest'), (1156, 'of'), (1162, 'the'), (1165, 'series.')]),
  ('B009', 1195, 1247, 'Let’s try the simplest thing.', [(1202, 'Let’s'), (1211, 'try'), (1217, 'the'), (1221, 'simplest'), (1235, 'thing.')]),
]
TAKES=[(beat,start+LEAD,end+LEAD,line,[(n+LEAD,word) for n,word in words])
       for beat,start,end,line,words in BASE_TAKES]

def apply_lead(sc):
 """Shift the complete voice-relative edit as one. Never stretch a take."""
 import bpy
 if 'lead_frames' in sc:raise ValueError('Editorial timing already applied')
 for act in bpy.data.actions:
  for curve in act.fcurves:
   for k in curve.keyframe_points:
    k.co_ui.x+=LEAD
   curve.update()
 for o in sc.objects:
  for prop in ('arrival_frame','launch_frame'):
   if prop in o:o[prop]+=LEAD
  if 'contact_frames' in o:o['contact_frames']=[f+LEAD for f in o['contact_frames']]
 sc['lead_frames']=LEAD
 sc.frame_end+=LEAD

def attach(sc):
 import bpy
 guide=bpy.data.texts.new("START HERE • Unit 1")
 guide.write("""DIRECTION    /    SECTION ZERO    /    01     •     THE WORKSHOP

43 s   /   30 fps   /   frames 1–1290
Music leads for 26 frames. Spoken strips and picture cues share that offset.
The four tabletop labels rebound three times. The sign settles in two.
Find each parent’s contact_frames under Custom Properties.
This file opens at the first paired word landing. Shift + Left returns to frame 1.
Use the camera view and F12 for final lighting. Solid mode is a layout preview.
The timeline flags are the starts of the nine recording strips.
The named collections separate physical objects and performance controls.
To edit one passage select its parent in the Outliner, then adjust the keys in
the Dope Sheet or Graph Editor. Review a few frames on either side of the change.
The camera push is deliberately interrupted before the overhead view.

Selection guide
B001   B001 | Words, B001 | Numbers, B001 | LLM
B002   B002 | English, B002 | turning leaf 1–3
B003   B003 | First numbers, B003 | Curl
B004   B004 | Prompt card, B004 | Pencil • tip drives the stroke
B005   B005 | Junction, B005 | Alternative 1.1–2.6
B006   B006 | Two possibilities, B006 | next step
B007   B007 | Lamp, B007 | On the back bench, B007 | Google
B008   Book, tray and CRT release
B009   Camera | Wide → Tray, first sentence only

Find a spoken word below to locate its approximate frame. These notes describe
the original edit. Update the notes if you replace or retime the narration.
""")
 for beat,lo,hi,words,cues in TAKES:
  sc.timeline_markers.new(beat if beat!='B009' else 'B009 s1',frame=lo)
  guide.write('\n%s   %04d–%04d   %s\n'%(beat,lo,hi,words))
  for k,(f,word) in enumerate(cues,1):
   guide.write('%s.w%02d   F%04d    %s\n'%(beat,k,f,word))
 for l in sorted((__import__('pathlib').Path(__file__).resolve().parent.parent/'fonts').glob('*-OFL.txt')):
  bpy.data.texts.new(l.name).write(l.read_text())
 return guide
