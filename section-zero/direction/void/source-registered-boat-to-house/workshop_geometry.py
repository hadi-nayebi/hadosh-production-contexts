"""Workshop geometry: Beat 31 render.py crop, stage_render.base(1), material.project."""
from pathlib import Path
import json,numpy as np
D=Path(__file__).resolve().parent
pins=json.loads((D/'pins.json').read_text())
state=json.loads((D/'world.json').read_text())
crop=np.array([89.,150.])
origin2=np.array([688.,489.])-crop
origin_world=np.array(state['origin'])
origin_world[2]=.13+2.07977
def project(points):
 v=np.asarray(points)-state['eye']
 depth=v@state['view']
 return np.stack([640+state['f']*(v@state['right'])/depth,247.14605-state['f']*(v@state['up'])/depth],axis=-1)
origin3=project(origin_world)
def offsets(names,s2,s3):
 assert set(pins)==set(names)-{'cutter'} and set(state['points'])==set(names)
 # The cutter has no flat exposure. During the turn it emerges at its
 # neighboring houseboat, but is never drawn or counted in the saved 2D map.
 plane=np.array([np.array(pins[n if n in pins else 'houseboat'])-crop-origin2 for n in names])*s2
 spatial=np.array([state['points'][n] for n in names],float)
 spatial[:,2]+=origin_world[2]
 return plane,(project(spatial)-origin3)*s3
