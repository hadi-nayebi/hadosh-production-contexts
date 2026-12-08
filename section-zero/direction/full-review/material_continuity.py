"""Carry each house through the material-cost turn with one projected set of axes."""
from pathlib import Path
import cv2 as cv
import numpy as np

import approved_direction as edit
import focused_review as film
from continuous_direction_picture import COST_LEVEL, at_word

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/'Section-Zero-Direction-Workshop-Clean.mp4'
TARGET=ROOT/'Section-Zero-Direction-Corrected-Full.mp4'
START, STOP = 447.33, 470.23

# Screen registrations in HOMES order from the adjoining established house views.
ENTRY=np.array([[52,259],[111,328],[273,228],[368,372],[107,217],[207,321],
                [331,279],[120,358],[93,167],[251,255],[430,218],[183,303]],float)-[210,275]
EXIT=np.array([[52,268],[119,339],[266,207],[379,360],[101,220],[212,328],
               [330,266],[133,380],[80,175],[245,254],[420,191],[183,322]],float)-[210,275]

def handler(render, *, compact=False):
    import home_space as homes
    from vector_art import text, dot, INK
    original=homes.local_house
    amber=np.array([144.,186.,213.])
    axis_ink=np.array([140.,158.,151.])
    cost=at_word(68,'price') if compact else at_word(69,'cost')
    entry_end=450.58 if compact else 452.4
    rise_time=1.72 if compact else 2.13
    def at(input_frame,t):
        if not START<t<STOP:
            return input_frame

        enter=film.smooth(t,447.65,entry_end)
        depart=film.smooth(t,466.15,469.82)
        lift=film.smooth(t,cost-.14,cost+rise_time)*(1-film.smooth(t,466.15,468.7))
        pigments=film.smooth(t,448.45,451.1)*(1-film.smooth(t,466.3,468.85))
        axes=1-film.smooth(t,467.45,469.03)
        cost_axis=film.smooth(t,cost-.28,cost+.47)*(1-film.smooth(t,466.40,468.26))
        east=np.array([np.cos(np.deg2rad(18)),np.sin(np.deg2rad(18))*np.cos(np.deg2rad(61))])
        north=np.array([np.sin(np.deg2rad(18)),-np.cos(np.deg2rad(18))*np.cos(np.deg2rad(61))])
        up=np.array([0.,-np.sin(np.deg2rad(61))])
        flat=homes.area_age[:,0,None]*east-homes.area_age[:,1,None]*north
        tips=((1-enter)*ENTRY+enter*flat)*(1-depart)+depart*EXIT+COST_LEVEL[:,None]*up*lift

        def local(im,q,api,pending):
            origin,arrow,line,_,_=api
            # The age and floor-area directions share this graph's projection.
            # Their original traces shorten into labels attached to the axes.
            def caption(item,xy,alpha,size=22):
                text(im,item,float(xy[0]),float(xy[1]),size,alpha,INK)
            a=origin+((1-enter)*np.array([21,-132])+enter*north*232)
            b=origin+((1-enter)*np.array([235,27])+enter*east*276)
            for endpoint in (a,b):
                line(im,origin,endpoint,axis_ink*axes,1)
            # The old leaders are still registered until their captions leave.
            legacy=1-film.smooth(t,447.58,448.43)
            line(im,a,a+[-68,-88],axis_ink*legacy,1)
            line(im,b,b+[45,12],axis_ink*legacy,1)
            caption('age (years)',a+[-133,-105],legacy,22)
            caption('floor area (sq m)',b+[165,14],legacy,22)
            legibility=film.smooth(t,448.33,449.24)*axes
            caption('age',a+[19,-18],legibility)
            caption('floor area',b+[63,10],legibility)
            if cost_axis>.01:
                upper=origin+up*201
                lower=origin-up*133
                line(im,lower,origin,axis_ink*cost_axis*.56,1)
                line(im,origin,upper,axis_ink*cost_axis,1)
                for level in (-100,-50,50,100,150):
                    seat=origin+up*level
                    line(im,seat+[-4,0],seat+[4,0],axis_ink*cost_axis*.68,1)
                caption('material cost',upper+[0,-20],cost_axis,23)
            # Each house stays attached to its own arrow while its height changes.
            for k,(_,_,_,material) in enumerate(homes.HOMES):
                hue=amber*(1-pigments)+np.array(homes.INK[material])*pigments
                arrow(im,origin,origin+tips[k],hue,4.0)
            if pigments>.01:
                for k,name in enumerate(homes.MATERIALS):
                    x=482.+128*k
                    dot(im,(x,551),4,np.array(homes.INK[name])*pigments)
                    text(im,name,x+13,551,22,pigments*.90,INK,left=True)

        homes.local_house=local
        try:
            drawn=render.frame(round(t*30)-9236)
        finally:
            homes.local_house=original
        # Align both boundary views before dissolving the finishing grade.
        # The teaching geometry has already completed its move at these joins.
        blend=film.smooth(t,START,447.56)*(1-film.smooth(t,469.97,STOP))
        return cv.addWeighted(input_frame,1-blend,drawn,blend,0) if blend<1 else drawn
    return at

def main():
    render,_=edit.load_computer()
    edit.MASTER,edit.TARGET=MASTER,TARGET
    edit.apply_patches([(START,STOP,lambda:handler(render))],stem='material-continuity')

if __name__=='__main__':
    main()
