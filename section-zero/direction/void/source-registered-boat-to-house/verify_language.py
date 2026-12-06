"""Check settled language and category labels in the production camera poses."""
import cv2
import language_space as scene
import render
from concept_map import LAYOUT

def sample(beat,fraction):
    idx=render.ids.index(str(beat))
    return render.frame(round((render.starts[idx]+fraction*render.durations[idx])*30))

assert len(set(scene.LANGUAGES))==12 and 'Persian' in scene.LANGUAGES
assert set(scene.TARGET)==set(LAYOUT)
assert len(set(tuple(d) for d in scene.TARGET.values()))==len(LAYOUT)
record={}
original=scene.label
def track(im,s,p,col,opacity=1,size=.68):
    if opacity>.9:
        (w,h),_=cv2.getTextSize(s,cv2.FONT_HERSHEY_DUPLEX,size,1)
        x,y=p
        record[s]=(x-w/2,y-h,x+w/2,y+6)
    original(im,s,p,col,opacity,size)
scene.label=track
try:
    sample(73,.98)
    assert set(record)==set(scene.LANGUAGES)
    for name,(l,t,r,b) in record.items():
        assert 5<l<r<1275 and 4<t<b<720,name
        for other,(ol,ot,orr,ob) in record.items():
            if other!=name:assert r<ol or l>orr or b<ot or t>ob,(name,other)
    record.clear()
    sample(72,3.95/render.durations[render.ids.index('72')])
    assert 'barco' in record
finally:
    scene.label=original
print('All twelve language labels visible, separated and inside frame. Spanish example visible on the spoken word.')
