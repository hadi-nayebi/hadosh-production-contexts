"""Native tray placements between the camera turn and the first arrow."""
from motifs import *
import plane
XY={'galleon':(1.30,.633),'yacht':(1.30,-.595),'runabout':(-1.12,-.595)}
WIDTH={'galleon':.774,'yacht':.655,'canoe':.514,'runabout':.566}
FIRST={'canoe':-1.3,'yacht':0.,'galleon':1.3}
def pin_root(p,k,x,y):
    a=empty('B022 | Pin '+k,(x,y,0),p)
    pin(a,(0,0,.029),.051,PALETTE[k],.019)
    pin(a,(0,0,.041),.025,PAPER,.006)
    return a

def ship(p,k,x,y):
    a=empty('B022 | Boat '+k,(x,y,0),p)
    rod(a,'B022 | Stud',(0,0,.042),(0,.068,.159),.006,'#705130')
    pin(a,(0,.068,.151),.022,'#966435',.013)
    o=fleet(a,k,(0,.068,.156),WIDTH[k],angle=0)
    # Set the bow about a quarter turn toward the near rail. The camera
    # can see the end, deck and long side, even on the open motorboat.
    o.rotation_euler.z=-.427
    if k=='galleon':
        for t,x in ((1314,0.),(1385,-.395)):
            key(o,'rotation_euler',t,(x,0,-.427))
    return a

def handoff(parent):
    out={}
    for k,x in FIRST.items():
        a=empty('B021 | Shelf '+k,(x,0,0),parent)
        ship(a,k,0,0)
        pin_root(a,k,0,0)
        out[k]=a
    return out

def build(s):
    p=group('03.03   /   Place the boats')
    scl(p,(194,0),(195,1))
    shelf=handoff(p)
    for i,k in enumerate(['canoe','yacht']):
        off(shelf[k],200+i*6,20)
    off(shelf['galleon'],195,1)
    dots={}
    models={}
    tags={}
    for k in XY:
        x,y=XY[k]
        dots[k]=pin_root(p,k,x,y)
        models[k]=ship(p,k,x,y)
        a=empty('B022 | Label '+k,(x,y,0),p)
        tags[k]=a
        pos={'galleon':(-.715,.09,.157),'yacht':(0,-.447,.091),'runabout':(0,-.447,.091)}[k]
        title=plane.tag(a,k,pos,{'galleon':.611,'yacht':.524,'runabout':.72}[k])
        plane.follow_lens(title)
        if k!='galleon':loc(title,(1314,pos),(1385,(0,-.265,.052)))
        if k=="galleon":rod(a,"Leader | galleon",(-.411,.09,.157),(-.053,.015,.044),.005,PALETTE[k])
        on(a,{'galleon':246,'yacht':679,'runabout':904}[k],15)
        if k=='galleon':
            for o in (dots[k],models[k]):
                on(o,195,1)
        else:
            for o in (dots[k],models[k]):
                on(o,{'yacht':670,'runabout':895}[k],24)
    # The dated paper sign is the same prop that clipped to the old print.
    import revision
    date=revision.date_ticket(p)
    date.animation_data_clear()
    paper=next(c for c in date.children if 'concertina' in c.name)
    paper.animation_data_clear()
    date.rotation_euler.x=pi/3
    scl(date,(350,0),(363,.672),(455,.672),(478,(.55,.605,.605)),(584,(.55,.605,.605)),(608,0))
    scl(paper,(357,(.001,1,1)),(382,1))
    loc(date,(350,(.814,.034,.498)),(362,(.814,.018,.465)),(474,(.814,.018,.465)),(552,(.826,.645,.465)))
    col='#A96A21'
    trace=empty('B022 | Larger boats',(0,0,.017),p)
    rod(trace,'Size inlay',(.081,0,0),(1.30,0,0),.013,col)
    sweep(trace,245,39)
    scl(trace,(244,0))
    off(trace,327,16)
    ring=empty('B022 | Selected position',(1.3,0,.048),p)
    rim(ring,.116,col,weight=.01)
    on(ring,269,18)
    off(ring,334,16)
    for ob in (dots['galleon'],models['galleon'],tags['galleon']):
        loc(ob,(196,(1.30,0.,0.)),(474,(1.30,0.,0.)),(552,(*XY['galleon'],0)))
    for k in [1,-1]:
        branch=empty('B022 | Same width',(1.3,0,.017),p)
        for i in range(8):
            rod(branch,'History column',(0,k*(.045+i*.109),0),(0,k*(.103+i*.109),0),.007,TEAL)
        sweep(branch,356,32,1)
        scl(branch,(355,0))
        off(branch,669,15)
    # Read each half from the size line outward. Tint under the grid ink.
    for side,start,stop,tint in [(1,459,562,'#F1CC94'),(-1,581,648,'#B9DAD0')]:
        q=empty('B023 | Earlier' if side>0 else 'B023 | Recent',(0,0,.001),p)
        plate(q,'B023 | Wash',(0,side*.462,.001),3.20,.908,tint,.032,.001)
        scl(q,(start,(1,.004,1)),(start+31,1))
        scl(q,(start-1,0))
        scl(q,(stop,(1,1,1)),(stop+19,(1,.002,1)))
        scl(q,(stop+20,0))
        arrow=empty('B023 | Read history',(0,.083*side,.023),p)
        rod(arrow,'History cue',(0,0,0),(0,.727*side,0),.014,INK)
        plane.cone(arrow,(0,.718*side,0),(0,side,0),.060,.134,INK)
        sweep(arrow,start+3,21,1)
        scl(arrow,(start,0),(start+3,(1,.004,1)))
        off(arrow,stop-8,11)
    # Let the viewer read "modern" before matching the galleon’s size.
    for obj in (dots['yacht'],models['yacht'],tags['yacht']):
        loc(obj,(670,(.680,-.340,0)),(724,(.680,-.340,0)),(752,(.680,-.595,0)),
            (761,(.680,-.595,0)),(799,(*XY['yacht'],0)))
    column=empty('B024 | Shared size',(1.30,0,.016),p)
    for side in [-1,1]:
        length=abs(XY['galleon' if side==1 else 'yacht'][1])
        for i in range(6):
            rod(column,'B024 | Match',(0,side*(i+.28)*length/6,0),(0,side*(i+.50)*length/6,0),.010,TEAL)
    sweep(column,759,21,1)
    scl(column,(758,0))
    off(column,1239,15)
    plane.focus(p,'galleon',[(759,801)],xy=XY['galleon'])
    plane.focus(p,'yacht',[(790,824)],xy=XY['yacht'])
    # The motorboat reaches the yacht's row before moving to the left.
    for obj in (dots['runabout'],models['runabout'],tags['runabout']):
        loc(obj,(896,(-.813,.029,0)),(966,(-.813,.029,0)),(1010,(-.813,-.595,0)),
            (1042,(-.813,-.595,0)),(1087,(*XY['runabout'],0)))
    tap(models['runabout'],945,25,1.125)
    row=empty('B025 | Same era',(1.30,-.595,.016),p)
    for i in range(24):
        d=2.42/24
        rod(row,'B025 | Match',(-d*(i+.17),0,0),(-d*(i+.71),0,0),.008,TEAL)
    scl(row,(985,(.001,1,1)),(1022,(2.113/2.42,1,1)),(1042,(2.113/2.42,1,1)),(1087,1))
    scl(row,(984,0))
    off(row,1268,14)
    plane.focus(p,'yacht',[(999,1034)],xy=XY['yacht'])
    # The two projections darken on their respective words. All three
    # positions stay unchanged, ready for the center-out vector construction.
    size=empty('B026 | Size alone',(-1.12,0,.019),p)
    rod(size,'Common scale',(0,0,0),(2.42,0,0),.015,'#915312')
    for x in (0.,2.42):
        pin(size,(x,0,.002),.036,'#915312')
        pin(size,(x,0,.009),.020,HONEY)
    sweep(size,1107,33)
    scl(size,(1106,0))
    off(size,1180,18)
    baseline=empty('B026 | Shorter projection',(-1.12,0,.016),p)
    for i in range(6):
        rod(baseline,'Ordinate',(0,-(i+.10)*.099,0),(0,-(i+.65)*.099,0),.007,TEAL)
    sweep(baseline,1116,19,1)
    scl(baseline,(1115,0))
    off(baseline,1184,16)
    for name,delta,fr,axis,tint in [('Size',(0,1.228,0),1228,1,'#885221'),
                                   ('History',(-2.42,0,0),1256,0,TEAL)]:
        pair=empty('B026 | Equal '+name,(1.30,-.595,.016),p)
        d=Vector(delta).normalized()
        rod(pair,'Projection | '+name,d*.061,Vector(delta)-d*.061,.013,tint)
        sweep(pair,fr,21,axis)
        scl(pair,(fr-1,0))
        off(pair,1295,17)
        k='galleon' if axis else 'runabout'
        plane.focus(p,k,[(fr+7,1300)],xy=XY[k])
    plane.focus(p,'yacht',[(1230,1300)],xy=XY['yacht'])
    return {k:(dots[k],tags[k],models[k]) for k in XY}
