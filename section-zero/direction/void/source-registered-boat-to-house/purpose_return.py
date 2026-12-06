"""Purpose regrouping, the relative displacement, and the flight to the house mean."""
import math
import numpy as np
import home_space as homes
from teaching_props import prop,window
from direction_details import feed
from concept_map import difference,expanded

def rot_y(a):
    a=math.radians(a)
    return np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]])
def scene(t,api,category_clock,map_phase=None):
    C,side,names,void,arrow,circle,labels,ease,blend,glow,line,sticker,colors,boat_origin,mean_ink,measurement_axes=api
    # Example uses assigned for these workshop instances: living, patrol,
    # recreation, and transport. Each boat keeps its original index.
    groups=['sport','sport','transport','sport','sport','transport','patrol','transport','patrol','sport','home','transport','patrol']
    targets=np.array([[-183,48],[-172,76],[-45,126],[-201,32],[-137,71],[-12,138],[-126,-95],[23,152],[-115,-116],[-189,96],[115,-145],[52,123],[-161,-125]],float)
    # Cruise ship joins the purpose comparison only. The workshop photo keeps its 13 vessels.
    names=[*names,'cruise ship']
    groups.append('home')
    colors={**colors,'cruise ship':(154,200,242)}
    targets=np.vstack([targets,[143,-129]])
    side=np.vstack([side,[0.,0.]])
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
    # One outward camera move spans the local displacement and its growing copy.
    # Retrace to the boat pivot before opening out for the other purposes.
    local_return=ease(q,38.46,40.0)*(1-ease(q,40.0,55.4))
    wide=ease(u,16.9,34.75)*(1-local_return)
    # At the registered local pose the retreat precedes the side turn.
    retreat=ease(u,16.65,23.5)*(1-local_return)
    local_zoom=1-.57*wide
    origin=blend(C,np.array([278.,510.]),wide)
    boat=blend(C,np.array([931.,455.]),wide)
    boat_depth=380*wide
    purpose_depth=-.10*pts[:,0]+np.array([{'sport':-65,'patrol':-100,'transport':156.25,'home':0}[g] for g in groups])
    purpose_depth-=purpose_depth.mean()
    house=origin+delta*1.85
    house_z=purpose_depth[names.index('houseboat')]*1.85*wide
    visit=ease(u,34.75,50.6)*(1-ease(q,35.22,38.34))
    boat_close=0.
    panorama=ease(q,40.0,55.4)
    orbit=ease(u,22.55,35.05)*(1-local_return)
    yaw=math.radians(60)*orbit-math.radians(18)*panorama
    outward=np.array([-math.sin(yaw),0,math.cos(yaw)])
    world_house=np.array([*(house-origin),house_z])
    forward=world_house/np.linalg.norm(world_house)
    def unit(v):return v/np.linalg.norm(v)
    house_right=unit(np.cross([0,1,0],forward))
    house_up=np.cross(forward,house_right)
    angle=math.acos(np.clip(outward@forward,-1,1))
    view=unit(math.sin((1-visit)*angle)*outward+math.sin(visit*angle)*forward) if angle>1e-5 else outward
    right=unit(np.cross([0,1,0],view));up=np.cross(view,right)
    world_boat=np.array([*(boat-origin),boat_depth])
    focus=world_house*visit+world_boat*.67*boat_close
    screen_center=blend(blend(origin,C,visit),np.array([558.,400.]),panorama)
    zoom=(1+2.2*visit+.48*boat_close)*(1-.28*panorama)
    if visit:
        # Keep the house mean in frame throughout the dolly and reverse journey.
        start_right=unit(np.cross([0,1,0],outward))
        wide_tip=origin+np.array([world_house@start_right,world_house[1]])
        target=blend(wide_tip,C,visit)
        rel=world_house-focus
        screen_center=target-zoom*np.array([rel@right,rel@up])
    def project(xy,z=0):
        v=np.array([*(xy-origin),z])-focus
        return screen_center+zoom*np.array([v@right,v@up])
    tail=project(origin)
    ends=blend(side,pts,group)
    bpoints=[project(boat+offset*local_zoom,boat_depth+dz*local_zoom*wide) for offset,dz in zip(ends,purpose_depth)]
    bmean=np.mean(bpoints,axis=0)
    if map_phase is not None:
        base={'house':project(house,house_z),'boatness':bmean}
        for word,vessel,factor in [('patrol','cutter',2.),('sport','speedboat',2.3),('transport','galleon',2.15)]:
            i=names.index(vessel)
            base[word]=project(origin+pts[i]*factor,purpose_depth[i]*factor*wide)
        next_view=expanded(im,map_phase,base,tail,(C,arrow,line,ease,blend,glow),(side,pts,groups))
        if map_phase<.018:
            previous=scene(t,api,category_clock)
            return blend(previous,next_view,ease(map_phase,0,.018)).astype('uint8')
        return next_view
    # Follow the active coordinate origin in world space. When the camera
    # visits house, its focus and the halo travel to the same local point.
    halo_at=blend(project(blend(origin,house,visit),house_z*visit),bmean,boat_close)
    if visit:
        # When the distant tail leaves the frame, follow its shaft to the local tip.
        tip=project(house,house_z)
        for axis,lo,hi in [(0,145,1135),(1,145,575)]:
            if halo_at[axis]<lo or halo_at[axis]>hi:
                boundary=lo if halo_at[axis]<lo else hi
                denom=tip[axis]-halo_at[axis]
                if abs(denom)>1e-5:halo_at=blend(halo_at,tip,np.clip((boundary-halo_at[axis])/denom,0,1))
    halo_radius=124*(1-.8*retreat*(1-visit)*(1-boat_close))
    glow(im,halo_at,halo_radius,1)
    if visit:house_background=im.copy()
    concept_only=ease(q,49.0,55.4)
    for n,g,tip in zip(names,groups,bpoints):
        if n=='cruise ship' and group==0:continue
        if concept_only<1:
            arrow(im,tail,blend(tip,bmean,concept_only),blend(np.array(colors[n]),np.array(group_colors[g]),group),4.4)
    circle(im,tail,3.6,(171,189,177))
    im=measurement_axes(im,t)
    for n,off in [('houseboat',(-80,40)),('cutter',(80,39))]:
        visible=1-ease(u,8.65,9.65)
        if n=='houseboat':
            pending.append((n,bpoints[names.index(n)],[(1040,275),(1080,195)],(179,206,236),ease(u,17.12,17.65)*(1-ease(u,26.2,27.2))))
        mark(n,bpoints[names.index(n)],off,visible)
    # Screen-space labels only during the settled purpose hold.
    label_opacity=ease(u,12.38,12.85)*(1-ease(category_clock,7.65,8.2))
    if label_opacity:
        import cv2 as cv
        bare=im.copy()
        for groupname,caption,left,cy in [('patrol','Patrol',True,212),('home','Staying aboard',False,186),
                                           ('sport','Sport',True,407),('transport','Transport',False,468)]:
            indices=[i for i,g in enumerate(groups) if g==groupname]
            indices.sort(key=lambda i:(names[i] not in ('cutter','houseboat'),names[i]))
            cue={'transport':(.85,1.90),'sport':(2.68,3.35),'patrol':(3.40,4.2),'home':(4.35,7.6)}[groupname]
            emphasis=ease(category_clock,cue[0],cue[0]+.22)*(1-ease(category_clock,cue[1]-.2,cue[1]))
            col=tuple(round(float(v)) for v in blend(np.array(group_colors[groupname]),np.array([245,245,245]),.62*emphasis))
            sign=1 if left else -1
            bracket=285 if left else 995
            rows=cy+(np.arange(len(indices))-(len(indices)-1)/2)*26
            category_x=176 if left else 1125
            pulse=ease(category_clock,cue[0],cue[0]+.26)*(1-ease(category_clock,cue[1]-.28,cue[1]))
            text_at(caption,np.array([category_x,cy]),col,1,26+8*pulse)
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
        # Match the two named vessels to their shared onboard accommodation.
        pair=window(category_clock,3.84,8.15,ease,.52)
        prop(im,'cruise-ship',(873,83),171,pair*.94)
        prop(im,'houseboat',(1073,83),147,pair*ease(category_clock,4.72,5.20)*.94)
    if wide:
        arrow(im,tail,bmean,blend(np.array(mean_ink),np.array([237,208,155]),concept_only),5.8)
        pending.append(('boatness',blend(tail,bmean,.65),[(830,572),(992,610)],mean_ink,ease(u,17.12,17.65)*(1-ease(u,34.8,36.5))))
    end=bpoints[names.index('houseboat')]
    diff=ease(u,17.95,20.45)
    if diff and q<34.4:difference(im,bmean,blend(bmean,end,diff),0.,line,arrow,(235,245,244))
    transfer=ease(u,25.8,34.75)
    if transfer>0 and q<34.4:
        start=blend(bmean,tail,transfer)
        actual=end-bmean
        expanded_vector=project(house,house_z)-tail
        difference(im,start,start+blend(actual,expanded_vector,transfer),transfer,line,arrow,blend(np.array([235,245,244]),np.array([116,210,249]),transfer))
    boat_origin(im,bmean)
    if visit:
        im[:]=blend(im,house_background,ease(visit,.10,.63)).astype('uint8')
    reveal=ease(u,40.1,47.3)
    if u>=34.75:
        center=project(house,house_z)
        if 0<=q<=35.25:
            homes.local_house(im,q,(C,arrow,line,ease,blend),pending)
        elif reveal and q<39.5:
            for x,y in homes.house_plane:
                offset=house_right*x+house_up*y
                target=project(house+offset[:2],house_z+offset[2])
                arrow(im,tail,blend(center,target,reveal*(1-ease(q,36.35,37.95))),(134,185,216),4.0)
        house_visibility=1-ease(q,38.32,39.72)+ease(q,45.8,52)
        if house_visibility:
            arrow(im,tail,blend(tail,center,house_visibility),blend(np.array([116,210,249]),np.array([237,208,155]),concept_only),5.5)
        show=ease(u,34.82,35.65)*(1-ease(u,42.7,43.8))
        local_title=ease(u,50.62,51.25)*(1-ease(q,.1,1.0))
        pending.append(('house',center,[(263,110),(268,76)] if not local_title else [(345,145),(260,128)],(160,221,249),show+local_title))
        depart=ease(q,36.62,37.15)*(1-ease(q,38.65,39.25))
        if depart:pending.append(('house',center,[(280,90),(455,74),(180,145),(700,75)],(168,218,240),depart))
        back=ease(q,38.12,38.39)*(1-ease(q,38.70,39.16))
        if back:pending.append(('boatness',bmean,[(1015,635),(1055,101),(1160,280),(705,86)],mean_ink,back))
        if visit>.99:circle(im,center,3.4,(182,190,176))
    if q>=38.0:
        pending.append(('cutter',bpoints[names.index('cutter')],[(887,246),(940,185)],group_colors['patrol'],ease(q,39.82,40.2)*(1-ease(q,42.25,42.75))))
        # Reuse the same vessel displacements as the earlier house example.
        # Translation and positive scaling preserve direction during each transfer.
        for g,n,start,duration,factor,place in [
                ('patrol','cutter',39.2,6.8,2.0,(275,105)),
                ('sport','speedboat',41.65,7.3,2.30,(125,560)),
                ('transport','galleon',44.1,7.45,2.15,(985,610))]:
            amount=ease(q,start,start+duration)
            growth=ease(q,start-.8,start)
            if not growth:continue
            idx=names.index(n)
            offset=np.array([*pts[idx],purpose_depth[idx]])
            mean=project(origin+factor*offset[:2],factor*offset[2]*wide)
            startpoint=blend(bmean,tail,amount)
            vector=blend(bpoints[idx]-bmean,mean-tail,amount)
            mean_color=blend(np.array(group_colors[g]),np.array([151,204,237]),concept_only)
            arrow(im,startpoint,startpoint+vector*growth,mean_color,5.4)
            feed(im,bmean,tail,mean-tail,(q-start)*.55,
                 ease(q,start+.35,start+1.35)*(1-ease(q,start+duration+1,start+duration+3.8)),line,group_colors[g])
            opened=ease(q,start+duration,start+duration+1.35)
            if opened:
                for sx,sy in homes.house_plane[::2]-homes.house_plane[::2].mean(0):
                    tip=project(origin+factor*offset[:2]+np.array([sx,sy])*.65,factor*offset[2]*wide+.28*sx)
                    spread=opened*(1-ease(q,start+duration+1.2,start+duration+4.1))
                    if spread>0:arrow(im,tail,blend(mean,tip,spread),np.array(group_colors[g])*.76,2.4)
                # The traveling arrow itself is the mean upon arrival.
                steady=ease(q,start+duration,start+duration+.75)
                pending.append((g,mean,[place, (place[0]+75,place[1]-45)],mean_color,steady))
        final=ease(q,52.3,53.3)
        pending.extend([('house',project(house,house_z),[(730,72),(770,110)],(237,208,155),final),
                        ('boatness',bmean,[(1100,478),(1130,545)],(237,208,155),final)])
    for item in pending:
        word=item[0]
        cue={'wood':12.15,'brick':16.45,'stone':17.02,'patrol':46.0,'sport':49.0,'transport':51.6}.get(word)
        pulse=0 if cue is None else math.sin(math.pi*ease(q,cue,cue+1.1))
        homes.callout(im,*item,line,size=25+8*pulse)
    return im
