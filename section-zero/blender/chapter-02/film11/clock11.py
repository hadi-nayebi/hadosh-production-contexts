"""Single continuous project clock. Times in seconds, frame 1 at zero."""
import numpy as np
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FRAMES=12470
def F(t):return round(t*30)+1
starts={q['name']:q['start']for q in json.loads((ROOT/'final11/cues.json').read_text())}
def line(i):return starts[f'U7.{i:02d}']
anchors=[(0,0),(172.3,172.3),(260,235.4),(266.8,241.05),(270.1,243.9),(272.1,246.04),(274.,248.15)]
anchors+=[(t,line(i))for i,t in enumerate((276.34,281.22,285.32,290.76,296.46,303.39,311.54,317.49,321.00),14)]
anchors+=[(324.6,324.6-554/30),(434.1,434.1-554/30)]
x,y=np.rint(np.array(anchors).T*30)+1
assert np.min(np.diff(x))>0 and np.min(np.diff(y))>0 and y[-1]==FRAMES
def warp(f):return np.where(f>=x[-2], f-554, np.interp(f,x,y))
def source(f):return np.where(f>=y[-2], f+554, np.interp(f,y,x))
def frameat(sec):return int(round(float(warp(F(sec)))))
def retime():
 import bpy
 for a in bpy.data.actions:
  for c in a.fcurves:
   pts=c.keyframe_points
   if not len(pts) or pts[-1].co.x<x[1]:continue
   data=np.empty((len(pts),2),np.float32)
   for key in ('co','handle_left','handle_right'):
    pts.foreach_get(key,data.ravel())
    data[:,0]=warp(data[:,0])
    pts.foreach_set(key,data.ravel())
   c.update()
 bpy.context.scene.frame_end=FRAMES
