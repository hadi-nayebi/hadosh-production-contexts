"""Individually editable enamel, brass and cast letterforms for Unit 1."""
import bpy
from math import sin,cos
from studio import text,mat,rad,empty,box,cyl

def paint(name,rgb,fill):
    m=mat(name,rgb)
    m.node_tree.nodes["Bounce"].inputs[1].default_value=fill
    return m

def casting(name,body,font,w,h,ink,edge,sides,spacing,tilt=64):
    # Each surface has its own slab. The air gaps between their front faces
    # prevent the cut-through artifacts of coplanar type at workshop scale.
    g=empty(name)
    profile=empty(name+" | profile",parent=g)
    r=rad(tilt)
    profile.rotation_euler=(r,0,0)
    layers=[]
    for suffix,rgb,fill,z,d,bevel,spread in (
        ("sides",sides,.32,0,.065,.005,.026),
        ("brass lip",edge,.38,.080,.008,.002,.024),
        ("enamel",ink,.24,.103,.009,.001,0)):
        m=paint(name+" | "+suffix,rgb,fill)
        a=text(name+" | "+suffix,body,(0,0,0),1,m,profile,(0,0,0),font,d,bevel)
        a.data.offset=spread*(.75 if body=="ENGLISH" else 1)
        a.data.space_character=spacing
        a.data.resolution_u=12
        layers.append((a,z))
    bpy.context.view_layer.update()
    bb=layers[0][0].bound_box
    xmin,xmax=min(p[0] for p in bb),max(p[0] for p in bb)
    ymin,ymax=min(p[1] for p in bb),max(p[1] for p in bb)
    sx=w/(xmax-xmin)
    sy=h/(ymax-ymin)
    for a,z in layers:
        a.scale=(sx,sy,sx)
        a.location=(-sx*(xmin+xmax)/2,0,z*sx)
    profile.location.z=-ymin*sy*sin(r)+.113*sx*cos(r)+.002
    return g

def nameboard(font):
    """A small freestanding enamel sign, hinged to the back bench."""
    sign=empty("B007 | On the back bench")
    sign.location=(0,4.22,.552)
    board=empty("Models | panel",parent=sign)
    board.rotation_euler.x=rad(70)
    board.location.z=.462
    body=paint("Sign | deep green enamel","#092F34",.30)
    brass=paint("Sign | satin brass","#C48D43",.26)
    edge=paint("Sign | shaded binding","#382735",.29)
    face=paint("Sign | brushed lettering","#F4C571",.45)
    box("Models | body",(0,0,0),(4.76,.862,.150),edge,.064,board)
    box("Models | fine keyline",(0,0,.053),(4.71,.808,.081),brass,.036,board)
    box("Models | inset",(0,0,.075),(4.64,.742,.057),body,.027,board)
    for side in (-1,1):
        box("Models | base",(1.91*side,0,.052),(.29,.31,.104),brass,.021,sign)
        cyl("Models | brass pin",(2.212*side,0,.108),.032,.017,brass,board,bevel=.005)
    letters=text("B007 | LANGUAGE MODELS","LANGUAGE MODELS",(0,0,.142),1,face,board,(0,0,0),font,.034,.003)
    letters.data.space_character=1.105
    letters.data.space_word=1.24
    bpy.context.view_layer.update()
    bb=letters.bound_box
    x0,x1=min(p[0] for p in bb),max(p[0] for p in bb)
    y0,y1=min(p[1] for p in bb),max(p[1] for p in bb)
    sx=4.15/(x1-x0)
    sy=.484/(y1-y0)
    letters.scale=(sx,sy,sx)
    letters.location=(-.5*(x0+x1)*sx,-.5*(y0+y1)*sy,.104+.037*sx)
    return sign
