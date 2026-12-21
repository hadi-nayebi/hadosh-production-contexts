"""Two equal engraved brass leaves sharing a hinge directly below four."""
from motifs import *
DATUM=-1.9
LENGTH=1.6
PIVOT=DATUM+LENGTH
HEIGHT=-.665
BRASS='#E6AD55'
DARK='#875024'
GOLD='#FFDA81'
DEEP='#55361D'

def face(o,sign,level):
    # The brass rule is readable from either side of the fold.
    f=empty('B013 | Marked face',(0,0,level),o)
    f.rotation_euler.x=0 if sign==1 else pi
    plate(f,'Brass face',(0,0,.0008),1.67,.142,BRASS,.068,.002)
    for y,t in [(.061,GOLD),(-.061,'#B5752C')]:
        box('Brass edge',(0,y,.0023),(1.568,.009,.001),m(t),parent=f)
    # Sixteen subdivisions. Dark enamel inlay marks the quarter points.
    for j in range(-7,8):
        d=.049 if j%2==0 else .028
        if not j%4:
            box('Quarter',(j*.1,0,.0035),(.012,.11,.0015),m(DEEP),parent=f)
            pin(f,(j*.1,0,.005),.016,TEAL,.002)
        else:
            for side in [1,-1]:
                box('Mark',(j*.1,side*(.055-d/2),.0035),(.008,d,.0015),m(DEEP),parent=f)
    return f

def leaf(parent,side):
    o=empty('B013 | First span' if side<0 else 'B013 | Second span',(0,0,0),parent)
    a=empty('Engraved brass',(side*.8,0,-.019),o)
    plate(a,'Cast body',(0,0,0),1.676,.159,DARK,.079,.021)
    face(a,1,.0105)
    if side>0:face(a,-1,-.0105)
    for z in ([1,-1] if side>0 else [1]):
        pin(a,(side*.8,0,z*.014),.029,DEEP,.002)
        pin(a,(side*.8,0,z*.016),.019,GOLD,.002)
    return o

def turn(fold,*poses):
    for f,a in poses:
        key(fold,'rotation_euler',f,(0,a,0))

def build(parent):
    a=empty('B013 | Folding rule',(PIVOT,HEIGHT,.037),parent)
    on(a,598,22)
    left=leaf(a,-1)
    relief=empty('B013 | Relief plane',(0,0,0),a)
    right=leaf(relief,1)
    # Shallow relief keeps the moving shadow clear of the two numerals.
    for f,v in [(629,1),(634,.185),(652,.185),(657,1)]:
        key(relief,'scale',f,(1,1,v))
    turn(right,(629,-pi),(657,0))
    pin(a,(0,0,.002),.055,DARK,.075)
    pin(a,(0,0,.041),.051,GOLD,.005)
    pin(a,(0,0,.045),.036,TEAL,.005)
    pin(a,(0,0,.048),.016,GOLD,.002)
    # The word hangs from the common pivot, independent of the assignments.
    link=empty('B013 | Keeper',(0,-.06,-.023),a)
    box('Brass tie',(0,-.068,0),(.072,.137,.012),m(DARK),parent=link)
    box('Polished tie',(0,-.068,.008),(.045,.137,.005),m(GOLD),parent=link)
    sweep(link,644,8,1)
    token=empty('B013 | Twice',(0,-.294,-.022),a)
    plate(token,'Brass case',(0,0,0),.923,.289,DARK,.087,.022)
    plate(token,'Polished rim',(0,0,.013),.907,.277,GOLD,.082,.007)
    plate(token,'Enamel',(0,0,.020),.885,.255,INK,.072,.009)
    typ(token,'twice',(0,.011,.028),.130,PAPER,'book',.622)
    for x in [-.377,.377]:
        pin(token,(x,0,.027),.014,HONEY,.003)
    scl(token,(642,0),(655,1.108),(664,1))
    for f in [746,903,1064,1168]:
        tap(token, f-9,19,1.108)
    # Sweep each matching interval in the same direction, then refold the rule.
    for side,start in [(-1,1263),(1,1309)]:
        scan=empty('B015 | Specular',(0,0,0),a)
        for x,w,col in [(-.043,.005,GOLD),(0,.014,'#FFF9D4'),(.038,.004,PAPER)]:
            rod(scan,'Polished streak',(x-.024,-.063,0),(x+.024,.063,0),w,col)
        base=.8*side
        loc(scan,(start,(base-.73,0,.008)),(start+40,(base+.73,0,.008)))
        on(scan,start,6)
        off(scan,start+34,6)
    off(token,1415,12)
    off(link,1423,6)
    turn(right,(1428,0),(1460,-pi))
    for f,v in [(1428,1),(1433,.185),(1455,.185),(1460,1)]:
        key(relief,'scale',f,(1,1,v))
    off(a,1460,17)
