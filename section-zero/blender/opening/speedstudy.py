"""Follow the same two pins in height, with the measured footprint fixed."""
from motifs import *
import lattice, maproom, move
SPEED=maproom.XY['speedboat']
HOUSE=maproom.XY['houseboat']

def eased(f,a,b):
    u=min(1.,max(0.,(f-a)/(b-a)))
    return u*u*(3.-2.*u)

def height(f,k):
    # Each unit of speed corresponds to the same vertical displacement.
    extra=.768*eased(f,213,240)+.256*eased(f,330,368) if k=='speedboat' else -.62*eased(f,264,302)
    return lattice.lift(f)+extra

def plate3(p):
    # Exact switch from the two-slot readout. Open the third slot without
    # moving the first two numbers relative to one another.
    root=empty('B036 | Speedboat coordinates',(.692,-1.112,.036),p)
    face=plate(root,'Coordinates | ink',(0,0,.011),.554,.178,INK,.032,.018)
    scl(face,(17,1),(37,(1.414,1,1)))
    loc(face,(17,(0,0,.011)),(37,(.115,0,.011)))
    for x,char in [(-.200,'['),(-.022,','),(.200,']'),(-.111,'6'),(.101,'2')]:
        t=typ(root,char,(x,.007 if char in '[,]' else .002,.023 if char in '[,]' else .025),
              .079 if char in '[,]' else .085,PAPER,'mono')
        if char==']':loc(t,(17,(x,.007,.023)),(37,(x+.23,.007,.023)))
    for x,c,f in [(.196,',',27),(.318,'0',31)]:
        b=empty('Third slot | '+c,(x,.006,.026),root)
        typ(b,c,(0,0,0),.087,HONEY,'mono')
        on(b,f,9)
        if c=='0':
            tap(b,71,21,1.25)
            # Zero on the reference plane. The first climb introduces
            # a positive value, and only the third digit varies thereafter.
            off(b,234,1)
            first=empty('Third slot | 3',(x,.006,.026),root)
            typ(first,'3',(0,0,0),.087,HONEY,'mono')
            on(first,234,1)
            tap(first,235,12,1.15)
            off(first,361,1)
            faster=empty('Third slot | 4',(x,.006,.026),root)
            typ(faster,'4',(0,0,0),.087,HONEY,'mono')
            on(faster,361,1)
            tap(faster,362,13,1.17)
            tap(faster,435,21,1.25)
    scl(root,(8,0),(9,1),(20,1),(58,1.10),(502,1.10),(518,0))
    for f in list(range(9,99))+list(range(128,191))+list(range(213,241))+list(range(330,369)):
        t=eased(f,60,98)
        low=-1.112-.114*eased(f,16,44)
        pos=(.692-.066*t,low+(SPEED[1]-low)*t,.036+t*(height(f,'speedboat')+.342-.036))
        key(root,'location',f,pos,'LINEAR')
        if f<99:
            turn=move.ease((f-1)/96) if f<=97 else 1.
            key(root,'rotation_euler',f,(.457+(lattice.VIEW-.457)*turn,0,0),'LINEAR')
    return root

def example(p,k):
    quick=k=='speedboat'
    x,y=(SPEED if quick else HOUSE)
    a=empty('B037 | Lift '+k,(.748,y,0),p)
    b=fleet(a,k,(0,0,.047),.502 if quick else .490,angle=-.34 if quick else -.31)
    b.rotation_euler.z=.48 if quick else -.43
    on(a,206 if quick else 269,17)
    for f in ([206]+list(range(213,241))+list(range(330,369)) if quick else range(264,303)):
        key(a,'location',f,(.748,y,height(f,k)),'LINEAR')
    off(a,502,16)
    return a

def projection(p):
    x,y=SPEED
    foot=empty('B038 | Size and history stay fixed',(x,y,.013),p)
    edge=h.emit('B038 | Ground mark','#522714')
    light=h.emit('B038 | Warm light','#FFC657')
    rim(foot,.111,edge,z=.0,weight=.012)
    rim(foot,.109,light,z=.009,weight=.006)
    pin(foot,(0,0,.005),.029,COPPER,.008)
    on(foot,97,17)
    tap(foot,381,29,1.54)
    tap(foot,466,32,1.33)
    off(foot,500,17)
    sight=empty('B038 | Plumb line',(x,y,.024),p)
    for i in range(21):
        a=i/21.
        rod(sight,'Drop | warm core',(0,0,a),(0,0,a+.023),.010,light)
        rod(sight,'Drop | warm edge',(0,.008,a),(0,.008,a+.023),.0158,edge)
    for f in list(range(128,191))+list(range(213,241))+list(range(330,369)):
        key(sight,'scale',f,(1,1,max(.0001,height(f,'speedboat')-.055)),'LINEAR')
    scl(sight,(127,0),(502,(1,1,height(502,'speedboat')-.055)),(518,0))

def build(p):
    private=empty('B036 | Speed study',(0,0,0),p)
    plate3(private)
    example(private,'speedboat')
    example(private,'houseboat')
    projection(private)
    for o in private.children_recursive:o.visible_shadow=False
