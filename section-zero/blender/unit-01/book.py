"""Unit 1 • The dictionary. All spread, flyleaf and cover animation is native."""
from math import pi, sin, cos, exp
from random import Random
import bpy


def build_book(h):
    root = h.empty('Dictionary | lift or move this root')
    root['prop'] = 'B001 B002 B008 • English dictionary'
    root['cue'] = 'Leaves turn on every word in English. The binding closes before the tray arrives.'
    leather = h.mat('Binding | oxblood', '#94352D', rough=.52)
    band = h.mat('Binding | wine shadows', '#5E2824', rough=.55)
    gold = h.mat('Binding | foil', '#F1C775', rough=.31, metal=.40)
    ribbon = h.mat('Binding | ribbon', '#B33228', rough=.67)
    paper = h.mat('Dictionary | warm paper', '#F8ECD3', rough=.75)
    paper2 = h.mat('Dictionary | ivory paper', '#F0E1C3', rough=.75)
    crease = h.mat('Dictionary | gutter', '#C0A27D', rough=.75)
    endpaper = h.mat('Dictionary | endpaper', '#AE764F', rough=.62)
    edges = [h.mat('Dictionary | page edge %s'%i,c,rough=.66) for i,c in enumerate(['#D9BB8A','#ECD3A4','#BB9367','#E5C499'])]
    ink = h.mat('Dictionary | printed line', '#B4A087', rough=.73)
    ink2 = h.mat('Dictionary | printed entry', '#88725F', rough=.68)
    accent = h.mat('Dictionary | rubric', '#A05741', rough=.65)
    hinge = .354
    parent = h.empty('B008 | closing hinge',(0,0,hinge),parent=root)
    near = h.empty('Dictionary | recto',(0,0,-hinge),parent=parent)
    for t,ang in [(35.22,0),(35.48,.225),(35.91,1.96),(36.27,pi),(36.37,pi-.057),(36.52,pi)]:
        h.key(parent,'rotation_euler',t,(0,-ang,0))
    # A simple indexed surface keeps the folded paper, gilded edges and printed
    # rules together without creating an object for each line of print.
    class Surface:
        def __init__(self):
            self.xyz = []; self.faces = []; self.mats = []; self.ids = []
        def face(self, pts, mat):
            if mat not in self.mats:self.mats.append(mat)
            self.ids.append(self.mats.index(mat))
            self.faces.append(tuple(range(len(self.xyz),len(self.xyz)+len(pts))))
            self.xyz.extend(pts)
        def finish(self,name,par,transform=lambda x,y,z:(x,y,z)):
            mesh=bpy.data.meshes.new(name)
            mesh.from_pydata([transform(*q) for q in self.xyz],[],self.faces)
            for m in self.mats:mesh.materials.append(m)
            for p,i in zip(mesh.polygons,self.ids):p.material_index=i
            mesh.update()
            o=bpy.data.objects.new(name,mesh)
            (root.users_collection[0] if root.users_collection else bpy.context.collection).objects.link(o)
            o.parent=par
            return o
    def zpage(u):
        return .288+.055*sin(.15+pi*u/1.615)-.088*exp(-8*u)
    def stripe(sheet,x0,x1,y0,y1,z,mat,d=1):
        pts=[(d*x0,y0,z),(d*x1,y0,z),(d*x1,y1,z),(d*x0,y1,z)]
        sheet.face(pts[::d],mat)
    def print_page(sheet,d,seed,flying=False):
        rng=Random(seed)
        def stroke(u,b,y,w,pigment,level=.008):
            stripe(sheet,u,b,y,y+w,level,pigment,d)
            if flying:stripe(sheet,u,b,y,y+w,-level,pigment,-1 if d==1 else 1)
        # A light rule, two running heads, two columns. At workshop distance
        # this resolves into the rhythm of a printed page without tiny glyphs.
        for x1,x2 in ((.142,.775),(.775,1.445)):
            stroke(x1,x2,.687,.014,accent)
        stroke(.817,.826,-.793, .026,ink2)
        stroke(.813,.820,-.755,1.38,ink)
        stroke(.164,.431,.75,.037,ink2)
        stroke(1.244,1.426,.75,.037,accent)
        for col in (0,1):
            u0=.16+.67*col
            for row in range(16):
                y=.581-row*.086
                head=row in (0,5,11)
                u=u0
                end=u0+.58-rng.uniform(.14,.31) if row in (4,10,15) else u0+.585-rng.uniform(.0,.07)
                while u < end-.046:
                    ln=min(end-u,rng.uniform(.10,.275) if not flying else rng.uniform(.17,.31))
                    first=head and u==u0
                    stroke(u,u+ln,y,.037 if first else .022,ink2 if first else ink)
                    u+=ln+.031
    def flatten(obj):
        # The two leaf blocks lie flush once clamped between the boards.
        obj.shape_key_add(name='Relaxed spread',from_mix=False)
        key=obj.shape_key_add(name='Pressed together',from_mix=False)
        for p in key.data:
            z0=zpage(abs(p.co.x))
            if p.co.z>z0+.003:
                p.co.z=.3535
            else:
                p.co.z=.103+.249*(p.co.z-.103)/(z0-.103)
        for t,val in [(35.67,0.),(36.25,1.)]:
            key.value=val
            key.keyframe_insert('value',frame=h.frame(t))
    def side(d,par):
        label='Right' if d==1 else 'Left'
        h.box('Dictionary | '+label+' board',(d*.821,0,.047),(1.609,2.034,.092),leather,.033,parent=par)
        h.box('Dictionary | '+label+' endpaper',(d*.799,0,.094),(1.564,1.957,.025),endpaper,.012,parent=par)
        s=Surface()
        for j in range(23):
            u=j*1.55/23
            v=(j+1)*1.55/23
            stripe(s,u,v,-.94,.94,0,crease if j==0 else paper2 if j==1 else paper,d)
        print_page(s,d,42+d)
        flatten(s.finish('Dictionary | '+label+' typeset leaf',par,lambda x,y,z:(x,y,zpage(abs(x))+z)))
        s=Surface()
        # Stack follows the camber. Each signature has a slightly different
        # density, giving the edge a thin horizontal grain.
        for j in range(15):
            u0=j/15; u1=(j+1)/15
            x=1.55
            m=edges[[0,1,3,1,0,1,3,2,0,1,3,1,0,1,3][j]]
            def edge(x,y,k):return (d*x,y,.103+(zpage(x)-.103)*k)
            s.face([edge(x,-.94,u0),edge(x,.94,u0),edge(x,.94,u1),edge(x,-.94,u1)][::d],m)
            for q in range(16):
                a=x*q/16;b=x*(q+1)/16
                for sy in [-1,1]:
                    y=.94*sy
                    s.face([edge(a,y,u0),edge(b,y,u0),edge(b,y,u1),edge(a,y,u1)][::-d*sy],m)
        flatten(s.finish('Dictionary | '+label+' signatures',par))
    side(-1,root)
    side(1,near)
    # The leather joint remains soft at the lower edge, then unfolds to its
    # full width as the two cover boards meet.
    joint=h.empty('Binding | spine',(.008,0,.004),parent=root)
    h.box('Spine | rounded leather',(0,0,.347),(.142,2.024,.692),band,.060,parent=joint)
    for yi in [-.84,-.73,-.51,.51,.73,.84]:
        h.box('Spine | raised band',(.005,yi,.347),(.16,.042,.681),gold if abs(yi)==.73 else leather,.018,parent=joint)
    for t,z in [(35.2,.254),(35.55,.31),(35.91,.775),(36.27,1.)]:
        h.key(joint,'scale',t,(1,1,z))
    # The title is recessed into the outside of the moving cover.
    for inset,width in ((.092,.018),(.144,.007)):
        for d in [-1,1]:
            h.box('Cover | gilt upright',(.821+d*(.789-inset),0,-.001),(width,1.994-2*inset,.004),gold,.001,parent=near)
            h.box('Cover | gilt edge',(.821,d*(.997-inset),-.001),(1.578-2*inset,width,.004),gold,.001,parent=near)
    for y in [-.09,.43]:
        h.box('Cover | ornament',(.821,y,-.001),(.883,.015,.004),gold,.001,parent=near)
        for d in (-1,1):
            h.box('Cover | fleuron',(.821+d*.51,y,-.001),(.055,.055,.004),gold,.003,parent=near,rot=(0,0,.785398))
    h.text('Cover | Dictionary','DICTIONARY',(.821,.114,-.006),.173,gold,parent=near,rot=(0,pi,0),extrude=.0015,bevel=.00045)
    h.text('Cover | English','E N G L I S H',(.821,.285,-.006),.095,gold,parent=near,rot=(0,pi,0),extrude=.0015,bevel=.0004)
    # Red woven bookmark following the page into the narrow lower margin.
    a=Surface()
    path=[(-.57,.193),(-.938,.193),(-.968,.18),(-.994,.127),(-1.042,.069),(-1.086,.041),(-1.225,.018)]
    for (y,z),(yn,zn) in zip(path,path[1:]):
        a.face([(-.245,y,z),(-.245,yn,zn),(-.132,yn,zn),(-.132,y,z)],ribbon)
    a.face([(-.245,-1.225,.018),(-.245,-1.302,.012),(-.187,-1.225,.018)],ribbon)
    a.face([(-.187,-1.225,.018),(-.132,-1.302,.012),(-.132,-1.225,.018)],ribbon)
    a.finish('Binding | silk bookmark',root)
    # Turning sheets use shape keys evaluated in native Blender. Their curved
    # cross-sections are integrated by arc length so the outer edges trail.
    for ix in range(3):
        t0=6.52+.46*ix
        s=Surface()
        for j in range(24):
            stripe(s,1.538*j/24,1.538*(j+1)/24,-.936,.936,0,paper2 if ix%2 else paper)
        print_page(s,1,182+ix,flying=True)
        # Both sides of the leaf use the same moving geometry.
        s.xyz=[(abs(x),y,z) for x,y,z in s.xyz]
        def profile(p,x,y,z):
            bend=sin(pi*p)
            angle=pi*p
            # Base arch relaxes as the sheet approaches the vertical.
            value=(zpage(x)-.235)*cos(angle)
            r=angle + bend*(.46-.40*x+.062*y)
            return (x*cos(r)-sin(angle)*(value+z),y,.222+x*sin(r)+cos(angle)*(value+z))
        leaf=s.finish('B002 | turning leaf '+str(ix+1),root,lambda x,y,z:profile(0,x,y,z))
        leaf.shape_key_add(name='At rest',from_mix=False)
        for j in range(1,10):
            p=j/9
            sk=leaf.shape_key_add(name='Curl %02d'%j,from_mix=False)
            for point,params in zip(sk.data,s.xyz):
                point.co=profile(p,*params)
            for key,val in ([(j-1,0),(j,1),(j+1,0)] if j!=9 else [(j-1,0),(j,1)]):
                sk.value=val
                sk.keyframe_insert('value',frame=round((t0+key*.085)*30)+1)
        for cu in leaf.data.shape_keys.animation_data.action.fcurves:
            for key in cu.keyframe_points:key.interpolation='LINEAR'
        for t,v in [(t0-.041,.0001),(t0,1),(t0+.765,1),(t0+.806,.0001)]:
            h.key(leaf,'scale',t,(v,v,v))
    return root
