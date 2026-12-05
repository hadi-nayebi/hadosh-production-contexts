"""Purpose regrouping, the relative displacement, and the flight to the house mean."""
import math
import numpy as np

def rot_y(a):
    a=math.radians(a)
    return np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]])
def scene(t,api):
    C,side,names,void,arrow,circle,labels,ease,blend,glow,line,sticker,colors,boat_origin,mean_ink,measurement_axes=api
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
    group=ease(u,9.75,12.35)
    wide=ease(u,20.1,22.25)
    # At the registered local pose the retreat precedes the side turn.
    retreat=ease(u,18.65,20.05)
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
    ends=blend(side,pts,group)
    rock=math.radians(17)*math.sin(math.pi*ease(u,16.95,18.55))
    if rock:
        z=ends[:,0]*.28-ends[:,1]*.35
        ends[:,0]=ends[:,0]*math.cos(rock)+z*math.sin(rock)
    bpoints=[project(boat+offset*local_zoom,85*wide) for offset in ends]
    bmean=np.mean(bpoints,axis=0)
    # Follow the active coordinate origin in world space. When the camera
    # visits house, its focus and the halo travel to the same local point.
    halo_at=project(blend(origin,house,visit),280*visit)
    halo_radius=124*(1-.8*retreat*(1-visit))
    glow(im,halo_at,halo_radius,1)
    if visit:house_background=im.copy()
    for n,g,tip in zip(names,groups,bpoints):
        arrow(im,tail,tip,blend(np.array(colors[n]),np.array(group_colors[g]),group),4.4)
    circle(im,tail,3.6,(171,189,177))
    im=measurement_axes(im,t)
    for n,off in [('houseboat',(-80,40)),('cutter',(80,39))]:
        visible=1-ease(u,8.65,9.65)
        if n=='houseboat':
            visible+=ease(u,22.3,22.95)*(1-ease(u,26.2,27.2))
        mark(n,bpoints[names.index(n)],off,visible)
    # Screen-space labels only during the settled purpose hold.
    label_opacity=ease(u,12.38,12.85)*(1-ease(u,16.38,16.90))
    if label_opacity:
        import cv2 as cv
        bare=im.copy()
        for groupname,caption,left,cy in [('patrol','Patrol',True,212),('home','Living aboard',False,186),
                                           ('sport','Sport',True,407),('transport','Transport',False,468)]:
            indices=[i for i,g in enumerate(groups) if g==groupname]
            indices.sort(key=lambda i:(names[i] not in ('cutter','houseboat'),names[i]))
            col=group_colors[groupname]
            sign=1 if left else -1
            bracket=285 if left else 995
            rows=cy+(np.arange(len(indices))-(len(indices)-1)/2)*26
            category_x=195 if left else 1100
            text_at(caption,np.array([category_x,cy]),col,1,26)
            # One fine connector per category keeps the individual tips legible.
            featured=next((i for i in indices if names[i] in ('houseboat','cutter')),None)
            anchor=bpoints[featured] if featured is not None else np.mean(np.array(bpoints)[indices],axis=0)
            guide=tuple(int(c*.58) for c in col)
            line(im,anchor,np.array([410 if left else 873,cy]),guide,1)
            line(im,np.array([bracket,rows[0]-8]),np.array([bracket,rows[-1]+8]),guide,1)
            for idx,y in zip(indices,rows):
                label=names[idx]
                (w,h),_=cv.getTextSize(label,cv.FONT_HERSHEY_DUPLEX,.61,1)
                x=bracket+sign*14-(0 if left else w)
                cv.putText(im,label,(int(x),round(y+h/2)),cv.FONT_HERSHEY_DUPLEX,.61,
                           (230,238,239) if idx==featured else (190,201,204),1,cv.LINE_AA)
        im=cv.addWeighted(im,label_opacity,bare,1-label_opacity,0)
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
        im[:]=blend(im,house_background,ease(visit,.30,.85)).astype('uint8')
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
