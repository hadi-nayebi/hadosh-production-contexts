"""Unit 5, B055. Editable wire portraits of the R4 teaching fleet.

Hull stations and deck arrangements adapted from opening/boats.py. A
bow-left view lets the vessels sail through the frame, right to left. A
local unit represents one pixel at the gallery's design size. X is right,
Y is up, Z faces the viewer. Four material layers per model let a single
stroke class be recolored independently. No external assets required.

paths('canoe') returns pairs of (role, list of 3D points).
build('canoe') creates native editable Blender curves and returns the rig.
"""
from math import pi, cos, sin, radians
from functools import lru_cache

# Alternate silhouettes along the moving strip. Boatness is on the last pass.
NAMES = tuple('cutter canoe longship yacht kayak carrack runabout houseboat '
              'coracle trireme hovercraft speedboat galleon'.split())
PALETTE = {
    'detail':('#398D9D',1.02),
    'line':('#4DC5CE',1.25),
    'rim':('#ADF4F0',1.72),
    'gold':('#FFDB97',1.74),
}
R,L,D,G = 'rim','line','detail','gold'
MOTOR = [(-.5,.74),(-.39,.94),(-.19,1),(.10,.94),(.29,.72),(.45,.31),(.50,0)]
BROAD = [(-.5,.89),(-.41,.99),(-.12,1),(.19,1),(.37,.93),(.50,.36)]
NARROW = [(-.5,0),(-.39,.42),(-.23,.83),(0,1),(.23,.83),(.39,.42),(.5,0)]

class Draft:
    """Local coordinates here use R4's lengths and (along, height, depth)."""
    def __init__(self, pitch=13, yaw=-12):
        self.raw=[]
        self.pitch=radians(pitch)
        self.yaw=radians(yaw)
    def stroke(self,c,*p):
        self.raw.append((c,list(p)))
    def side(self,c,d,*xy):
        self.stroke(c,*[(x,y,d) for x,y in xy])
    def box(self,c,d,a,b,h,t):
        self.side(c,d,(a,h),(a,t),(b,t),(b,h),(a,h))
    def ring(self,c,a,h,d,r,s=None,n=10,plane='side'):
        s = s if s is not None else r
        pts=[]
        for i in range(n):
            q=2*pi*i/n
            u,v=r*cos(q),s*sin(q)
            pts.append({'side':(a+u,h+v,d),'top':(a+u,h,d+v),'stern':(a,h+u,d+v)}[plane])
        self.stroke(c,*pts,pts[0])
    def hull(self,h,w,ends,stations=MOTOR,ribs=True,well=False):
        # Near chine, top rail, stern post, keel and far rail. Omit obscured diagonals.
        def station(x,a):
            u=h+ends*(2*x)**4
            return ((x,u,w*a),(.91*x,.48*u,.88*w*a),(.77*x,0,.44*w*a))
        near,chine,keel = zip(*(station(x,a) for x,a in stations))
        far=[(x,y,-z) for x,y,z in near]
        self.stroke(L if well else D,*far)
        if ribs:
            for i in range(1,len(near)-1):
                self.stroke(D,near[i],chine[i],keel[i])
        self.stroke(L,*chine)
        self.stroke(R,*near,chine[-1],*keel[::-1],chine[0],near[0])
        if stations[0][1]:
            self.stroke(L,near[0],far[0],(keel[0][0],0,-keel[0][2]),keel[0])
        if stations[-1][1]:
            self.stroke(L,near[-1],far[-1])
        if well:
            self.stroke(D,*[(x*.89,y-.016,-w*a*.72) for (x,a),(_,y,z) in zip(stations,near)])
    def flag(self,x,y,w=.127):
        self.side(G,0,(x,y),(x-w*.34,y+.012),(x-w,y-.006),(x-w*.79,y-.033),
                  (x-w,y-.06),(x-w*.31,y-.04),(x,y-.048))
    def sail(self,x,y,w,h,bend=.035,shroud=0):
        def pos(q,t):
            s=sin(pi*t)
            return (x+w*q*(1-.16*t)+bend*s, y+h*t+.012*(1-4*q*q)-.02*q,
                    .044+.043*s+q*.06)
        def edge(q):
            return [pos(q,t/5) for t in range(6)]
        self.stroke(R,*edge(-.5),pos(0,1),*edge(.5)[::-1],pos(0,0),pos(-.5,0))
        self.stroke(L,pos(-.57,1),pos(.57,1))
        if shroud:
            for j in range(1,shroud):
                self.stroke(L if j%2 else D,*edge(j/shroud-.5))
        else:
            self.stroke(D,*edge(0))
    def finish(self,width=148,height=79):
        sa,ca=sin(self.yaw),cos(self.yaw)
        sb,cb=sin(self.pitch),cos(self.pitch)
        def rotate(x,h,z):
            d = sa*x+ca*z
            return -ca*x+sa*z,cb*h-sb*d,sb*h+cb*d
        shapes=[(role,[rotate(*p) for p in pts]) for role,pts in self.raw]
        ax=list(zip(*(q for _,pts in shapes for q in pts)))
        mid=[(max(v)+min(v))/2 for v in ax]
        scale=min(width/(max(ax[0])-min(ax[0])),height/(max(ax[1])-min(ax[1])))
        def fit(p):
            return tuple((a-b)*scale for a,b in zip(p,mid))
        return [(role,[fit(p) for p in pts]) for role,pts in shapes]

def paddleboat(kind):
    if kind=='canoe':
        b=Draft(29,-14)
        b.hull(.113,.142,.098,NARROW,well=True)
        for a in (-.21,0,.21):
            h=.113+.098*(2*a)**4
            w=.142*(1-.72*abs(a))
            b.stroke(L,(a-.024,h,w),(a-.024,h,-w),(a+.024,h,-w),(a+.024,h,w))
        b.stroke(G,(-.338,.161,.072),(.153,.161,-.092),(.196,.161,-.152),
                 (.316,.161,-.192),(.325,.161,-.124),(.205,.161,-.082),(.153,.161,-.092))
    elif kind=='kayak':
        b=Draft(33,-11)
        b.hull(.109,.108,.034,NARROW)
        b.ring(L,-.044,.12,0,.185,.09,20,'top')
        b.ring(R,-.044,.144,0,.157,.073,16,'top')
        b.stroke(L,(-.135,.139,-.075),(-.135,.177,-.052),(-.135,.177,.052),(-.135,.139,.075))
        for k in (-1,1):
            b.stroke(L,(.228*k,.119,-.072),(.327*k,.124,0),(.228*k,.119,.072))
            b.stroke(G,(.266*k,.161,.126*k),(.323*k,.161,.121*k),(.396*k,.161,.158*k),
                     (.366*k,.161,.204*k),(.306*k,.161,.176*k),(.266*k,.161,.126*k))
        b.stroke(G,(-.266,.161,-.126),(.266,.161,.126))
    else:
        b=Draft(34,-9)
        def oval(t,layer):
            u=.5*cos(t)
            return (u*[1,.9,.66][layer],(.226+.025*cos(2*t))*[1,.42,0][layer],
                    .306*sin(t)*[1,.87,.56][layer])
        for s,c in enumerate([R,L,R]):
            b.stroke(c,*[oval(i*pi/16,s) for i in range(33 if not s else 17)])
        for k in range(0,17,2):
            b.stroke(L if k in (0,16) else D,*[oval(k*pi/16,s) for s in range(3)])
        b.ring(L,0,.213,0,.447,.259,32,'top')
        b.stroke(R,(-.055,.208,.304),(-.055,.216,-.304),(.055,.216,-.304),(.055,.208,.304))
        b.stroke(G,(-.375,.281,-.18),(.184,.281,.084),(.251,.281,.066),
                 (.392,.281,.141),(.343,.281,.218),(.21,.281,.158),(.184,.281,.084))
    return b.finish(119 if kind=='coracle' else 148)

def oared(kind):
    b=Draft(10,-11)
    b.hull(.124,.13,.134,NARROW,ribs=False)
    b.stroke(R,(0,.132,0),(0,.22,0))
    b.stroke(R,(0,.53,0),(0,.629,0))
    b.flag(0,.63)
    b.sail(0,.217,.431,.313,.033,7 if kind=='longship' else 3)
    b.stroke(G,(-.252,.543,0),(.252,.543,0))
    b.stroke(D,(-.457,.224,0),(-.237,.54,0))
    b.stroke(D,(.457,.224,0),(.237,.54,0))
    if kind=='longship':
        b.side(G,0,(.446,.198),(.477,.325),(.466,.374),(.514,.343),
               (.57,.341),(.556,.301),(.508,.305),(.49,.234))
        b.side(R,0,(-.466,.218),(-.535,.304),(-.524,.35),(-.475,.369),(-.448,.338),(-.476,.313),(-.492,.33))
    else:
        b.side(R,0,(-.394,.15),(-.484,.302),(-.425,.358),(-.343,.368),(-.391,.333))
        b.side(G,0,(.392,.045),(.556,.062),(.423,.107))
        b.side(G,.086,(.376,.149),(.411,.177),(.46,.177),(.42,.147),(.376,.149))
        b.side(L,.119,(-.325,.182),(.31,.182))
    for i in range(-3,4):
        x=.083*i
        b.ring(G if kind=='longship' else L,x,.111,.136,.027 if kind=='longship' else .021)
        if kind=='trireme':
            b.stroke(G,(x,.133,.151),(x-.092,.002,.282),(x-.119,-.011,.311))
    return b.finish()

def square_rigger(kind):
    b=Draft(8,-9)
    if kind=='galleon':
        stations=[(-.50,.54,.079),(-.452,.84,.053),(-.31,.97,.022),(-.16,1,.003),
                  (.03,.99,0),(.19,.91,.014),(.34,.72,.051),(.434,.42,.094),(.482,.052,.129)]
        sheer=[(x,.235+h,.15*a) for x,a,h in stations]
        b.stroke(L,*[(x*.898,.071+h*.46,.134*a) for x,a,h in stations])
        bottom=[(x*.68,h*.26,.073*a) for x,a,h in stations]
        for i in (2,4,6):
            x,a,h=stations[i]
            b.stroke(D,(x,.085+h*.46,.134*a),bottom[i])
        b.stroke(R,*sheer,(.416,.123,.04),*bottom[::-1],(-.465,.122,.084),sheer[0])
        b.side(R,.144,(-.485,.298),(-.485,.389),(-.288,.347),(-.242,.247))
        b.side(G,.152,(-.502,.392),(-.273,.349))
        for x in (-.443,-.375,-.307):
            b.side(G,.157,(x,.301-(x+.388)*.25),(x,.337-(x+.388)*.25))
        b.side(R,0,(.305,.263),(.543,.401))
        for x,d,h in [(-.33,.144,.153),(-.235,.149,.141),(-.14,.15,.134),
                      (-.045,.149,.132),(.05,.147,.132),(.145,.14,.14),(.24,.125,.151)]:
            b.ring(G,x,h,d,.023,n=8)
        b.stroke(D,(-.47,.345,0),(-.324,.539,0),(-.047,.7,0),(.246,.576,0),(.537,.399,0))
        b.sail(-.335,.382,.201,.130,.026)
        b.sail(.247,.326,.19,.201,.025)
        b.sail(-.048,.268,.317,.179,.026)
        b.sail(-.046,.476,.273,.162,.025)
        b.side(L,0,(.353,.498),(.483,.376),(.362,.31),(.353,.498))
        masts=[(-.334,.37,.392,.507,.553),(-.047,.235,.268,.635,.748),(.247,.254,.33,.528,.62)]
        b.flag(-.047,.748);b.flag(.247,.62,.102)
    else:
        b.hull(.19,.157,.065,ribs=False)
        b.side(R,.119,(-.479,.247),(-.479,.32),(-.253,.32),(-.253,.192))
        b.side(G,.126,(-.501,.324),(-.236,.324))
        for x in (-.429,-.365,-.299):
            b.side(G,.122,(x,.255),(x,.282))
        for x in (-.34,-.244,-.148,-.052,.044,.14):
            b.ring(L,x,.122,.149,.019,n=7)
        b.side(R,0,(.31,.205),(.534,.33))
        b.stroke(D,(-.475,.322,0),(-.334,.514,0),(-.052,.669,0),(.216,.547,0),(.532,.329,0))
        b.sail(-.334,.359,.172,.114)
        b.sail(-.055,.235,.268,.203,.035,3)
        b.sail(-.055,.473,.191,.127,.026)
        b.sail(.225,.236,.214,.258)
        b.side(G,.128,(.225,.278),(.286,.368),(.225,.449),(.171,.368),(.225,.278))
        b.side(R,0,(.349,.44),(.494,.312),(.352,.246),(.349,.44))
        masts=[(-.334,.321,.355,.469,.567),(-.055,.19,.235,.594,.718),(.225,.19,.238,.492,.612)]
        for x,_,_,_,h in masts:b.flag(x,h,.108)
    for x,y,t,u,v in masts:
        b.side(L,0,(x,y),(x,t))
        b.side(R,0,(x,u),(x,v))
    return b.finish()
def cruiser():
    b=Draft(10,-14)
    b.hull(.15,.164,.045,ribs=False)
    b.side(R,.124,(-.394,.15),(-.328,.267),(.189,.267),(.299,.15))
    b.side(L,.132,(-.266,.179),(-.249,.232),(.195,.232),(.253,.179),(-.266,.179))
    for x in (-.18,-.081,.019,.119):
        b.side(L,.132,(x,.182),(x,.232))
    b.side(G,.147,(-.369,.268),(.269,.268))
    b.side(R,.082,(-.24,.259),(-.201,.349),(.025,.349),(.126,.259))
    b.side(L,.089,(-.08,.263),(-.109,.342))
    b.side(G,.112,(-.291,.353),(.081,.353))
    b.side(L,0,(-.179,.35),(-.179,.414))
    b.side(R,0,(-.222,.415),(-.127,.415))
    for x in (-.284,-.179,-.073,.033):
        b.ring(G,x,.107,.154,.016,n=8)
    b.side(L,.117,(-.459,.18),(-.459,.225),(-.36,.225),(-.36,.16))
    b.side(L,.07,(.228,.185),(.36,.212),(.413,.184))
    return b.finish()

def motor(kind):
    fast=kind=='speedboat'
    b=Draft(20 if fast else 19,8)
    h=.111 if fast else .157
    b.hull(h,.147 if fast else .199,.031,ribs=False)
    b.ring(L,-.119,h+.017,0,.248 if fast else .199,.106,18,'top')
    # Backrests and a two-pane raked windshield.
    for x in ([-.29,-.128] if fast else [-.229]):
        b.stroke(G,(x,h+.022,-.105),(x,h+.091,-.105),(x,h+.091,.096),
                 (x,h+.022,.096))
        b.stroke(L,(x+.042,h+.03,.092),(x+.042,h+.079,.092),(x,h+.091,.096))
    b.stroke(R,(.144,h+.012,-.114),(.019,h+.127,-.114),(.019,h+.127,.114),
             (.144,h+.012,.114))
    b.stroke(G,(.144,h+.012,.114),(.144,h+.012,-.114))
    b.side(L,.114,(.144,h+.012),(-.053,h+.022),(.019,h+.127))
    b.stroke(L,(.019,h+.127,0),(.144,h+.012,0))
    b.stroke(G,(.168,h+.017,.05),(.425,h+.044,0),(.168,h+.017,-.05))
    if fast:
        b.side(G,.143,(-.277,.084),(.04,.087),(.298,.105))
    else:
        b.box(R,.069,-.541,-.421,.045,.246)
        b.stroke(G,(-.541,.246,.069),(-.541,.246,-.069),(-.421,.246,-.069),(-.421,.246,.069))
        b.side(L,.069,(-.541,.201),(-.421,.201))
        b.side(L,0,(-.514,.046),(-.504,-.023),(-.462,-.023))
        b.side(G,.17,(-.312,.133),(-.006,.133))
    return b.finish()

def house():
    b=Draft(9,-17)
    b.hull(.114,.188,0,BROAD)
    b.side(G,.188,(-.457,.144),(.411,.144))
    b.side(R,.153,(-.395,.144),(-.395,.349),(.234,.349),(.234,.144))
    b.stroke(L,(-.395,.144,.153),(-.395,.144,-.153),(-.395,.349,-.153))
    b.stroke(L,(-.449,.346,-.189),(-.449,.346,.189))
    b.stroke(R,(-.449,.346,-.189),(-.449,.481,0),(.291,.481,0),(.291,.346,.189),
             (-.449,.346,.189),(-.449,.481,0))
    for x in (-.177,.03,.206):
        b.stroke(D,(x,.481,0),(x,.346,.189))
    b.box(G,.164,-.139,-.023,.143,.317)
    b.side(L,.172,(-.116,.262),(-.049,.262))
    for x in (-.295,.132):
        b.box(L,.163,x-.066,x+.066,.199,.295)
        b.side(G,.165,(x,.199),(x,.295))
        b.side(G,.165,(x-.066,.247),(x+.066,.247))
    b.side(R,.04,(-.329,.417),(-.329,.562),(-.248,.562),(-.248,.417))
    b.side(G,.046,(-.347,.563),(-.23,.563))
    b.side(L,.04,(-.329,.417),(-.248,.417))
    b.side(L,.156,(.231,.223),(.361,.223),(.361,.14))
    b.stroke(L,(.361,.223,.156),(.361,.223,-.156),(.361,.14,-.156))
    return b.finish()

def patrol():
    b=Draft(8,-11)
    b.hull(.178,.167,.036,ribs=False)
    b.box(R,.122,-.296,.135,.18,.285)
    b.box(L,.108,-.156,.109,.285,.368)
    for x in (-.093,.031):
        b.side(L,.108,(x,.289),(x,.366))
    b.side(G,.128,(-.19,.37),(.134,.37))
    b.box(L,.063,-.29,-.209,.28,.401)
    b.side(G,.067,(-.29,.369),(-.208,.369))
    b.side(R,0,(-.086,.37),(-.086,.554))
    b.side(L,0,(-.179,.481),(.007,.481))
    b.side(R,0,(-.123,.551),(-.05,.551))
    b.side(D,0,(-.171,.369),(-.086,.489),(.037,.369))
    for x in (-.353,-.26,-.167,-.074,.019):
        b.ring(L,x,.127,.167,.016,n=8)
    b.side(G,.154,(.075,.022),(.226,.168))
    b.side(G,.149,(.142,.021),(.287,.171))
    b.box(L,.058,.242,.337,.183,.251)
    b.side(R,0,(.303,.24),(.431,.286))
    b.side(L,.087,(-.445,.187),(-.445,.234),(-.307,.234))
    return b.finish()

def hover():
    b=Draft(11,-34)
    def station(a,k):
        return ((.5,.487,.453)[k]*cos(a),(.038,.146,.188)[k],(.192,.196,.173)[k]*sin(a))
    for k,c in enumerate((R,L,R)):
        b.stroke(c,*[station(i*pi/16,k) for i in range(17 if k<2 else 33)])
    for i in range(0,17):
        b.stroke(L if i%2==0 else D,*[station(i*pi/16,k) for k in range(3)])
    b.side(R,.144,(-.204,.186),(-.172,.325),(.19,.325),(.337,.186))
    b.stroke(L,(.337,.186,.144),(.337,.186,-.144),(.19,.325,-.144),(.19,.325,.144))
    b.stroke(G,(-.219,.338,.144),(.218,.338,.144),(.218,.338,-.144),
             (-.219,.338,-.144),(-.219,.338,.144))
    for x in (-.067,.069):
        b.side(L,.145,(x,.188),(x,.326))
    for z in (-.111,.111):
        b.ring(G,-.436,.299,z,.124,None,20,'stern')
        b.ring(L,-.336,.299,z,.124,None,20,'stern')
        b.stroke(R,(-.436,.423,z),(-.336,.423,z))
        b.stroke(L,(-.436,.178,z),(-.336,.178,z))
        for i in range(3):
            t=i*2*pi/3
            b.stroke(L,(-.436,.299,z),(-.436,.299+.088*cos(t),z+.088*sin(t)))
    return b.finish()

@lru_cache(None)
def paths(name):
    """3D stroke set in drawing units. Each pair is (role, xyz coordinates)."""
    k=name.lower()
    if k in ('canoe','kayak','coracle'): return paddleboat(k)
    if k in ('longship','trireme'): return oared(k)
    if k in ('carrack','galleon'): return square_rigger(k)
    if k in ('runabout','speedboat'): return motor(k)
    if k=='yacht': return cruiser()
    if k=='houseboat': return house()
    if k=='cutter': return patrol()
    if k=='hovercraft': return hover()
    raise ValueError('Unknown R4 vessel '+name)

def build(name,collection=None,parent=None):
    """Create a transformable Blender rig with one editable spline per stroke."""
    import bpy
    if collection is None: collection=bpy.context.scene.collection
    label='B055 | '+name.title()
    root=bpy.data.objects.new(label,None)
    collection.objects.link(root)
    root.empty_display_size=2
    root.parent=parent
    geometry=paths(name)
    for role,(value,width) in PALETTE.items():
        paths_for_role=[p for r,p in geometry if r==role]
        if not paths_for_role: continue
        mat_name='B055 | Wire '+role
        mat=bpy.data.materials.get(mat_name)
        if mat is None:
            mat=bpy.data.materials.new(mat_name)
            def lin(v):
                x=int(v,16)/255
                return ((x+.055)/1.055)**2.4 if x>.04045 else x/12.92
            rgba=tuple(lin(value[i:i+2]) for i in (1,3,5))+(1.,)
            mat.diffuse_color=rgba
            mat.use_nodes=True
            nd=mat.node_tree.nodes
            nd.clear()
            em=nd.new('ShaderNodeEmission')
            em.inputs['Color'].default_value=rgba
            out=nd.new('ShaderNodeOutputMaterial')
            mat.node_tree.links.new(em.outputs[0],out.inputs[0])
        shape=bpy.data.curves.new(label+' '+role,'CURVE')
        shape.dimensions='3D'
        shape.bevel_depth=width/2
        shape.bevel_resolution=1
        shape.use_fill_caps=True
        shape.materials.append(mat)
        for path in paths_for_role:
            spline=shape.splines.new('POLY')
            spline.use_cyclic_u=(path[0]==path[-1])
            pts=path[:-1] if spline.use_cyclic_u else path
            spline.points.add(len(pts)-1)
            for pt,p in zip(spline.points,pts):pt.co=(*p,1.)
        obj=bpy.data.objects.new(shape.name,shape)
        collection.objects.link(obj)
        obj.parent=root
        obj['B055_role']=role
    return root
