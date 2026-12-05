"""Purpose regrouping, the relative displacement, and the flight to the house mean."""
import math
import numpy as np
import home_space as homes

def rot_y(a):
    a=math.radians(a)
    return np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]])
def scene(t,api,category_clock):
    C,side,names,void,arrow,circle,labels,ease,blend,glow,line,sticker,colors,boat_origin,mean_ink,measurement_axes=api
    # Example uses assigned for these workshop instances: living, patrol,
    # recreation, and transport. Each boat keeps its original index.
    groups=['sport','sport','transport','sport','sport','transport','patrol','transport','patrol','sport','home','transport','patrol']
    targets=np.array([[-183,48],[-172,76],[-45,126],[-201,32],[-137,71],[-12,138],[-126,-95],[23,152],[-115,-116],[-189,96],[115,-145],[52,123],[-161,-125]],float)
    pts=targets-targets.mean(0)
    group_colors={'sport':(168,121,214),'patrol':(230,183,94),'home':(111,197,234),'transport':(167,211,115)}
    delta=pts[names.index('houseboat')]
    u=t-68.8
    q=t-121.4
    pending=[]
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
    wide=ease(u,16.38,17.1)
    # At the registered local pose the retreat precedes the side turn.
    retreat=ease(u,15.96,16.35)
    local_zoom=1-.57*wide
    origin=blend(C,np.array([278.,510.]),wide)
    boat=blend(C,np.array([931.,455.]),wide)
    boat_depth=380*wide
    purpose_depth=-.10*pts[:,0]+np.array([{'sport':-65,'patrol':-100,'transport':156.25,'home':0}[g] for g in groups])
    purpose_depth-=purpose_depth.mean()
    house=origin+delta*1.85
    house_z=purpose_depth[names.index('houseboat')]*1.85
    visit=ease(u,44.55,50.6)*(1-ease(q,35.25,39.0))
    boat_close=.48*ease(q,39.0,39.8)*(1-ease(q,42.8,45.8))
    panorama=ease(q,44.0,51.5)
    yaw=math.radians(60)*wide-math.radians(18)*panorama
    outward=np.array([-math.sin(yaw),0,math.cos(yaw)])
    world_house=np.array([*(house-origin),house_z])
    forward=world_house/np.linalg.norm(world_house)
    def unit(v):return v/np.linalg.norm(v)
    house_right=unit(np.cross([0,1,0],forward))
    house_up=np.cross(forward,house_right)
    view=unit(blend(outward,forward,visit))
    right=unit(np.cross([0,1,0],view));up=np.cross(view,right)
    world_boat=np.array([*(boat-origin),boat_depth])
    focus=world_house*visit+world_boat*.67*boat_close
    screen_center=blend(blend(origin,C,visit),np.array([558.,400.]),panorama)
    zoom=(1+2.2*visit+.48*boat_close)*(1-.28*panorama)
    def project(xy,z=0):
        v=np.array([*(xy-origin),z])-focus
        return screen_center+zoom*np.array([v@right,v@up])
    tail=project(origin)
    ends=blend(side,pts,group)
    rock=math.radians(17)*math.sin(math.pi*ease(u,15.4,15.92))
    if rock:
        z=ends[:,0]*.28-ends[:,1]*.35
        ends[:,0]=ends[:,0]*math.cos(rock)+z*math.sin(rock)
    bpoints=[project(boat+offset*local_zoom,boat_depth+dz*local_zoom*wide) for offset,dz in zip(ends,purpose_depth)]
    bmean=np.mean(bpoints,axis=0)
    # Follow the active coordinate origin in world space. When the camera
    # visits house, its focus and the halo travel to the same local point.
    halo_at=blend(project(blend(origin,house,visit),house_z*visit),bmean,boat_close)
    halo_radius=124*(1-.8*retreat*(1-visit)*(1-boat_close))
    glow(im,halo_at,halo_radius,1)
    if visit:house_background=im.copy()
    for n,g,tip in zip(names,groups,bpoints):
        arrow(im,tail,tip,blend(np.array(colors[n]),np.array(group_colors[g]),group),4.4)
    circle(im,tail,3.6,(171,189,177))
    im=measurement_axes(im,t)
    for n,off in [('houseboat',(-80,40)),('cutter',(80,39))]:
        visible=1-ease(u,8.65,9.65)
        if n=='houseboat':
            pending.append((n,bpoints[names.index(n)],[(1040,275),(1080,195)],(179,206,236),ease(u,17.12,17.65)*(1-ease(u,26.2,27.2))))
        mark(n,bpoints[names.index(n)],off,visible)
    # Screen-space labels only during the settled purpose hold.
    label_opacity=ease(u,12.38,12.85)*(1-ease(category_clock,6.3,6.78))
    if label_opacity:
        import cv2 as cv
        bare=im.copy()
        for groupname,caption,left,cy in [('patrol','Patrol',True,212),('home','Living aboard',False,186),
                                           ('sport','Sport',True,407),('transport','Transport',False,468)]:
            indices=[i for i,g in enumerate(groups) if g==groupname]
            indices.sort(key=lambda i:(names[i] not in ('cutter','houseboat'),names[i]))
            cue={'transport':(.1,1.62),'sport':(1.95,2.96),'patrol':(2.98,3.96),'home':(4.0,6.25)}[groupname]
            emphasis=ease(category_clock,cue[0],cue[0]+.22)*(1-ease(category_clock,cue[1]-.2,cue[1]))
            col=tuple(round(float(v)) for v in blend(np.array(group_colors[groupname]),np.array([245,245,245]),.62*emphasis))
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
        pending.append(('boatness',blend(tail,bmean,.65),[(830,572),(992,610)],mean_ink,ease(u,17.12,17.65)*(1-ease(u,43.6,44.5))))
    end=bpoints[names.index('houseboat')]
    diff=ease(u,18.95,20.55)
    if diff and q<35:arrow(im,bmean,blend(bmean,end,diff),(116,210,249),6.4)
    transfer=ease(u,27.3,33.55)
    if transfer>0 and q<35:
        start=blend(bmean,tail,transfer)
        actual=end-bmean
        expanded=project(house,house_z)-tail
        arrow(im,start,start+blend(actual,expanded,transfer),(116,210,249),6.3)
    boat_origin(im,bmean)
    if visit:
        im[:]=blend(im,house_background,ease(visit,.30,.85)).astype('uint8')
    reveal=ease(u,34.6,38.6)
    if reveal:
        center=project(house,house_z)
        if 0<=q<=35.25:
            homes.local_house(im,q,(C,arrow,line,ease,blend),pending)
        else:
            for x,y in homes.house_plane:
                offset=house_right*x+house_up*y
                target=project(house+offset[:2],house_z+offset[2])
                arrow(im,tail,blend(center,target,reveal),(134,185,216),4.0)
        arrow(im,tail,center,(116,210,249),5.5)
        show=reveal*(1-ease(u,43.6,44.5))
        local_title=ease(u,50.62,51.25)*(1-ease(q,.1,1.0))
        pending.append(('house',center,[(263,110),(268,76)] if not local_title else [(345,145),(260,128)],(160,221,249),show+local_title))
        if visit>.99:circle(im,center,3.4,(182,190,176))
    if q>=38.0:
        pending.append(('cutter',bpoints[names.index('cutter')],[(887,246),(940,185)],group_colors['patrol'],ease(q,39.82,40.2)*(1-ease(q,42.25,42.75))))
        # Reuse the same vessel displacements as the earlier house example.
        # Translation and positive scaling preserve direction during each transfer.
        for g,n,start,duration,factor,place in [
                ('patrol','cutter',38.95,4.1,2.0,(275,105)),
                ('sport','speedboat',42.85,4.0,2.30,(220,555)),
                ('transport','galleon',45.85,4.0,2.15,(792,655))]:
            amount=ease(q,start,start+duration)
            growth=ease(q,start-.8,start)
            if not growth:continue
            idx=names.index(n)
            offset=np.array([*pts[idx],purpose_depth[idx]])
            mean=project(origin+factor*offset[:2],factor*offset[2])
            startpoint=blend(bmean,tail,amount)
            vector=blend(bpoints[idx]-bmean,mean-tail,amount)
            arrow(im,startpoint,startpoint+vector*growth,group_colors[g],5.4)
            opened=ease(q,start+duration-.4,start+duration+1.15)
            if opened:
                for sx,sy in homes.house_plane[::2]-homes.house_plane[::2].mean(0):
                    tip=project(origin+factor*offset[:2]+np.array([sx,sy])*.65,factor*offset[2]+.28*sx)
                    arrow(im,tail,blend(mean,tip,opened),np.array(group_colors[g])*.76,2.4)
                arrow(im,tail,mean,group_colors[g],5)
                steady=ease(q,51.6,52.45)
                pending.append((g,mean,[place, (place[0]+75,place[1]-45)],group_colors[g],steady))
        final=ease(q,51.6,52.45)
        pending.extend([('house',project(house,house_z),[(730,72),(770,110)],(160,221,249),final),
                        ('boatness',bmean,[(1100,478),(1130,545)],mean_ink,final)])
    for item in pending:homes.callout(im,*item,line)
    return im
