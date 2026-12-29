"""Timing control for the handoff from the named shared direction into the returning camera."""
from pathlib import Path
import bpy, hashlib,json
def revise(sc,facts,source):
 cut=348
 # There is no camera movement in the word-study hold. Use the original camera
 # keys on both sides; keep the reveal and the full fade of the physical title.
 before,after=2528,2876
 assert after-before==cut
 def move(t):
  # Only animation of the deleted vocabulary falls between these boundaries.
  return t if t<=before else t-cut if t>=after else before
 # The foreground plate begins to fade four frames before the text. Start the
 # common time splice in the actual flat portion of all three opacity curves.
 facts['source_splice']={'last_before':before,'first_after':after+1,'removed':cut}
 for act in bpy.data.actions:
  if act.library:continue
  for c in act.fcurves:
   keys=c.keyframe_points
   if len(keys)==0 or keys[-1].co.x<before:continue
   # All of these drawings have faded before the word and the exposure has
   # closed. Their off-screen sample positions may contain intermediate keys.
   for i in reversed(range(len(keys))):
    p=keys[i]
    if before<p.co.x<=after:
     assert act.name.startswith(('Wire boat','Root |','Suffix |','Ending |','Keystone |')), (act.name,c.data_path,p.co)
     keys.remove(p,fast=True)
   for p in c.keyframe_points:
    if p.co.x<=before:continue
    x=p.co.x
    left=p.handle_left.x;right=p.handle_right.x
    p.co.x=move(x);p.handle_left.x=left-cut;p.handle_right.x=right-cut
   c.update()
 for o in sc.objects:
  if o.get('world_size') is not None:
   for k in ('window','full_window'):
    o[k]=[int(move(x)) for x in o[k]]
 for mark in sc.timeline_markers:mark.frame=int(move(mark.frame))
 sc.frame_end-=cut
 sc['boatness_explanation_removed_frames']=cut
 sc.timeline_markers.new("Coin the word",frame=2458)
 sc.timeline_markers.new("Turn toward the local origin",frame=2557)
 assert sc.frame_end==2808
 # The photographs are baked workshop camera exposures. Their names denote the
 # plate landmarks, not a new shot. Preserve the UVs of the original negative.
 photos={}
 for img in bpy.data.images:
  tag=img.name[:4]
  if tag not in ('B033','B040'):continue
  dest=source.parent.parent/'prints'/(tag+'-R6.png')
  assert dest.is_file(),dest
  if img.packed_file:img.unpack(method='REMOVE')
  img.filepath=str(dest);img.reload();assert tuple(img.size)==(1280,720)
  img.pack();assert img.packed_file.data==dest.read_bytes()
  photos[tag]={'file':str(dest.relative_to(source.parent.parent)),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
 assert len(photos)==2,photos
 facts['photos']=photos
 facts['title']={'line':'boatness','start':2498,'full':2508,'fade_start':2534,'last':2544}
