"""What a vessel is for. The examples sit in front of the same spatial map."""
from motifs import *

ANG = pi/2 - .13962634
DIST = 6.28
DEPTH = 1.55
S = 1 - DEPTH / DIST

def placed(x, y, depth=DEPTH):
    u = 1-depth/DIST
    return Vector((x*u, y*u*cos(ANG)-depth*sin(ANG),
                   1.30+y*u*sin(ANG)+depth*cos(ANG)))

BASE = placed(-1.153,-1.192)
# Use a bright dash on the dark register and deeper tones on the warm tray.
CUE={'SIZE':('#9EC9FF','#2D5088'),
     'HISTORY':('#60E7D2','#006858'),
     'SPEED':('#FFD18A','#A25110')}

def vessels(root):
    # The cutter's red side stripe stays visible as its hull turns.
    patrol=empty('B043 | Patrol course',placed(1.456,-1.19),root)
    cutter=boats.make('cutter',patrol)
    cutter.scale=(.46,)*3
    loc(patrol,(985,placed(1.456,-1.19)),(1001,placed(1.56,-1.19)),
        (1028,placed(1.81,-1.19)),(1040,placed(1.83,-1.19)))
    for t,a in [(985,-.19),(1008,.05),(1032,.19)]:
        key(patrol,'rotation_euler',t,(0,0,a))
    on(patrol,985,10)
    off(patrol,1281,20)
    # Two short feathers of wake mark the glide. They dissolve at rest.
    wake=empty('Patrol | Wake',(-.18,0,.01),patrol)
    for side in [-1,1]:
        stroke(wake,'Foam',[(0,.033*side,0),(-.072,.048*side,.005),
                            (-.179,.144*side,0)],.007,'#327C80')
        stroke(wake,'Bow wash',[(-.042,.041*side,.003),(-.116,.085*side,.003)],.006,TEAL)
    on(wake,993,10)
    off(wake,1024,12)

    home=empty('B044 | Home',BASE,root)
    model=boats.make('houseboat',home)
    model.scale=(.463,)*3
    model.rotation_euler.z=-.18
    on(home,1169,13)
    off(home,1768,15)
    # Two panes per window preserve the mullions of the clay model.
    window=h.emit('Home | Amber glass','#FF971D',1.09)
    for j,x in enumerate((-.295,.132)):
        panes=empty('Home | Cabin window', (x,-.164,.255), model)
        for side in (-1,1):
            box('Home | Lamp',(.031*side,0,0),(.050,.008,.093),window,parent=panes)
            box('Home | Reflector',(.031*side,-.005,.024),(.045,.003,.024),m('#FFFDB1'),parent=panes)
        on(panes,1206+j*3,9)
    for name,origin,dest,start in [
        ('Home',(-.014,-1.016),(-.805,-1.134),1176),
        ('Patrol',(1.224,-.80),(1.566,-1.105),1021)]:
        a,b=placed(*origin),placed(*dest)
        thread=empty('Function | '+name,a,root)
        rod(thread,'Connection | '+name,(0,0,0),b-a,.0049,'#05544C')
        on(thread,start,14)
        off(thread,1280,13)
    return home


def bracket(parent):
    # In front of the other objects, using the same camera basis as the map.
    depth=2.18
    rig=empty('B045 | Three independent values',placed(0,-1.431,depth),parent)
    rig.rotation_euler.x=ANG
    rig.scale=(1-depth/DIST,)*3
    rack=empty('Coordinate register',(0,0,0),rig)
    on(rack,1315,19)
    # Leave with the camera as a single 4-slot register.
    off(rack,1848,1)
    enamel=plate(rack,'Coordinate ink',(0,0,.006),2.25,.304,INK,.061,.022)
    scl(enamel,(1580,1),(1596,(1.18,1,1)))
    row=empty('B046 | Make room',(0,0,.023),rack)
    loc(row,(1580,(0,0,.023)),(1596,(-.20,0,.023)))
    for x,char in [(-.469,','),(.347,',')]:
        typ(row,char,(x,0,.005),.14,HONEY,'mono')
    for i,(x,title,width,start,stop) in enumerate([
        (-.705,'SIZE',.43,1340,1397),(-.058,'HISTORY',.686,1402,1450),
        (.654,'SPEED',.486,1454,1512)]):
        typ(row,title,(x,0,.006),.141,PAPER,'label',width)
        emphasis=empty('B045 | '+title,(x,-.105,.008),row)
        half_width=width*(.37 if title=='SPEED' else .46)
        rod(emphasis,'Indicator | '+title,(-half_width,0,0),(half_width,0,0),.013,h.emit('Cue | '+title,CUE[title][0]))
        on(emphasis,start,8)
        off(emphasis,stop-7,7)
        on(emphasis,1746+i*6,7)
    for side in (-1,1):
        arm=empty('Register jaw',(side*1.001,0,.025),rack)
        stroke(arm,'Bracket',[(-.049*side,.092,0),(0,.092,0),(0,-.092,0),(-.049*side,-.092,0)],.009,HONEY)
        loc(arm,*[(t,(x*side,0,.025)) for t,x in [(1580,1.001),(1596,1.201)]])
    last=empty('B046 | A fourth value',(.869,0,.026),rack)
    typ(last,',',(-.163,0,.005),.14,HONEY,'mono')
    typ(last,'?',(.064,0,.005),.17,'#FFAD40','label')
    on(last,1587,10)



def stroke_arrow(study,d,colour,when,shade):
    vec=Vector(d)
    axis=empty('B045 | '+shade,(0,0,0),study)
    # Project the broad faces in the plane facing the audience.
    right=vec.normalized().cross(Vector((0,-sin(ANG),cos(ANG)))).normalized()
    s=.024 if vec.y==0 else .031
    w=.018 if vec.y==0 else .029
    tip=vec+vec.normalized()*s
    shaft=rod(axis,shade+' | Rail',(0,0,0),vec,.0075,colour)
    if shade=='Speed':
        rod(axis,'Speed | Starting mark',(-.059,0,0),(.059,0,0),.007,colour)
    if shade=='History':
        for j in range(1,4):
            # Receding in world Y naturally tapers the projected spacing.
            y=vec.y*j*.231
            rod(axis,'History | Depth notch',(-.032,y,0),(.032,y,0),.0055,colour)
    base=vec-vec.normalized()*s
    mesh(shade+' | Arrow',[base+right*w,base-right*w,tip],[(0,1,2)],(0,0,0),m(colour),axis)
    on(axis,when,17)


def trials(parent,home):
    # This origin sits at the lower starboard corner of the model at rest.
    # A fresh trial always starts with the same position and heading.
    origin=BASE+Vector((.296,0,.008))
    study=empty('B045 | Shared corner',origin,parent)
    scl(home,(1305,1),(1330,.80),(1768,.80))
    pivot=ball('Corner | Copper rivet',(0,0,0),.019,m(HONEY),study)
    on(pivot,1328,9)
    for d,start,apex,pause,stop,title in [
        ((.506,0,0),1337,1363,1381,1399,'Size'),
        ((0,.731,0),1403,1424,1436,1451,'History'),
        ((0,0,.223),1453,1478,1490,1512,'Speed')]:
        v=Vector(d)
        loc(home,(start,BASE),(apex,BASE+v),(pause,BASE+v),(stop,BASE))
        stroke_arrow(study,v,CUE[title.upper()][1],start,title)
    # Show the right angle at the meeting of the three true world axes.
    corner=empty('B046 | Right angle witness',(0,0,0),study)
    stroke(corner,'Corner',[(0,0,.05),(.05,0,.05),(.05,0,0)],.005,TEAL)
    stroke(corner,'Corner',[(0,.132,0),(.082,.132,0),(.082,0,0)],.005,TEAL)
    on(corner,1515,13)
    tap(corner,1733,26,1.27)
    # One dotted probe tests several positions in the existing space.
    probe=empty('B047 | Trial direction',(0,0,0),study)
    for i in range(7):
        rod(probe,'Trial | Segment',(.070*i+.019,0,0),(.070*i+.062,0,0),.011,COPPER)
    mesh('Trial | Point',[(.474,0,-.038),(.474,0,.038),(.549,0,0)],[(0,1,2)],(0,0,0),m(COPPER),probe)
    on(probe,1636,15)
    for t,azimuth,elevation in [(1637,.42,-.20),(1661,.42,-.20),
                                (1685,1.01,-.155),(1700,1.01,-.155),
                                (1718,.22,-.49),(1737,.22,-.49)]:
        key(probe,'rotation_euler',t,(0,elevation,azimuth))
    off(probe,1736,10)
    off(study,1768,15)


def build(parent):
    root=empty('04 | Purpose study',(0,0,0),parent)
    home=vessels(root)
    bracket(root)
    trials(root,home)
    for obj in root.children_recursive:
        obj.visible_shadow=False
