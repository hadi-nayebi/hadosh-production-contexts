import numpy as np
WIDTH,HEIGHT=1280,720
CENTER=np.array([640.,360.])
def smooth(v, a, b):
    u = np.clip((v-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)
xs=np.arange(WIDTH,dtype='f4')[None,:]
ys=np.arange(HEIGHT,dtype='f4')[:,None]
def void(p, center):
    center=np.clip(center,[-1400,-500],[2700,1200])
    dx=(xs-center[0])/WIDTH
    dy=(ys-center[1])/HEIGHT
    progress=smooth(p,.48,.98)
    floor=np.maximum(dy-.045,0)
    fog=np.exp(-((dy-.12)/.12)**2-(dx/.64)**2)
    grad=np.exp(-((dx+.07)/.53)**2-((dy+.12)/.61)**2)
    # Soft reflections in a sloping floor, never a second plotted point.
    sheen=np.exp(-((dx+.12-.33*floor)/(.048+.56*floor))**2)*floor
    # Two broad pools of grazing light shift down the floor during the dolly.
    # Their width increases toward camera, giving depth without diagram marks.
    near=np.exp(-((dy-(.32+.19*progress))/.050)**2-((dx+.20)/.41)**2)
    far=np.exp(-((dy-(.16+.055*progress))/.023)**2-((dx-.16)/.32)**2)
    beam=np.exp(-((dx-.30+.32*(dy+.5))/.14)**2)*np.exp(-((dy+.40)/.28)**2)
    light=(2.4*grad+4.7*fog+6.0*sheen+4.2*far+6.5*near+2.6*beam)*(1+progress*.35)
    base=np.empty((HEIGHT,WIDTH,3),np.uint8)
    for channel,coeff in enumerate([1.72,1.20,.55]):
        base[:,:,channel]=np.clip((9,7,5)[channel]+coeff*light,0,255)
    # The apparent size of this far-away beacon is bounded during the crossing.
    r=2.3+2.65*progress
    x,y=center
    left=max(round(x-24),0);top=max(round(y-24),0);right=min(round(x+25),WIDTH);bottom=min(round(y+25),HEIGHT)
    if right>left and bottom>top:
        rho2=(xs[:,left:right]-x)**2+(ys[top:bottom,:]-y)**2
        glow=.26*np.exp(-rho2/(2*(r*1.75)**2))
        disk=np.clip(r+.5-np.sqrt(rho2),0,1)
        patch=base[top:bottom,left:right].astype('f4')
        patch+=glow[:,:,None]*np.array([123,174,142],dtype='f4')
        base[top:bottom,left:right]=np.uint8(patch*(1-disk[:,:,None])+np.array([193,221,195])*disk[:,:,None])
    return base
