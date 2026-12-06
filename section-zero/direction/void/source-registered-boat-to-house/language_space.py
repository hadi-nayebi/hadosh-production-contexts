"""Illustrative concept families and corresponding local charts in twelve languages."""
import math
from local_surface import surface

import cv2 as cv
import numpy as np

FAMILIES = {
    'natural': ('Found in nature', ['wood','stone'], [-153,-135]),
    'made': ('Things we make', ['boatness','house','brick'], [-49,-35,-22]),
    'activity': ('Things we do', ['patrol','sport','transport'], [145,157,170]),
    'property': ('Properties', ['size','age','location','speed'], [19,30,41,52]),
}
LANGUAGES = ['English','Spanish','Portuguese','French','Arabic','Persian',
             'Hindi','Bengali','Mandarin Chinese','Japanese','German','Swahili']
C=np.array([640.,360.])
def polar(angle,length,height=1.):
    a=math.radians(angle)
    return np.array([length*math.cos(a),length*math.sin(a)*height])
# Unequal local reach preserves the category angles while exposing the local silhouette.
LENGTH=dict(wood=265,stone=328,boatness=321,house=288,brick=245,
            patrol=305,sport=251,transport=336,size=303,age=242,location=325,speed=269)
# Authored projected neighborhoods. Distances are illustrative, not a language metric.
MAP={
 'English': ((955,174),(30,-48)), 'German': ((806,118),(16,-50)),
 'Spanish': ((1072,345),(102,-37)), 'Portuguese': ((1044,457),(122,29)),
 'French': ((944,543),(45,63)), 'Arabic': ((585,595),(4,56)),
 'Persian': ((358,163),(-44,-42)), 'Hindi': ((235,244),(-93,-22)),
 'Bengali': ((174,340),(-110,10)), 'Mandarin Chinese': ((263,492),(-40,56)),
 'Japanese': ((414,572),(-20,68)), 'Swahili': ((643,89),(0,-45)),
}
TARGET={name:polar(a,LENGTH[name],.82) for _,members,angles in FAMILIES.values() for name,a in zip(members,angles)}
def label(im,s,p,col,opacity=1,size=.68):
    if opacity<=.005:return
    font=cv.FONT_HERSHEY_DUPLEX
    (w,h),_=cv.getTextSize(s,font,size,1)
    x,y=np.rint(p).astype(int)
    roi=im[max(0,y-h-4):min(im.shape[0],y+7),max(0,x-w//2-4):min(im.shape[1],x+(w+1)//2+4)]
    if x-w//2<5 or x+w//2>1275 or y-h<4 or y+7>=720 or roi.size==0:return
    overlay=roi.copy()
    cv.putText(overlay,s,(4,h+4),font,size,tuple(int(v) for v in col),1,cv.LINE_AA)
    cv.addWeighted(overlay,opacity,roi,1-opacity,0,dst=roi)
def regroup(angle,name,family,phase,ease):
    start={'natural':2.50,'made':2.64,'property':2.78,'activity':3.01}[family]
    width=.13 if family!='activity' else .36
    k=ease(phase,start,start+width)
    final=next(a for _,members,angles in FAMILIES.values() for n,a in zip(members,angles) if n==name)
    theta=angle+((final-angle+180)%360-180)*k
    a=math.radians(theta)
    return np.array([(319+(LENGTH[name]-319)*k)*math.cos(a),(222+(LENGTH[name]*.82-222)*k)*math.sin(a)])
def family_labels(im,phase,colors,ease):
    for g,(title,members,angles) in FAMILIES.items():
        start={'natural':2.60,'made':2.74,'property':2.88,'activity':3.30}[g]
        opacity=ease(phase,start,start+.09)
        x=278 if g in ('natural','activity') else 1002
        y=71 if g in ('natural','made') else 586
        label(im,title,[x,y],colors[g],opacity,.83)
        label(im,'  /  '.join(members),[x,y+31],(196,208,212),opacity,.55)
def language_scene(im,beat,fraction,layout,colors,api):
    arrow,line,circle,glow,ease,blend=api
    local={n:TARGET[n] for n in layout}
    if beat==70:
        retreat=ease(fraction,.035,.52)
        turn=ease(fraction,.38,1)
        common=blend(C,np.array([332.,404.]),turn)
        english=blend(C,np.array([942.,326.]),turn)
        scale=1-.87*turn
        family_labels(im,4,colors,lambda t,a,b:1-ease(fraction,0,.16))
        glow(im,common,49*(1-.8*retreat),1)
        surface(im,common,english,[english+scale*d for d in local.values()],(159,182,179),turn)
        for n,d in local.items():
            target=english+scale*d
            localize=ease(fraction,.72,1)
            shade=np.array(colors[layout[n][2]])
            arrow(im,common,target,shade*(1-.82*localize),4.7-2.3*turn)
            if localize:arrow(im,english,target,shade*localize,max(1.6,2.3*turn))
        line(im,common,english,np.array([200,184,160])*turn,2)
        label(im,'English',english+[0,-64],(226,222,212),ease(fraction,.72,.95))
        return im
    widening=1 if beat>71 else ease(fraction,.25,.92)
    common=blend(np.array([332.,404.]),C,widening)
    tips=[np.array(MAP[name][0],float) for name in LANGUAGES]
    tips[0]=blend(np.array([942.,326.]),tips[0],widening)
    t=fraction
    zoom=1.
    focus=C.copy()
    if beat==72:
        inward=ease(t,0,.31)
        move=ease(t,.19,.64)
        zoom=1+1.05*inward
        focus=blend(C,blend(tips[0],tips[1],.60*move),inward)
    if beat==73:
        inward=1-ease(t,.12,.92)
        zoom=1+1.05*inward
        focus=blend(C,blend(tips[0],tips[1],.60),inward)
    if beat==74:
        inward=ease(t,0,.45)
        zoom=1+.55*inward
        focus=blend(C,tips[0],inward)
    if beat==75:
        inward=1-ease(t,.06,.57)
        zoom=1+.55*inward
        focus=blend(C,tips[0],inward)
    # Keep the language map and its translation key visible in a single composition.
    panel=ease(t,.32,.63) if beat==75 else (1-ease(t,.72,.96) if beat==76 else 0)
    zoom*=1-.25*panel
    map_center=C+np.array([-188.,0.])*panel
    def project(v):return map_center+(v-focus)*zoom
    root=project(common)
    if 40<root[0]<1240 and 40<root[1]<680:glow(im,root,12,1)
    for i,(name,tip) in enumerate(zip(LANGUAGES,tips)):
        visible=1. if beat>71 or i==0 else ease(t,.34+.028*i,.48+.028*i)
        if visible<=0:continue
        arrived=1. if beat!=71 or i==0 else ease(t,.48+.028*i,.58+.028*i)
        anchor=blend(common,tip,visible)
        center=project(anchor)
        pigment=np.array([164,163,144])*(.63+.37*(i==0))
        def local_tip(n):
            varied=1 if i==0 or n=='boatness' else 1+.18*math.sin(2*i+list(local).index(n))
            return center+.13*arrived*zoom*varied*local[n]
        active=(1 if name in ('English','Spanish') else .41) if beat==72 else 1.
        if beat==73:active=1 if name in ('English','Spanish') else .41+.59*ease(t,.10,.74)
        if beat==72:active=1+(active-1)*ease(t,0,.22)
        surface(im,root,center,[local_tip(n) for n in local],(184,172,146),arrived*active)
        arrow(im,root,center,pigment*active,2.6)
        for n,d in local.items():
            col=np.array(colors[layout[n][2]])
            end=local_tip(n)
            if i==0 and beat==71 and widening<1:
                line(im,root,end,col*.18*(1-widening),1)
            weight=1. if n=='boatness' else .64
            if beat==72 and i in (0,1) and n!='boatness':weight*=1-.40*ease(t,.06,.33)
            arrow(im,center,end,col*weight*active,max(1.6,zoom*(2.0 if beat==72 and n=='boatness' else 1.32)))
        if arrived>.02:circle(im,center,2.2*min(zoom,2),np.array([215,218,211])*arrived*active)
        pos=center+np.array(MAP[name][1])*min(zoom,2.6)
        if i==0 and beat in (72,73):
            lift=ease(t,0,.24) if beat==72 else 1-ease(t,.12,.72)
            pos=pos+lift*np.array([-120.,39.])
        if i==0 and beat==71:pos=blend(center+[0,-64],pos,widening)
        identity=arrived*(1-panel if name not in ('English','German','French') else 1)
        label(im,name,pos,np.array([225,226,214])*active,identity,.78-.11*panel)
        if i in (0,1) and beat in (72,73):
            if beat==72:
                show=ease(t,.035,.12) if i==0 else ease(t,.40,.50)
            else:show=1-ease(t,.12,.54)
            end=center+.13*zoom*local['boatness']
            if show>0:
                circle(im,end,3.7,np.array([244,232,186])*show)
                line(im,end,end+[20,-22],np.array([191,199,201])*show,1)
                label(im,['boat','barco'][i],end+[44,-29],(233,218,163),show,.84)
    if beat in (74,75):
        opacity=ease(t,.04,.21) if beat==74 else 1-ease(t,.01,.18)
        if opacity:
            # A magnified local comparison with readable endpoints, anchored to English.
            pane=im.copy()
            cv.rectangle(pane,(110,306),(567,594),(15,24,27),-1)
            cv.line(pane,(567,359),tuple(np.rint(project(tips[0])).astype(int)),(91,110,110),1,cv.LINE_AA)
            label(pane,'English word relationships',[340,351],(203,219,216),1,.74)
            for j,(left,right) in enumerate([('man','woman'),('king','queen')]):
                y=449+86*j
                start=np.array([227.,y]);end=start+[155,-39]
                progress=ease(t,(.33,.63)[j],(.43,.76)[j]) if beat==74 else 1
                if progress:
                    circle(pane,start,4,(187,212,226))
                    arrow(pane,start,blend(start,end,progress),(170,207,234),5)
                    label(pane,left,start+[-46,8],(214,222,221),progress,.74)
                    label(pane,right,end+[53,4],(214,222,221),ease(progress,.88,1),.74)
            cv.addWeighted(pane,opacity,im,1-opacity,0,dst=im)
    if beat in (75,76) and panel>.01:
        overlay=im.copy()
        label(overlay,'Translation',[1034,176],(218,225,220),1,.95)
        cv.line(overlay,(870,195),(1212,195),(83,100,101),1,cv.LINE_AA)
        if beat==76:
            from teaching_props import prop
            prop(overlay,'houseboat',(1040,558),190,ease(t,0,.16)*.90)
        for j,(name,word,cue) in enumerate([('English','boat',5.46),('German','Boot',6.05),('French','bateau',6.67)]):
            shown=ease(t*8,cue-.20,cue+.09) if beat==75 else 1
            if not shown:continue
            y=265+98*j
            anchor=project(tips[LANGUAGES.index(name)])
            index=LANGUAGES.index(name)
            boat_tip=anchor+.13*zoom*local['boatness']
            pigment=np.array([153,202,227])*shown
            arrow(overlay,anchor,boat_tip,pigment,4)
            circle(overlay,boat_tip,3.0,pigment)
            label(overlay,name,[943,y],(186,206,209),shown,.72)
            reveal=ease(t,.035+.043*j,.12+.043*j) if beat==76 else 0
            if reveal:
                start=np.array([1028.,y+4]);end=start+local['boatness']*.135
                arrow(overlay,start,blend(start,end,reveal),(162,217,238),3.2)
                label(overlay,word,[1143,y],(227,239,241),reveal,.9)
        cv.addWeighted(overlay,panel,im,1-panel,0,dst=im)
    return im
