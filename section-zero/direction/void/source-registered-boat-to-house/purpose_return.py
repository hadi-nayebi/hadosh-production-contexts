"""Purpose regrouping, the relative displacement, and the flight to the house mean."""
import math
import numpy as np

def rot_y(a):
    a=math.radians(a)
    return np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]])
def scene(t,api):
    C,side,names,void,arrow,circle,labels,ease,blend,glow,line,sticker,colors,boat_origin,mean_ink=api
    # Example uses assigned for these workshop instances: living, patrol,
    # recreation, and transport. Each boat keeps its original index.
    groups=['sport','sport','transport','sport','sport','transport','patrol','transport','patrol','sport','home','transport','patrol']
    targets=np.array([[-183,48],[-172,76],[-45,126],[-201,32],[-137,71],[-12,138],[-126,-95],[23,152],[-115,-116],[-189,96],[115,-145],[52,123],[-161,-125]],float)
    pts=targets-targets.mean(0)
    group_colors={'sport':(168,121,214),'patrol':(230,183,94),'home':(111,197,234),'transport':(167,211,115)}
    delta=pts[names.index('houseboat')]
    u=t-68.8
    im=void.copy()
    def mark(n,tip,offset,alpha):
        if alpha<=0:return
        from identities import popped_sticker
        overlay=im.copy();chip=popped_sticker(n,alpha);h,w=chip.shape[:2]
        pos=np.rint(tip+offset).astype(int)
        pos=np.clip(pos,[w//2+2,h//2+2],[1278-w//2,718-h//2])
        x,y=pos-[w//2,h//2]
        line(overlay,tip,pos,(147,162,152),1);overlay[y:y+h,x:x+w]=chip
        im[:]=blend(im,overlay,alpha).astype('uint8')
    def text_at(word,center,col,alpha,size=23):
        if alpha<=0:return
        import cv2 as cv
        scale=size/36
        dims=cv.getTextSize(word,cv.FONT_HERSHEY_DUPLEX,scale,1)[0]
        at=tuple(np.rint(center+[-dims[0]/2,dims[1]/2]).astype(int))
        overlay=im.copy();cv.putText(overlay,word,at,cv.FONT_HERSHEY_DUPLEX,scale,col,1,cv.LINE_AA)
        im[:]=cv.addWeighted(overlay,alpha,im,1-alpha,0)
    group=ease(u,9.75,13.35)
    wide=ease(u,18.9,22.25)
    # At the registered local pose the retreat precedes the side turn.
    retreat=ease(u,17.0,18.55)
    local_zoom=1-.57*wide
    origin=blend(C,np.array([278.,510.]),wide)
    boat=blend(C,np.array([931.,400.]),wide)
    # The model is sized so the short step and the distant mean are parallel.
    house=origin+delta*1.85
    house_offsets=np.array([[26,-15],[-21,-27],[16,21],[-31,10],[8,-34],[30,18],[-28,20]])
    house_offsets=house_offsets-house_offsets.mean(0)
    visit=ease(u,44.55,50.6)
    # Orbit to sight down the house mean; recover a local radial tip map at arrival.
    world_house=np.array([*(house-origin),280.])
    forward=world_house/np.linalg.norm(world_house)
    # Rigid camera for BOTH clusters, target and zoom moving together.
    view=blend(np.array([0.,0.,1.]),forward,visit);view=view/np.linalg.norm(view)
    right=np.cross([0,1,0],view);right=right/np.linalg.norm(right);up=np.cross(view,right)
    focus=world_house*visit
    def project(xy,z=0):
        v=np.array([*(xy-origin),z])-focus
        return blend(origin,C,visit)+(1+2.2*visit)*np.array([v@right,v@up])
    tail=project(origin)
    bmean=project(boat,85*wide)
    ends=blend(side,pts,group)
    rock=math.radians(17)*math.sin(math.pi*ease(u,15.6,16.8))
    if rock:
        z=ends[:,0]*.28-ends[:,1]*.35
        ends[:,0]=ends[:,0]*math.cos(rock)+z*math.sin(rock)
    bpoints=[project(boat+offset*local_zoom,85*wide) for offset in ends]
    if 17<=u<=23:glow(im,tail,100*(1-.8*retreat),ease(u,17,17.3)*(1-ease(u,22.1,23)))
    for n,g,tip in zip(names,groups,bpoints):
        arrow(im,tail,tip,blend(np.array(colors[n]),np.array(group_colors[g]),group),4.4)
    circle(im,tail,3.6,(171,189,177))
    measure=ease(u,0,.8)*(1-ease(u,8.7,9.65))
    if measure:
        ref=im.copy()
        for name,shift in [('size',[270,28]),('history',[-217,42]),('speed',[0,-194])]:
            dest=C+shift;line(im,C,dest,(74,85,81),1)
            text_at(name,dest+[0,-13],(148,161,154),1)
        im[:]=blend(ref,im,measure).astype('uint8')
    for n,off in [('houseboat',(-80,40)),('cutter',(80,39))]:
        visible=1-ease(u,8.65,9.65)
        if n=='houseboat':
            visible+=ease(u,22.3,22.95)*(1-ease(u,26.2,27.2))
        mark(n,bpoints[names.index(n)],off,visible)
    for caption,groupname in [('living aboard','home'),('patrol','patrol'),('sport','sport'),('transport','transport')]:
        idx=[i for i,g in enumerate(groups) if g==groupname]
        center=np.mean(np.array(bpoints)[idx],axis=0)
        offset={'home':[35,-36],'patrol':[-50,-39],'sport':[-64,30],'transport':[40,46]}[groupname]
        text_at(caption,center+offset,group_colors[groupname],ease(u,13.36,13.85)*(1-ease(u,15.0,15.56)))
    if wide:
        arrow(im,tail,bmean,mean_ink,5.8)
        text_at('boatness',(tail+bmean)*.5+[0,-28],(221,160,224),ease(u,22.28,22.95)*(1-ease(u,43.6,44.5)))
    end=bpoints[names.index('houseboat')]
    diff=ease(u,22.4,24.05)
    if diff:arrow(im,bmean,blend(bmean,end,diff),(116,210,249),6.4)
    transfer=ease(u,27.3,33.55)
    if transfer>0:
        start=blend(bmean,tail,transfer)
        actual=end-bmean
        expanded=project(house,280)-tail
        arrow(im,start,start+blend(actual,expanded,transfer),(116,210,249),6.3)
    boat_origin(im,bmean)
    if visit:
        im[:]=blend(im,void,ease(visit,.30,.85)).astype('uint8')
    reveal=ease(u,34.6,38.6)
    if reveal:
        for offset in house_offsets:
            target=project(house+offset,280.)
            arrow(im,tail,blend(project(house,280),target,reveal),(134,185,216),3.6)
        center=project(house,280)
        arrow(im,tail,center,(116,210,249),5.5)
        text_at('house',center+[0,-42],(160,221,249),reveal*(1-ease(u,43.6,44.5))+ease(u,50.62,51.25))
        # At the end-on view the shared tail and mean project to the same point.
        if visit>.99:circle(im,center,3.4,(182,190,176))
    return im
