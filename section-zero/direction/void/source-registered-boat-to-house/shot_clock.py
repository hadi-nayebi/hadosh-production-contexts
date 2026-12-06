"""Resolve narration time into continuous camera motion, with stationary teaching holds."""
from pathlib import Path
import json
import numpy as np
from scipy.interpolate import PchipInterpolator

ROOT=Path(__file__).parent
clock=json.loads((ROOT/'review-clock.json').read_text())
ids=[str(k) for k,d in clock]
durations=[d for k,d in clock]
starts=np.r_[0,np.cumsum(durations)]
# Time in the photographed camera rig. Scene poses, as opposed to narration lengths.
poses={'45':0,'46':9.7,'47':19.5,'48':28.5,'49':35.5,'49a':39.95,'50':43,
       '51':52.8,'52':60.8,'53':68.8,'53a':77.4,'54':77.4,'54a':84,
       '55':85.8,'56':94.6,'56a':99.85,'57':103.55,'58':111.4,'59':121.4,
       '60':129.2,'60b':131.95,'61':137.6,'62':145.3,'63':153.9,'63a':157.55,
       '64':159.95,'65':162.,'65a':167.6,'66':176.8,'66a':176.8,
       '67':176.8,'67b':176.8,'67a':176.8,'68':176.8,'69':176.8}
poses.update({str(i):176.8 for i in range(70,77)})
timing=json.loads((ROOT/'review-word-timing.json').read_text())
words={row['beat']:{w['word'].strip('.,?!').lower():w['start']-7 for w in row['words']} for row in timing}
def spoken(k,word):
    return words[k][word]
knots=dict(zip(starts,[*(poses[k] for k in ids),176.8]))
def add(k,seconds,value):
    pos=starts[ids.index(k)]+seconds
    if pos<starts[ids.index(k)+1]:knots[pos]=value
# Freeze the purpose map during category narration, including the ceramic comparison.
add('54a',durations[ids.index('54a')]-.85,84)
# Register the cues that depend on geometry to the actual word, across each retake.
for k,word,q in [('59','floor',3.1),('59','age',3.7),('60b','wooden',12.1),
                 ('61','brick',16.3),('61','stone',16.92)]:
    # Beat 59 says size twice. Select its first occurrence.
    row=next(r for r in timing if r['beat']==k)
    at=next(w['start'] for w in row['words'] if w['word'].strip('.,?!').lower()==word)-7
    knots[at]=121.4+q
x,y=zip(*sorted(knots.items()))
assert min(np.diff(y))>=0
camera=PchipInterpolator(x,y)
map_ids=['66','66a','67','67a','67b','68','69']
abscissa=[starts[ids.index(k)] for k in map_ids]+[starts[ids.index("70")]]
map_clock=PchipInterpolator(abscissa,[0,.14,1,1.97,2.41,2.46,3,4])
def pose_time(real):
    return float(camera(max(0,real))) if real>=0 else real
