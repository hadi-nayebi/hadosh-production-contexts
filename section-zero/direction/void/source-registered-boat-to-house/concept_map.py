"""Projection of twelve illustrative concepts after the return from the home cluster."""
import math
import numpy as np
import home_space as homes

# Angular positions are for this teaching map; depths become visible on rotation.
LAYOUT={
 'boatness':(-5,95,'made'),'house':(-58,20,'made'),'patrol':(-150,-90,'activity'),
 'sport':(155,-45,'activity'),'transport':(57,75,'activity'),
 'wood':(-121,110,'natural'),'brick':(-87,-20,'made'),'stone':(178,-100,'natural'),
 'size':(27,-145,'property'),'age':(88,90,'property'),'speed':(-31,145,'property'),
 'location':(122,-105,'property')}
COLORS={'made':(237,208,155),'activity':(151,204,237),'natural':(158,216,131),'property':(220,159,213)}

def difference(im,start,end,solid,line,arrow,ink):
    d=end-start
    length=np.linalg.norm(d)
    if length<1:return
    unit=d/length
    head=min(12.,length*.27)
    gap=5.5*(1-solid)
    pitch=min(14.,max(4.,(length-head)/3))
    for offset in np.arange(0,max(0,length-head),pitch):
        line(im,start+unit*offset,start+unit*min(length-head,offset+max(2.,pitch-gap)),ink,3)
    arrow(im,end-unit*head,end,ink,5)

def expanded(im,phase,base,old_origin,api):
    C,arrow,line,ease,blend,glow=api
    # Four narration beats are indexed continuously from 0 to 4.
    open_map=ease(phase,0,2.2)
    rotation=ease(phase,2.92,3.66)
    yaw=math.radians(25)*rotation
    pitch=math.radians(-12)*rotation
    origin=blend(old_origin,C,open_map)
    glow(im,origin,25+24*open_map,1)
    def endpoint(name):
        a,z,_=LAYOUT[name];r=math.radians(a)
        x=319*math.cos(r);y=222*math.sin(r)
        u=x*math.cos(yaw)-z*math.sin(yaw);depth=x*math.sin(yaw)+z*math.cos(yaw)
        v=y*math.cos(pitch)-depth*math.sin(pitch)
        target=origin+np.array([u,v])
        if name in base:return blend(base[name],target,open_map)
        return target
    destinations={name:endpoint(name) for name in LAYOUT}
    queue=[]
    for name,(angle,depth,family) in LAYOUT.items():
        tip=destinations[name];color=COLORS[family]
        if name in base:
            arrow(im,origin,tip,color,5.0)
            progress=1
        else:
            on={'wood':.13,'brick':.32,'stone':.52,'size':1.04,'age':1.22,'location':1.43,'speed':1.64}[name]
            progress=ease(phase,on,on+.52)
            if phase<=on:continue
            parent='boatness' if name=='speed' else 'house'
            tail=blend(destinations[parent],origin,progress)
            displacement=tip-origin
            head=tail+displacement*(.11+.89*progress)*ease(phase,on,on+.09)
            difference(im,tail,head,progress,line,arrow,color)
            spread=math.sin(math.pi*ease(phase,on+.31,on+.85))
            for dx,dy in [(-8,-7),(-4,9),(7,-5),(5,3)]:
                if spread>.01:arrow(im,tail,head+np.array([dx,dy])*spread,np.array(color)*.64,2)
        alpha=ease(phase,.02,.2) if name in base else ease(progress,.72,.99)
        alpha*=1-ease(phase,2.78,2.92)+ease(phase,3.66,3.84)
        if alpha:
            ray=tip-origin;ray=ray/max(1,np.linalg.norm(ray))
            side=np.array([-ray[1],ray[0]])
            place=tip+ray*(45+len(name)*3)
            queue.append((name,tip,[np.clip(place+side*k,[85,45],[1190,665]) for k in [0,26,-26,52,-52,80,-80]],color,alpha))
    for item in queue:homes.callout(im,*item,line,size=24)
    return im
