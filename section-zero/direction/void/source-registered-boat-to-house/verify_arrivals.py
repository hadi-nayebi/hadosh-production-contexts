"""Instrument production draws immediately before and after seven concept arrivals."""
import numpy as np
import concept_map as scene
from render import frame
from shot_clock import map_clock,starts,ids
from local_surface import RADIUS

assert RADIUS[0]==0 and np.isclose(RADIUS[-1],1)
assert np.all(np.diff(RADIUS)>0)
assert RADIUS[len(RADIUS)//2]**2 < .035
original=scene.surface
observed=[]
# Log the concepts whose end faces were actually drawn in the active frame.
import inspect
def by_name(*args):
    observed.append(inspect.currentframe().f_back.f_locals['name'])
    return original(*args)
scene.surface=by_name
try:
    indices=np.arange(round(starts[ids.index('66')]*30),round(starts[ids.index('68')]*30))
    phase=map_clock(indices/30)
    for name,on,span in [('wood',.13,.52),('brick',.32,.52),('stone',.52,.52),('size',1.04,.52),('age',1.22,.52),('location',1.43,.52),('speed',1.64,.31)]:
        n=np.searchsorted(phase,on+span)
        observed.clear();frame(int(indices[n-1]));assert name not in observed,name
        observed.clear();frame(int(indices[np.searchsorted(phase,on+span+.095)]));assert name in observed,name
finally:
    scene.surface=original
print('Verified seven rendered arrivals and exponential cross-section profile.')
