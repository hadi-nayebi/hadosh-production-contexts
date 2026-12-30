"""Map the editable staging marks to actual speech, preserving the inherited ends.

Keep the animator's coordinates in design frames. Map them to the recorded
clock once after building the rigs. No speed change or time driver on sound.
"""
import json
from bisect import bisect_right
from pathlib import Path
from math import isfinite
S=Path(__file__).resolve().parents[1]/'unit9-build'/'spec'

def read(name):
    return json.loads((S/(name+'.json')).read_text())

def design_clock():
    return dict(read('staging')['markers'])

def points():
    source=design_clock()
    render=read('render')
    clock=read('timing')
    current=dict(render['markers'])
    end=render['frame_end']
    assert end==clock['frames'] and clock['samples']==end*1600
    assert clock['fps']==30 and list(source)==list(current)
    rows={c['id']:c for c in clock['cues']}
    assert list(rows)==list(source)
    assert all(round(30*rows[k]['start'])+1==v for k,v in current.items())
    assert [(i,c.get('text') or '') for i,c in rows.items()]==[
        (c['id'],c.get('text') or '') for c in read('approved')['cues']]
    # A timing guide may still be used for a labelled working preview.
    # Final voice must enter through the phrase-preserving ingest path.
    native=clock.get('performance')=='measured'
    if not native:
        assert render==read('staging'), 'Unknown timing source'
        return [[1,1],[2700,2700]]
    p={1:1,2670:end-30,2700:end}
    p.update({source[k]:current[k] for k in current})
    def word(cue,key,time,edge='start'):
        spans=[w for w in rows[cue]['words'] if w['word'].casefold().strip(".,:?!;")==key]
        if not spans:
            raise ValueError('Check recorded wording at '+cue+' / '+key)
        if edge=='end':
            if spans[-1]!=rows[cue]['words'][-1]:
                raise ValueError('Expected a terminal word at '+cue+' / '+key)
            spans=spans[-1:]
        if len(spans)!=1:
            raise ValueError('Ambiguous word at '+cue+' / '+key)
        f=round(30*time)+1
        if f in p:raise ValueError('Duplicate design marker at '+str(f))
        p[f]=round(30*spans[0][edge])+1
        return p[f]
    word('B083','boat',4.03)
    languages=read('map')['language']
    for language in ('French','German','Japanese','Turkish'):
        _,key,_,time=languages[language]
        word('B086',key.lower(),time)
    examples=read('examples')
    for key,time in examples['sources']:
        word('B086.2',key.lower(),time)
    # The new observation must not be squeezed between "millions" and
    # "training". Give the next link the solving beat and the contraction
    # its own spoken anchor.
    for key,time in [('one',44.65),('millions',48.79),('training',49.61),
                     ('solving',51.43),('tightens',54.57)]:
        word('B086.3',key,time)
    for key,time in [('chatbots',60.61),('calculators',62.33),('numbers',62.61)]:
        word('B086.4',key,time)
    calc=examples['calculation']
    word('B086.4','calculate',calc['subtract'])
    word('B086.4','keep',calc['isolate'])
    word('B086.4','change',calc['add'])
    resolved=word('B086.4','language',calc['resolve'],'end')
    # Reserve time for the word to resolve, then for the complete sentence.
    # Only the gap before the paper is extended. The reading is never stretched.
    answer=resolved+16
    hold=current['B086.5']-7
    if hold-answer<42:
        raise ValueError('Leave at least 42 full frames to read the Spanish sentence')
    p[round(30*calc['sentence'])+1]=answer
    p[round(30*calc['hold_until'])+1]=hold
    word('B086.5','2017',68.71)
    word('B086.5','google',69.12)
    word('B086.5','translation',72.76)
    word('B086.6','relationship',78.9)
    word('B086.6',"let's",85.65)
    rows=sorted(p.items())
    for (x,y),(u,v) in zip(rows,rows[1:]):
        if not (x<u and y<v and isfinite(v)):
            raise ValueError(f'Check staging order: {x,y} to {u,v}')
    return rows

def curve(knots):
    # Shape-preserving Hermite interpolation. Unit endpoint slopes keep
    # the last frames and the continuation velocity identical to the master.
    x,y=zip(*knots)
    h=[b-a for a,b in zip(x,x[1:])]
    m=[(b-a)/d for a,b,d in zip(y,y[1:],h)]
    deriv=[min(1.,2*m[0])]
    for j in range(1,len(m)):
        a,b=h[j-1],h[j]
        deriv.append(3*(a+b)/((2*b+a)/m[j-1]+(2*a+b)/m[j]))
    deriv[-1]=1. if m[-1]==1 else deriv[-1]
    deriv.append(1.)
    def at(t):
        if t<=x[0]:return y[0]+t-x[0]
        if t>=x[-1]:return y[-1]+t-x[-1]
        i=bisect_right(x,t)-1
        u=(t-x[i])/h[i]
        return (y[i]+(y[i+1]-y[i])*u*u*(3-2*u)
                +h[i]*u*(1-u)*((1-u)*deriv[i]-u*deriv[i+1]))
    return at

def steady_camera(cam,end):
    """Take the word-by-word speed changes out of the optical move only.

    A centered eleven-frame window has no look-ahead bias. Keep the opening
    sample and launch, the final second, and the next optical sample intact.
    All narration, source and action keys keep their measured times.
    """
    action = cam.animation_data.action
    loc = [action.fcurves.find('location',index=i) for i in range(3)]
    rot = [action.fcurves.find('rotation_quaternion',index=i) for i in range(4)]
    assert all(loc+rot) and cam.rotation_mode=='QUATERNION'
    channels=loc+rot
    raw=[[fc.evaluate(f) for fc in channels] for f in range(end+2)]
    # The camera is continuous in quaternion space. Never average across
    # an antipodal sign change.
    for a,b in zip(raw,raw[1:]):
        assert sum(i*j for i,j in zip(a[3:],b[3:]))>0., 'Discontinuous camera rotation'
    smoothed=[[] for fc in channels]
    for f in range(1,end+2):
        u=max(0.,min(1.,(f-2)/10.,(end-30-f)/10.))
        weight=u*u*(3.-2.*u)
        pose=list(raw[f])
        if weight:
            for i,v in enumerate(pose):
                avg=sum((6-abs(j))*raw[max(1,f+j)][i] for j in range(-5,6))/36.
                pose[i]+=weight*(avg-v)
            length=sum(x*x for x in pose[3:])**.5
            pose[3:]=[x/length for x in pose[3:]]
        for dst,value in zip(smoothed,pose):
            dst.extend((f,value))
    for fc,keys in zip(channels,smoothed):
        pts=fc.keyframe_points
        pts.clear()
        pts.add(end+1)
        pts.foreach_set('co',keys)
        for p in pts:p.interpolation='LINEAR'
        fc.update()

def apply(bpy,scene):
    knots=points()
    scene['staging_clock']=json.dumps(knots)
    scene['read_type']=read('timing').get('performance','guide')
    if all(a==b for a,b in knots):return
    at=curve(knots)
    for action in bpy.data.actions:
        if action.library:continue
        for fc in action.fcurves:
            # Save handles first. Blender can move handles with the key.
            pts=[(pt.co.x,pt.handle_left.x,pt.handle_right.x) for pt in fc.keyframe_points]
            for pt,(x,l,r) in zip(fc.keyframe_points,pts):
                pt.co.x=at(x)
                pt.handle_left.x=at(l)
                pt.handle_right.x=at(r)
            fc.update()
    steady_camera(scene.camera,int(knots[-1][1]))
    # Shared-library markers are already in output frames.
    marks=dict(read('render')['markers'])
    for m in scene.timeline_markers:
        if m.name in marks:m.frame=marks[m.name]
