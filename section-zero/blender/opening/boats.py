"""The workshop's 13 ceramic teaching miniatures. Local bow +X, deck +Z.

Each watercraft is a single mesh, with distinct clay, enamel and metallic
trim slots. One local unit from stern to bow. No linked or downloaded art.
"""
from math import sin, cos, pi
from mathutils import Vector
import bpy, studio
INK='#152D44'; GLASS='#20556A'; WATER='#268A87'; SEA='#107377'; RUST='#CC5133'
RED='#A5342E'; GOLD='#E6A74D'; LINEN='#FFF0C4'; WHITE='#FFF9E6'; OAK='#7D3823'
DARK='#4A2830'; SKY='#78BFBB'; BUTTER='#F7CD6A'; TAN='#CC8142'
KINDS='canoe yacht galleon runabout kayak hovercraft houseboat speedboat cutter coracle longship trireme carrack'.split()

def glaze(c):
    name='Fleet • '+c
    return bpy.data.materials.get(name) or studio.mat(name,c)

def make(kind,parent=None):
    k=kind.strip().lower()
    if k not in KINDS: raise ValueError('Unknown vessel '+k)
    v=[]; faces=[]; slot=[]; colors=[]
    def verts(points):
        n=len(v)
        v.extend(points)
        return list(range(n,len(v)))
    def face(ids,c):
        if c not in colors: colors.append(c)
        faces.append(ids);slot.append(colors.index(c))
    def band(a,b,c):
        for i in range(len(a)):face([a[i-1],a[i],b[i],b[i-1]],c)
    def prism(rings,c):
        loops=[verts(p) for p in rings]
        face(loops[0][::-1],c)
        for a,b in zip(loops,loops[1:]):band(a,b,c)
        face(loops[-1],c)
    def side(coords,w,c,y=0):
        # x,z polygon in counterclockwise order when seen from front.
        prism([[(x,s,z) for x,z in coords] for s in (y+w/2,y-w/2)],c)
    def block(x,z,l,w,h,c,y=0):
        a,b=x-l/2,x+l/2
        side([(a,z),(b,z),(b,z+h),(a,z+h)],w,c,y)
    def oval(x,z,l,w,h,c,y=0,n=12):
        prism([[(x+l*cos(i*pi*2/n)/2,y+w*sin(i*pi*2/n)/2,s) for i in range(n)] for s in (z,z+h)],c)
    def rod(a,b,w,c,n=6):
        d=(Vector(b)-Vector(a)).normalized()
        e=d.orthogonal().normalized()*(w*.5)
        g=d.cross(e)
        prism([[Vector(p)+e*cos(i*pi*2/n)+g*sin(i*pi*2/n) for i in range(n)] for p in (a,b)],c)
    def dots(xs,z,r,y,c=INK,n=8):
        for x in xs:
            side([(x+r*cos(i*2*pi/n),z+r*sin(i*2*pi/n)) for i in range(n)],y*2,c)
    def hull(bottom,rim,z=.163,w=.16,ends=.0,shape='motor',deck=LINEN,well=False):
        # Rings scale toward the keel. At the bow and stern a swept sheer
        # lifts the upper rim. Inside, a second profile forms the open well.
        path={
            'motor':[(-.5,.74),(-.39,.94),(-.19,1),(.10,.94),(.29,.72),(.45,.31),(.50,.035)],
            'narrow':[(-.50,.015),(-.39,.42),(-.23,.83),(0,1),(.23,.83),(.39,.42),(.5,.015)],
            'broad':[(-.5,.89),(-.41,.99),(-.12,1),(.19,1),(.37,.93),(.50,.36)],
            'round':[(-.5,.12),(-.47,.44),(-.35,.77),(-.20,.94),(0,1),(.20,.94),(.35,.77),(.47,.44),(.5,.12)],
        }[shape]
        outline=[(x,-a) for x,a in path]+list(reversed(path))
        prev=None
        for h,dx,dy,c in ([(0,.77,.44,bottom),(.48,.91,.88,bottom),(.64,.94,.95,rim),
                          (.90,.99,1,bottom),(1,1,1,rim)]+
                          ([(1,.84,.79,rim),(.61,.76,.55,deck)] if well else [])):
            now=verts([(x*dx,y*dy*w,h*(z+ends*(x*2)**4)) for x,y in outline])
            if prev:band(prev,now,c)
            else:face(now[::-1],bottom)
            prev=now
        center=verts([(0,0,z*(.61 if well else 1))])[0]
        for i,b in enumerate(prev):face([center,prev[i-1],b],deck)
    def flag(x,z,c=RUST):
        side([(x-.145,z-.033),(x+.003,z-.068),(x+.003,z)],.011,c)
    def square(x,z,w,h,c,mark=False):
        # Curved canvas, slightly yawed to let the broad face read overhead.
        before=None
        for j in range(5):
            t=j/4
            now=verts([(x+i*w*(.53-.15*t)+.023*sin(pi*t),.065*(1-t)-.061*sin(pi*t)+i*w*.14,z+h*t) for i in (-1,1)])
            if before:face([before[0],before[1],now[1],now[0]],c)
            before=now
        rod((x-w*.44,-.06,z+h),(x+w*.44,.06,z+h),.020,DARK)
        rod((x-w*.53,.065-w*.14,z),(x+w*.53,.065+w*.14,z),.009,OAK)
        if mark:
            # A red lozenge follows the bulge of the forward sail.
            before=None
            for j in range(1,6):
                t=(j-1)/4
                now=verts([(x+i*w+.023*sin(pi*t),.065*(1-t)-.061*sin(pi*t)+i*w*.29-.008,z+h*t) for i in (-(.006+.218*(1-abs(t-.5)*2)),.006+.218*(1-abs(t-.5)*2))])
                if before:face([before[0],before[1],now[1],now[0]],RUST)
                before=now
    if k in ('canoe','kayak','coracle'):
        if k=='canoe':
            hull(RUST,BUTTER,.113,.122,.098,'narrow',OAK,True)
            for x in (-.21,0,.21):block(x,.11,.044,.19,.022,LINEN)
            rod((-.33,-.046,.143),(.17,.072,.143),.019,DARK)
            oval(.225,.132,.15,.058,.021,TAN,.08)
        elif k=='kayak':
            hull(SEA,LINEN,.109,.108,.034,'narrow',GOLD)
            oval(-.044,.11,.32,.179,.023,SEA)
            oval(-.044,.133,.263,.129,.008,INK)
            rod((-.285,-.134,.132),(.285,.134,.164),.019,WHITE)
            for s in (-1,1):oval(.3*s,.137+.017*s,.125,.066,.022,RUST,.14*s)
        else:
            hull(OAK,GOLD,.205,.291,.027,'round',TAN,True)
            block(0,.219,.114,.57,.035,LINEN)
            rod((-.34,.16,.247),(.23,-.15,.247),.024,DARK)
            oval(.28,.234,.21,.092,.03,BUTTER,-.175)
    elif k in ('galleon','carrack','longship','trireme'):
        if k in ('galleon','carrack'):
            hull(OAK if k=='galleon' else SEA,GOLD,.19,.157,.065,'motor',TAN)
            block(-.374,.20,.215,.24,.096,OAK if k=='galleon' else SEA)
            block(-.374,.296,.233,.252,.024,GOLD)
            for x in (-.435,-.372,-.309):block(x,.242,.033,.248,.038,LINEN)
            dots([-.34,-.244,-.148,-.052,.044,.14],.147,.019,.153,DARK)
            rod((.31,0,.165),(.534,0,.33),.025,OAK)
            for j,(x,top) in enumerate([(-.332,.568),(-.052,.704),(.215,.611)]):
                rod((x,0,.169),(x,0,top),.023,DARK)
                flag(x,top,RUST if k=='galleon' else SEA)
                z=.34 if not j else .235
                h=top-z-.093
                if j==1:
                    square(x,z,.264,h*.60,WHITE,k=='galleon')
                    square(x,z+h*.64,.196,h*.36,BUTTER if k=='carrack' else LINEN)
                else:square(x,z,.174 if j==0 else .203,h,LINEN,j==2 and k=='carrack')
            for p,q in [((-.463,0,.311),(-.332,0,.511)),((.21,0,.557),(.5,0,.31)),((-.332,0,.49),(-.05,0,.657)),((-.05,0,.657),(.213,0,.536))]:
                rod(p,q,.009,DARK,4)
            side([(.317,.292),(.47,.319),(.309,.462)],.012,BUTTER if k=='carrack' else WHITE)
        else:
            hull(DARK if k=='longship' else OAK,GOLD,.124,.13,.134,'narrow',TAN,True)
            rod((0,0,.095),(0,0,.617),.025,OAK)
            flag(0,.615,RED)
            for i in range(7):
                side([(-.21+.06*i,.222),(-.15+.06*i,.222),(-.15+.06*i,.524),(-.21+.06*i,.524)],.024,LINEN if i%2==0 else (RED if k=='longship' else SEA))
            rod((-.245,0,.531),(.245,0,.531),.019,DARK)
            for j in range(7):
                x=(j-3)*.081
                dots([x],.103,.037,.133,GOLD if not j%2 else RED)
                if k=='trireme':rod((x,-.1,.14),(x-.084,-.22,.016),.012,GOLD)
            if k=='longship':
                rod((.468,0,.18),(.499,0,.323),.043,OAK)
                rod((.483,0,.32),(.55,0,.338),.052,OAK)
    elif k=='yacht':
        hull(INK,LINEN,.15,.156,.045)
        side([(-.394,.147),(.29,.147),(.19,.239),(-.327,.239)],.25,WHITE)
        side([(-.26,.195),(.26,.195),(.194,.233),(-.252,.233)],.265,GLASS)
        block(-.038,.237,.59,.274,.021,LINEN)
        side([(-.235,.25),(.124,.25),(.028,.332),(-.205,.332)],.181,GLASS)
        block(-.113,.331,.342,.21,.023,WHITE)
        block(-.18,.35,.03,.028,.066,TAN)
        oval(-.164,.404,.084,.046,.027,WHITE)
        dots([-.287,-.184,-.081,.022],.116,.017,.153,BUTTER)
        block(.301,.187,.115,.103,.014,TAN)
        for y in (-.095,.095):
            rod((-.355,y,.165),(-.355,y,.208),.012,TAN)
            rod((-.434,y,.165),(-.434,y,.208),.012,TAN)
            rod((-.355,y,.208),(-.434,y,.208),.012,GOLD)
    elif k in ('runabout','speedboat'):
        fast=k=='speedboat'
        hull(RUST if fast else WATER,WHITE,.111 if fast else .155,.147,.031)
        h=.111 if fast else .155
        oval(-.119,h,.504 if fast else .385,.225,.03,INK)
        for x in ([-.29,-.128] if fast else [-.213]):block(x,h+.026,.055,.199,.056,TAN)
        side([(.035,h+.023),(.123,h+.014),(.032,h+.116),(-.012,h+.116)],.226,GLASS)
        block(.273,h+.014,.275,.052,.017,RUST if fast else SEA)
        if not fast:
            block(-.474,.04,.119,.135,.177,INK)
            block(-.481,.206,.124,.136,.026,RUST)
    elif k=='houseboat':
        hull(SEA,GOLD,.114,.188,0,'broad')
        block(-.031,.114,.872,.372,.027,OAK)
        block(-.079,.14,.625,.305,.215,LINEN)
        # Pitched roof runs along the hull.
        for s in (-1,1):
            a,b=0,.189*s
            prism([[ (x,y,z) for y,z in ((a,.482),(b,.36),(b,.326),(a,.448))][::(-s)] for x in (-.449,.291)],RUST)
        prism([[(x,-.152,.352),(x,.152,.352),(x,0,.456)] for x in (-.39,.231)],LINEN)
        for x in (-.295,.132):
            block(x,.203,.123,.32,.103,GLASS)
            block(x,.203,.012,.329,.106,GOLD)
            block(x,.25,.126,.329,.012,GOLD)
        block(-.082,.14,.117,.331,.174,SEA)
        block(-.082,.232,.073,.337,.064,BUTTER)
        block(-.29,.412,.078,.091,.11,OAK)
        block(-.29,.514,.095,.099,.021,DARK)
        block(.237,.216,.024,.142,.101,GLASS)
        for s in (-1,1):
            rod((.35,s*.156,.141),(.35,s*.156,.235),.016,LINEN)
            rod((.23,s*.156,.226),(.36,s*.156,.226),.015,LINEN)
    elif k=='hovercraft':
        oval(0,0,1,.382,.122,INK,n=20)
        oval(0,.092,.981,.385,.036,WATER,n=20)
        oval(0,.128,.923,.342,.042,GOLD,n=20)
        side([(-.205,.164),(.337,.164),(.196,.302),(-.173,.302)],.288,GLASS)
        block(.006,.297,.445,.277,.03,LINEN)
        block(.075,.171,.023,.299,.13,LINEN)
        for y in (-.1,.1):
            rings=[]
            for x,r in ((-.424,.117),(-.312,.117),(-.312,.085),(-.424,.085),(-.424,.117)):
                cur=verts([(x,y+r*cos(i*pi/7),.282+r*sin(i*pi/7)) for i in range(14)])
                if rings:band(rings[-1],cur,RUST)
                rings.append(cur)
            rod((-.36,y,.2),(-.36,y,.369),.027,DARK)
    elif k=='cutter':
        hull(LINEN,RED,.178,.167,.036)
        for m in (-1,1):
            cross=verts([(.112,.15*m,.088),(.205,.131*m,.088),(.30,.119*m,.171),(.204,.143*m,.171)])
            face(cross if m<0 else cross[::-1],RED)
        block(-.085,.177,.422,.24,.104,WHITE)
        block(-.022,.279,.265,.211,.077,GLASS)
        block(-.022,.351,.298,.245,.027,RED)
        for x in (-.097,.02):block(x,.28,.015,.224,.074,LINEN)
        block(-.25,.28,.084,.122,.123,INK)
        block(-.25,.368,.086,.125,.03,GOLD)
        rod((-.088,0,.364),(-.088,0,.53),.021,INK)
        block(-.088,.478,.176,.042,.022,INK)
        oval(-.088,.526,.074,.052,.036,LINEN)
        dots([-.353,-.26,-.167,-.074,.019],.139,.018,.168,INK)
        block(.297,.181,.067,.111,.069,GLASS)
        rod((.295,0,.235),(.403,0,.268),.014,INK)
    # Normalize each model after the details and rigging have been added.
    lo=min(p[0] for p in v);hi=max(p[0] for p in v);x0=(lo+hi)/2
    verts_final=[((x-x0)/(hi-lo),y/(hi-lo),z/(hi-lo)) for x,y,z in v]
    mats=[glaze(c) for c in colors]
    boat=studio.mesh('Fleet | '+k.title(),verts_final,faces,(0,0,0),mats[0],parent)
    for m in mats[1:]:boat.data.materials.append(m)
    for poly,i in zip(boat.data.polygons,slot):poly.material_index=i
    return boat
