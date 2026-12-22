"""Section Zero / U01 • pottery atelier. All props are editable Blender geometry."""
import bpy
from math import sin, cos, pi, radians
from random import Random
from mathutils import Vector


def build_decor(h):
    rand = Random(1703)
    room = h.empty('Atelier • room')
    def mat(label,hex): return h.mat("Atelier • "+label, '#'+hex)
    sea = mat('Peacock blue','254C49')
    mid = mat('Deep celadon','35605A')
    reed = mat('Painted moulding','507369')
    ink = mat('Deep shadow','182F30')
    umber = mat('Deep walnut','573322')
    shade = mat('Mortises','311E17')
    wood = mat('Walnut','895332')
    honey = mat('Waxed cherry','AF7546')
    edge = mat('Linen and oak','C58A52')
    brass = mat('Old brass','DBA957')
    paper = mat('Vellum','F4E0B2')
    ivory = mat('Oat glaze','E6C18E')
    spruce = mat('Jade glaze','54877B')
    pale = mat('Mint glaze','A1C5AF')
    brick = mat('Burnt ochre','BC6440')
    plum = mat('Sienna','A64A2C')
    slate = mat('Lake glaze','325C5D')
    fir = mat('Green shadow','234D36')
    leaf = mat('Meadow','62904F')
    lime = mat('Sunward','AEC25F')
    gold = mat('Marigold','E9A337')
    pickle = mat('Underleaf','437849')
    def box(name,xyz,dim,m,r=0,rot=(0,0,0)):
        return h.box(name,xyz,dim,m,r,parent=room,rot=rot)
    def cyl(name,xyz,r,length,m,turn=(0,0,0),bevel=0):
        return h.cyl(name,xyz,r,length,m,parent=room,rot=turn,bevel=bevel)
    def mesh(name,verts,faces,mats,indices=None,smooth=False):
        d=bpy.data.meshes.new(name)
        d.from_pydata(verts,[],faces)
        for m in mats:d.materials.append(m)
        if indices is not None:d.polygons.foreach_set('material_index',indices)
        if smooth:
            for p in d.polygons:p.use_smooth=True
        d.update()
        o=bpy.data.objects.new(name,d)
        room.users_collection[0].objects.link(o)
        o.parent=room
        return o
    def revolve(name,xyz,profile,mats,steps=20):
        verts=[]; faces=[]; ids=[]
        for j,(r,z,mm) in enumerate(profile):
            for k in range(steps):
                a=2*pi*k/steps
                verts.append((r*cos(a),r*sin(a),z))
                if j:
                    b=(j-1)*steps+k
                    n=(j-1)*steps+(k+1)%steps
                    faces.append((b,n,n+steps,b+steps))
                    ids.append(mm)
        obj=mesh(name,verts,faces,mats,ids,True);obj.location=xyz
        return obj
    def jar(x,y,z,size,glaze,style=0):
        # Profiles run from the feet to the underside of the lid.
        p=[(.26,0,2),(.29,.028,2),(.29,.065,2),(.34,.11,1),(.37,.24,0),(.39,.45,0),(.374,.60,0),(.34,.68,0),(.26,.728,0),(.236,.755,0),(.253,.77,1),(.253,.81,1),(.215,.82,0),(.19,.785,3),(.168,.58,3),(0,.56,3)]
        if style==1:
            p=[(.20,0,2),(.24,.04,2),(.26,.1,1),(.285,.2,0),(.33,.54,0),(.305,.69,0),(.22,.80,0),(.128,.885,0),(.13,.965,0),(.162,.98,1),(.162,1.02,1),(.12,1.025,0),(.108,.99,3),(.086,.86,3),(0,.8,3)]
        if style==2:
            p=[(.28,0,2),(.29,.03,2),(.31,.075,1),(.355,.58,0),(.365,.62,1),(.375,.656,1),(.33,.67,0),(.305,.64,3),(.282,.28,3),(0,.24,3)]
        if style==3:
            p=[(.22,0,2),(.23,.03,2),(.24,.065,1),(.33,.097,0),(.46,.22,0),(.51,.36,0),(.52,.385,1),(.48,.395,1),(.46,.365,2),(.40,.25,2),(.26,.16,2),(.1,.143,2),(0,.145,2)]
        def shape(name,prof,palette):
            return revolve(name,(x,y,z),[(r*size,h*size,m) for r,h,m in prof],palette)
        ob=shape('Wheel-thrown pottery',p,[glaze,ivory,wood if style!=3 else glaze,shade])
        if style==0:
            lid=[(0,.816,0),(.27,.816,1),(.268,.84,1),(.245,.86,0),(.186,.88,0),(.06,.91,0),(.048,.934,1),(.065,.96,1),(.06,.99,1),(0,1,1)]
            shape('Porcelain lid',lid,[glaze,brass])
        return ob
    def rod(name,p,q,r,m,r2=None):
        v=Vector(q)-Vector(p)
        o=revolve(name,p,[(.001,0,0),(r,0,0),(r if r2 is None else r2,v.length,0),(.001,v.length,0)],[m],8)
        o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
        return o
    def paint(x,y,z,s):
        jar(x,y,z,s,ivory,2)
        a=Vector((x,y,z+s*.4))
        for i in range(9):
            phi=i*2.395
            b=Vector((x+s*rand.uniform(.2,.58)*cos(phi),y+s*.47*sin(phi),z+s*rand.uniform(1.26,1.79)))
            d=(b-a).normalized()*s
            rod('Brush • handle',a,b,.035*s,[wood,plum,slate,honey][i%4])
            rod('Brush • ferrule',b,b+.19*d,.047*s,brass)
            rod('Brush • bristles',b+.19*d,b+d*rand.uniform(.34,.56),.063*s,umber,.012*s)
    def plant(x,y,z,s,glaze):
        jar(x,y,z,s,glaze,2)
        for i in range(19):
            a=i*2.395
            length=s*rand.uniform(.50,.96)
            spread=.35+.69*i/19
            d=Vector((cos(a),sin(a),0))
            perp=Vector((-sin(a),cos(a),0))
            up=Vector((0,0,1))
            verts=[]; faces=[]
            for j in range(9):
                t=j/8
                r=length*spread*t
                center=d*r+up*(length*(1.68*t-.36*t*t-spread**2*t*t*.98))
                w=(sin(pi*t)**.82)*.205*length
                verts.extend([tuple(center+perp*w),tuple(center+up*w*.44),tuple(center-perp*w)])
                if j:
                    k=3*j
                    faces.extend([(k-3,k-2,k+1,k),(k-2,k-1,k+2,k+1)])
            obj=mesh('Leaf',verts,faces,[rand.choice([leaf,lime,pickle,leaf]) if i%3!=0 else fir])
            obj.location=(x,y,z+.57*s)
    # Dovetailed studio floor, tall painted backboard, repeated cabinet bays.
    for i in range(20):
        box('Oiled floorboard',(-8.835+i*.93,.5,-3.05),(.926,16,.2),[wood,umber,honey,wood][i%4],.008)
    box('Painted wall',(0,6.16,1.3),(20,.27,9.6),mid)
    for x in [-8.18,8.18]:
        wall=box('Side wall',(x,.5,1.4),(.18,11.9,9.5),sea)
        wall.visible_shadow=False
        for y in [2.4,4.8]:
            box('Wall trim',(x*.983,y,.58),(.10,.14,6.72),mid,.012).visible_shadow=False
        for z in [-.14,-.3]:
            box('Wall batten',(x*.978,.72,z),(.16,11.56,.115),mid,.012).visible_shadow=False
    box('Skirting',(0,5.94,-2.4),(18,.17,1.1),umber,.023)
    # Mushroom-toned storefront window, a garden beyond the mullions.
    def glow(name,color):
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*color,1);m.use_nodes=True;m.cycles.emission_sampling='NONE'
        nodes=m.node_tree.nodes;nodes.clear()
        e=nodes.new("ShaderNodeEmission");e.inputs[0].default_value=(*color,1)
        output=nodes.new("ShaderNodeOutputMaterial");output.location=(190,0)
        m.node_tree.links.new(e.outputs[0],output.inputs[0])
        return m
    sun=glow('Daybreak · sky',(1.16,1.03,.74))
    n=sun.node_tree.nodes;links=sun.node_tree.links.new
    cr=n.new('ShaderNodeValToRGB');cr.location=(-330,0);cr.color_ramp.elements[0].color=(1.08,.91,.49,1);cr.color_ramp.elements[1].color=(.39,.69,.7,1)
    cr.color_ramp.elements.new(.36).color=(1.17,1.036,.77,1)
    sep=n.new('ShaderNodeSeparateXYZ');sep.location=(-550,0)
    tex=n.new('ShaderNodeTexCoord');tex.location=(-770,0)
    links(tex.outputs['Generated'],sep.inputs[0]);links(sep.outputs['Z'],cr.inputs[0]);links(cr.outputs[0],n['Emission'].inputs[0])
    glint=glow('Daybreak · edge',(.94,.71,.42))
    canopy=glow('Daybreak · foliage',(.70,.75,.37))
    grove=glow('Daybreak · leaves',(.38,.54,.25))
    mist=glow('Daybreak · haze',(.93,.89,.52))
    wx=-5.91
    box('Garden light',(wx,5.94,2.06),(4.25,.06,4.28),sun)
    for i,(x,hi,r) in enumerate([(-7.55,2.15,.45),(-6.3,1.12,.43),(-4.05,1.76,.42)]):
        for j in range(27):
            v=rand.random()
            px=min(-3.91,max(-7.91,x+rand.uniform(-.82,.82)))
            pz=hi*v+rand.uniform(-.15,.2)
            w=r*rand.uniform(.25,1.)
            if px+w>-3.85:w=-3.85-px
            if px-w<-8.0:w=px+8.0
            if pz-w<0: pz=w
            m=rand.choice([mist,canopy,grove if j%4==0 else mist])
            # Low-poly planar masses of light among the garden leaves.
            verts=[(w*cos(k*pi/10),0,w*.86*sin(k*pi/10)) for k in range(20)]
            o=mesh('Garden · sunlit canopy',verts,[list(range(20))],[m])
            o.location=(px,5.85-.0035*j,pz)
    for x in [-8.04,-3.78]:
        box('Window casing',(x,5.69,2.08),(.21,.44,4.6),wood,.026)
        box('Window bevel',(x,5.445,2.08),(.26,.06,4.6),honey,.015)
    for x in [-7.28,-6.50,-5.69,-4.83]:
        box('Sash',(x,5.63,2.14),(.072,.20,4.4),honey,.015)
        box('Sash glint',(x+.037,5.54,2.14),(.016,.02,4.4),glint)
    for z in [.03,1.62,3.2]:
        box('Sash',(wx,5.62,z),(4.2,.25,.099),wood,.015)
        box('Sash glint',(wx,5.515,z+.048),(4.2,.02,.013),glint)
    box('Window stool',(wx,5.24,.05),(4.6,1.37,.165),honey,.048)
    box('Window apron',(wx,5.54,-.15),(4.4,.37,.3),wood,.026)
    plant(-6.85,5.02,.134,1.20,brick)
    jar(-5.57,5.0,.134,.85,spruce,1)
    jar(-4.99,4.97,.134,.62,ivory)
    jar(-4.32,5.05,.134,.76,slate,1)
    # Painted panels behind the title. Kept intentionally low-contrast.
    box('Recess',(0,5.92,1.55),(7.37,.22,5.57),sea)
    for x in [-3.45,-2.95,2.95,3.45]:
        box('Vertical stile',(x,5.745,1.27),(.105,.164,6.4),mid,.026)
    for z in [-.08,2.79]:
        box('Panel rail',(0,5.715,z),(6.8,.163,.124),mid,.025)
    for z in [-.18,2.885]:
        box('Panel bead',(0,5.72,z),(6.9,.13,.026),reed,.016)
    # A warm shelf gives enough space for the title. Top is exactly z=.550.
    box('Back bench | shadow',(0,4.70,.285),(4.63,1.31,.42),umber,.052)
    box('Back bench | maple',(0,4.65,.45),(4.85,1.48,.2),honey,.054)
    box('Back bench | edge',(0,3.915,.436),(4.74,.045,.032),edge,.011)
    for x in [-2.16,2.16]:
        for y in [4.1,5.18]:
            box('Bench leg',(x,y,-1.39),(.241,.23,3.08),wood,.027)
    box('Bench stretcher',(0,4.16,-1.75),(4.43,.16,.22),umber,.035)
    for i in range(3):
        x=(i-1)*1.476
        box('Bench drawer',(x,4.02,.12),(1.413,.135,.38),wood,.031)
        box('Drawer face',(x,3.947,.12),(1.275,.075,.266),honey,.017)
        box('Recessed grip',(x,3.90,.16),(.41,.08,.096),umber,.026)
    # A shallow wall library at right with the glaze samples and pigment drawers.
    box('Cupboard interior',(5.89,5.84,1.54),(4.94,.19,5.5),shade)
    for x in [3.41,5.95,8.09]:
        box('Bookcase side',(x,5.42,1.27),(.16,1.03,6.22),wood,.025)
        box('Bookcase nosing',(x,4.9,1.27),(.167,.085,6.22),honey,.018)
    for z in [-.19,1.07,2.46,3.77]:
        box('Walnut shelf',(5.76,5.43,z-.068),(4.83,1.095,.13),wood,.018)
        box('Shelf lip',(5.76,4.885,z-.062),(4.85,.058,.132),honey,.013)
    for i,(x,z,g,s,kind) in enumerate([
        (3.93,1.07,pale,1.08,0),(4.84,1.07,slate,1.2,1),(5.52,1.07,brick,.72,0),
        (6.58,1.07,spruce,1.08,0),(7.51,1.07,ivory,1.03,0),
        (4.04,2.46,slate,1.26,0),(5.13,2.46,ivory,1.01,1),
        (6.48,2.46,brick,.95,1),(7.35,2.46,pale,1.14,0),
        (6.58,-.19,ivory,.98,3),(7.55,-.19,plum,.86,0)]):
        jar(x,5.26,z,s,g,kind)
    for j in range(2): jar(6.58,5.26,-.04+j*.13,.98,ivory,3)
    for j in range(4):
        box('Sketchbook',(5.28,5.25,-.09+j*.19),(.96,.76,.166),[brick,ivory,spruce,wood][j],.028,(0,0,rand.uniform(-.085,.085)))
    for j in range(5):
        x=3.76+j*.203
        height=[1.0,.84,.94,.86,.82][j]
        box('Field guide',(x,5.27,-.19+height/2),(.193,.66,height),[spruce,plum,slate,honey,ivory][j],.022)
        for offset in [.08,.13,height-.08]:
            box('Raised band',(x,4.936,-.19+offset),(.165,.018,.019),brass,.004)
    box('Materials cabinet',(5.79,5.23,-1.66),(4.87,1.43,2.69),umber,.038)
    for i in range(5):
        for j in range(3):
            x=3.927+i*.935;z=-.66-j*.58
            box('Storage drawer',(x,4.474,z),(.88,.139,.52),[wood,wood,honey][(i+j)%3],.021)
            cyl('Drawer knob',(x,4.35,z),.068,.117,brass,(pi/2,0,0),.018)
    # Foreground studio stools and tools.
    def stool(x,y,top,r):
        cyl('Stool seat',(x,y,top-.079),r,.16,honey,bevel=.044)
        cyl('Stool rim',(x,y,top-.182),r*.89,.077,umber,bevel=.016)
        for i in range(4):
            t=i*pi/2+.45;d=Vector((cos(t)*r,sin(t)*r,0))
            rod('Turned legs',Vector((x,y,-3))+1.014*d,Vector((x,y,top-.17))+.62*d,.086,wood,.11)
    stool(-3.19,4.58,-.37,.63)
    paint(-3.205,4.54,-.37,.87)
    stool(-6.91,2.37,-.62,.81)
    stool(6.63,2.33,-.39,.93)
    plant(6.67,2.36,-.39,1.36,slate)
    jar(-7.39,1.35,-2.927,2.17,ivory,0)
    jar(-6.67,.44,-2.927,1.58,slate,1)
    jar(7.19,1.02,-2.927,1.67,plum,0)
    # A little ivy trail softens the top corner of the window.
    for stem in range(3):
        x0=-7.82+stem*.51
        pts=[(x0+.16*sin(i*.76+stem),5.36,3.9-i*.15) for i in range(13-3*stem)]
        h.curve('Ivy runners',pts,.017,pickle,parent=room,smooth=True)
        for i,(x,y,z) in enumerate(pts[2:]):
            d=1 if i%2==0 else -1
            a=rand.uniform(.14,.23)
            geo=[(0,0,0),(.49*a*d,.028,.32*a),(1.22*a*d,.045,.08*a),(1.55*a*d,-.02,-.83*a),
                 (.92*a*d,.03,-.88*a),(.32*a*d,.03,-.78*a),(.69*a*d,-.061,-.29*a)]
            ob=mesh('Hanging ivy',geo,[(k,(k+1)%6,6) for k in range(6)],[leaf,lime,pickle],[1,1,0,2,2,0])
            ob.location=(x,y-.03*stem,z);ob.rotation_euler.y=rand.uniform(-.42,.49)
    # Inlaid saucers, decorated slip bands and a brass strip beneath the window.
    for x,y,z,r in [(-6.85,5.02,.141,.44),(6.67,2.36,-.384,.52),(-3.205,4.54,-.366,.36)]:
        cyl('Foot ring',(x,y,z),r,.049,umber,bevel=.012)
        cyl('Glazed lip',(x,y,z+.03),r*.98,.019,ivory,bevel=.007)
    for x,z,r,s in [(-6.85,.57,.41,1.),(6.67,.122,.47,1.),(-3.205,-.06,.293,1.)]:
        y=5.02 if x<-5 else (2.36 if x>0 else 4.54)
        for off in [0,.048]:cyl('Slipware band',(x,y,z+off),r,.024,ivory)
    box('Sill bead',(wx,4.565,.051),(4.53,.023,.032),edge,.009)
    # Backs of the stools against the frame edges.
    for x,y,z,r in [(-6.91,2.37,-.62,.81),(6.63,2.33,-.39,.93)]:
        cyl('Seat detail',(x,y,z+.003),r*.93,.024,wood,bevel=.006)
        cyl('Seat insert',(x,y,z+.015),r*.9,.014,honey,bevel=.004)
    return room
