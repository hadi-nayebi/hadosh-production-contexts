"""Projection of twelve illustrative concepts after the return from the home cluster."""
import math
import numpy as np
import cv2 as cv
import home_space as homes
from local_surface import surface
from language_space import regroup,family_labels
from direction_details import feed,key,member_offsets
from teaching_props import prop,window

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

def expanded(im,phase,base,old_origin,api,boat_views):
    C,arrow,line,ease,blend,glow=api
    # The six map beats share one camera phase from 0 to 4.
    open_map=ease(phase,0,1.88)
    inspect=ease(phase,1.82,1.98)*(1-ease(phase,2.48,2.65))
    collapse=ease(phase,2.56,2.9)
    rotation=ease(phase,3.03,3.76)
    yaw=math.radians(25)*rotation
    pitch=math.radians(-12)*rotation
    origin=blend(old_origin,C,open_map)

    def endpoint(name):
        a,z,_=LAYOUT[name];r=math.radians(a)
        x=319*math.cos(r);y=222*math.sin(r)
        u=x*math.cos(yaw)-z*math.sin(yaw);depth=x*math.sin(yaw)+z*math.cos(yaw)
        v=y*math.cos(pitch)-depth*math.sin(pitch)
        target=origin+(regroup(a,name,LAYOUT[name][2],phase,ease) if phase>=2.5 else np.array([u,v]))
        if name in base:return blend(base[name],target,open_map)
        return target
    destinations={name:endpoint(name) for name in LAYOUT}
    # Revisit the home examples briefly while keeping the common origin in view.
    visit=ease(phase,.018,.11)*(1-ease(phase,.62,1.0))
    focus=destinations['house'].copy()
    def camera(point):
        return point + visit*(np.array([730.,276.])-focus+.22*(point-focus))
    origin=camera(origin)
    destinations={name:camera(tip) for name,tip in destinations.items()}
    glow(im,origin,25+24*open_map,1)
    material_codes=np.repeat([1.,0.,-1.],4)
    home_offsets=np.column_stack((homes.area_age[:,0],homes.area_age[:,1]*.68+material_codes*90))
    home_offsets-=home_offsets.mean(0)
    home_offsets/=np.linalg.norm(home_offsets,axis=1).max()
    home_bloom=ease(phase,.01,.075)
    home_radius=(15+40*inspect+78*visit)*home_bloom*(1-collapse)
    sources={m:destinations['house']+home_radius*home_offsets[4*i:4*i+4].mean(0)
             for i,m in enumerate(homes.MATERIALS)}
    queue=[]
    wood_view=ease(phase,2.23,2.34)
    boat_view=ease(phase,2.04,2.17)
    key_alpha=ease(phase,1.94,2.02)*(1-ease(phase,2.44,2.53))
    for name,(angle,depth,family) in LAYOUT.items():
        tip=destinations[name];color=COLORS[family]
        if name in base:
            arrow(im,origin,tip,color,5.0)
            progress=1
        else:
            on={'wood':.13,'brick':.32,'stone':.52,'size':1.04,'age':1.22,'location':1.43,'speed':1.64}[name]
            duration=.31 if name=='speed' else .52
            progress=ease(phase,on,on+duration)
            if phase<=on:continue
            parent='boatness' if name=='speed' else 'house'
            source=sources.get(name,destinations[parent])
            tail=blend(source,origin,progress)
            displacement=tip-origin
            head=tail+displacement*(.085+.915*progress)*ease(phase,on,on+.09)
            difference(im,tail,head,progress,line,arrow,color)
            feed(im,source,origin,displacement,3.45*(phase-on),
                 ease(phase,on+.08,on+.23)*(1-ease(phase,on+.90,on+1.16)),line,color)
            spread=math.sin(math.pi*ease(phase,on+duration,on+duration+.45))
            for dx,dy in [(-8,-7),(-4,9),(7,-5),(5,3)]:
                if spread>.01:arrow(im,tail,head+np.array([dx,dy])*spread,np.array(color)*.64,2)
        # Each visible cluster has a shared origin in the wide map, plus its
        # own local center at the mean tip. Retain the tip data until the collapse.
        visible=ease(phase,.025,.18) if name in base else ease(phase,on+duration,on+duration+.105)
        bloom=(home_bloom if name=='house' else visible)*(1-collapse)
        if bloom>.002:
            if name=='boatness':
                first,second,_=boat_views
                # Cruise has only a purpose observation, so it joins as that view opens.
                registered=np.vstack([first[:-1],first[:-1].mean(0)])
                offsets=blend(registered,second,boat_view)
                if boat_view==0:offsets=offsets[:-1]
            elif name=='house':
                xy=homes.area_age.copy()
                material=np.repeat([1.,0.,-1.],4)
                # Illustrative rural, urban and coastal locations, independent of material.
                location=homes.LOCATION_CODES
                level=blend(material-material.mean(),location-location.mean(),wood_view)
                offsets=np.column_stack((xy[:,0],xy[:,1]*.68+level*90))
            else:offsets=member_offsets(name,*boat_views)
            offsets=offsets-offsets.mean(0)
            offsets=offsets/max(1,np.linalg.norm(offsets,axis=1).max())
            featured=name in ('boatness','house')
            radius=(15+40*inspect if featured else 13+7*inspect)*bloom
            if name=='house':radius+=78*visit*bloom
            surface(im,origin,tip,tip+radius*offsets,color,bloom)
            arrow(im,origin,tip,color,3.2)
            for idx,d in enumerate(offsets):
                end=tip+radius*d
                if name=='house' and visit>.01:
                    mat=homes.HOMES[idx][3]
                    pigment=blend(np.array(color),np.array(homes.INK[mat]),visit)
                    arrow(im,tip,end,pigment*visit,2.8)
                root=blend(origin,tip,.64+.17*inspect)
                line(im,tip+.44*(end-tip),end,np.array(color)*.39*bloom,1)
                if featured:
                    line(im,tip,end,np.array(color)*(.57+.29*inspect)*bloom,1)
                elif inspect>.1:
                    line(im,tip,end,np.array(color)*(.38*inspect*bloom),1)
            if featured:
                cvcolor=tuple(int(c*.85*bloom) for c in color)
                cv.circle(im,tuple(np.rint(tip).astype(int)),max(1,round(3*bloom)),cvcolor,-1,cv.LINE_AA)
        alpha=ease(phase,.02,.2) if name in base else ease(phase,on+duration+.045,on+duration+.17)
        alpha*=1-ease(phase,2.46,2.55)
        if name in ('boatness','house'):alpha*=1-key_alpha
        if alpha:
            ray=tip-origin;ray=ray/max(1,np.linalg.norm(ray))
            side=np.array([-ray[1],ray[0]])
            place=tip+ray*(49+len(name)*3+inspect*9)
            queue.append((name,tip,[np.clip(place+side*k,[85,45],[1190,665]) for k in [0,26,-26,52,-52,80,-80]],color,alpha))
    if key_alpha:
        key(im,(988,390),'boatness','size  ·  history  ·  speed','purpose',boat_view,key_alpha,line,destinations['boatness'])
        key(im,(932,48),'house','floor area  ·  age  ·  material','floor area  ·  age  ·  location',wood_view,key_alpha,line,destinations['house'])
    pair=window(phase,.016,.51,ease,.055)
    prop(im,'timber-cabin',(160,320),117,pair*.89)
    prop(im,'stone-manor',(160,446),108,pair*.89)
    for item in queue:homes.callout(im,*item,line,size=24)
    if phase>=2.5:family_labels(im,phase,COLORS,ease)
    return im
