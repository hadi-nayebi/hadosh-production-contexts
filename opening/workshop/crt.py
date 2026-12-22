"""Unit 1 • A warm ivory desktop terminal. Native geometry throughout."""
from math import pi, cos, sin, radians
import bpy


def build_crt(h):
    root = h.empty("Workshop | CRT terminal and keyboard")
    root["prop"] = "B001–B009 • Desk terminal"
    group = root.users_collection[0] if root.users_collection else bpy.context.collection
    def color(key, c, rough=.45, metal=0):
        return h.mat("CRT | "+key, c, rough=rough, metal=metal)
    cream = color("Ivory ABS", "#ECD5A6")
    shell = color("Putty", "#CBB896")
    visor = color("Bezel chamfer", "#977357", .42)
    teal = color("Deep teal", "#163335", .34)
    slate = color("Warm graphite", "#403C32")
    seam = color("Case seams", "#5F5141")
    glass = color("Green glass", "#18453F", .35)
    amber = color("Status amber", "#FFB83D", .29)
    keycream = color("Almond keys", "#F6E6C8", .38)
    opkey = color("Function keys", "#97ADA1")
    returnkey = color("Enter", "#C46B47")
    disk = color("Adjustment dial", "#B68A4E", .35, .55)
    cord = color("Braided lead", "#564633", .7)
    dark = color("Aperture", "#201E19")
    # Build actual rounded corners even when the trim's depth is tiny.
    def body(name, parent, pos, rings, mat, steps=6, rot=(0,0,0)):
        vv, ff = [], []
        for w, height, r, y in rings:
            for j,(dx,dz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for k in range(steps+1):
                    t=(j+k/steps)*pi/2
                    vv.append((dx*(w/2-r)+r*cos(t), y, dz*(height/2-r)+r*sin(t)))
        n=4*(steps+1)
        ff.append(tuple(range(n)))
        for a in range(len(rings)-1):
            for i in range(n):
                u=i+a*n; v=(i+1)%n+a*n
                ff.append((u,u+n,v+n,v))
        ff.append(tuple(reversed(range(len(vv)-n,len(vv)))))
        mesh=bpy.data.meshes.new(name); mesh.from_pydata(vv,[],ff); mesh.materials.append(mat)
        mesh.update()
        ob=bpy.data.objects.new(name,mesh)
        group.objects.link(ob);ob.parent=parent;ob.location=pos;ob.rotation_euler=rot
        return ob
    def face(name, par, pos, w, ht, rad, dep, mat, bevel=.012, rot=(0,0,0)):
        b=min(bevel,dep*.41,rad*.7)
        return body(name,par,pos,[(w-2*b,ht-2*b,rad-b,-dep/2),
                 (w-.58*b,ht-.58*b,rad-.29*b,-dep/2+.29*b),
                 (w,ht,rad,-dep/2+b),(w,ht,rad,dep/2)],mat,rot=rot)
    for x in [-.94,.94]:
        for y in [-.39,.39]:
            h.cyl("CRT | non-slip foot",(x,y,.029),.117,.058,slate,parent=root,bevel=.01)
    h.box("CRT | plinth",(0,0,.136),(2.32,1.125,.186),shell,.059,parent=root)
    h.box("CRT | plinth trim",(0,-.557,.133),(2.19,.024,.038),seam,.01,parent=root)
    h.box("CRT | swivel mount",(0,.04,.228),(1.83,.82,.145),slate,.061,parent=root)
    h.cyl("CRT | turntable",(0,0,.306),.52,.24,shell,parent=root,bevel=.03)
    slope=-radians(8)
    tube=h.empty("CRT | pitched enclosure",(0,0,1.1004),parent=root)
    tube.rotation_euler.x=slope
    body("CRT | tapered rear hood",tube,(0,0,0),[
        (2.492,1.496,.144,-.304),(2.492,1.496,.144,.036),
        (2.465,1.477,.14,.14),(2.176,1.31,.124,.54),
        (2.115,1.26,.12,.599),(2.026,1.16,.11,.642)],shell)
    face("CRT | shell gasket",tube,(0,-.302,0),2.51,1.50,.143,.048,seam)
    face("CRT | cream housing",tube,(0,-.471,0),2.56,1.52,.148,.313,cream,.052)
    face("CRT | shadow recess",tube,(-.195,-.628,0),1.966,1.34,.17,.039,visor)
    face("CRT | bevel lip",tube,(-.195,-.651,0),1.92,1.294,.155,.06,shell,.021)
    face("CRT | screen surround",tube,(-.195,-.68,0),1.849,1.223,.142,.09,teal,.033)
    face("CRT | face gasket",tube,(-.195,-.719,0),1.772,1.148,.12,.028,dark)
    # Local normal is -Y. A text object's baseline lies along X, upright toward +Z.
    screen=face("CRT | glass",root,(-.195,-.714,1.201),1.72,1.10,.112,.030,glass,.009,(slope,0,0))
    screen["front plane"] = "Local Y -0.015, use -0.026 for lettering"
    screen["type safe"] = "1.52 × 0.87, centered"
    # Small grille above two brass controls. The light stays amber in the standby state.
    for i in range(6):
        h.box("CRT | grille %02d"%(i+1),(.99,-.63,.496-i*.062),(.297,.021,.032),slate,.009,parent=tube)
    h.box("CRT | strip",(.99,-.629,.054),(.30,.009,.009),visor,.002,parent=tube)
    for j,z in enumerate([-.124,-.360]):
        for k,(r,y,d,mat) in enumerate([(.108,-.639,.024,seam),(.088,-.66,.052,slate),(.076,-.688,.014,disk),(.062,-.697,.009,cream)]):
            h.cyl("CRT | dial %d trim %d"%(j+1,k),(.99,y,z),r,d,mat,parent=tube,rot=(pi/2,0,0),bevel=.004)
        angle=(.5 if j==0 else -.64)
        h.box("CRT | dial index",(.99+.045*sin(angle),-.703,z+.045*cos(angle)),(.012,.008,.046),slate,.002,parent=tube,rot=(0,angle,0))
    face("CRT | power recess",tube,(1.027,-.63,-.568),.169,.087,.022,.03,slate)
    face("CRT | power switch",tube,(1.027,-.647,-.568),.130,.053,.01,.024,returnkey)
    h.cyl("CRT | pilot bezel",(.877,-.64,-.568),.036,.032,slate,parent=tube,rot=(pi/2,0,0),bevel=.004)
    h.ball("CRT | pilot light",(.877,-.655,-.568),.024,amber,parent=tube)
    for sign in (-1,1):
        for j in range(5):
            h.box("CRT | air intake",(sign*1.246,-.227+.055*j,.17),(.013,.03,.637),seam,.005,parent=tube)
    # A shallow keyboard wedge. All keys are individually selectable and replayable.
    base=h.empty("Keyboard | assembly",(0,-1.21,.098),parent=root)
    base.rotation_euler.x=radians(6)
    up=(-pi/2,0,0)
    face("Keyboard | outer casing",base,(0,0,0),2.38,.664,.074,.132,cream,.034,up)
    face("Keyboard | switch well",base,(0,0,.062),2.232,.547,.043,.035,slate,.009,up)
    # Flexible cable tucks behind the case rather than crossing the display.
    path=bpy.data.curves.new("Keyboard | cord path","CURVE")
    path.dimensions="3D";path.bevel_depth=.017;path.bevel_resolution=3
    path.resolution_u=14;sp=path.splines.new('BEZIER')
    points=[(.92,-.923,.132),(1.12,-.825,.084),(1.34,-.695,.025),(1.29,-.481,.03),(1.032,-.403,.109)]
    sp.bezier_points.add(len(points)-1)
    for point,p in zip(sp.bezier_points,points):
        point.co=p; point.handle_left_type=point.handle_right_type='AUTO'
    lead=bpy.data.objects.new("Keyboard | cord",path);group.objects.link(lead)
    lead.parent=root;path.materials.append(cord)
    rows=[
        [('ESC',1)]+[(t,1) for t in '1234567890-=']+[('Back',2)],
        [('Tab',1.5)]+[(t,1) for t in 'QWERTYUIOP[]']+[('Del',1.5)],
        [('Lock',1.8)]+[(t,1) for t in "ASDFGHJKL;'"]+[('Enter',2.2)],
        [('Shift',2.2)]+[(t,1) for t in 'ZXCVBNM,./']+[('Shift',2.8)],
        [('Ctrl',1.5),('Alt',1.5),('Space',8),('Alt',1.5),('Ctrl',1.5),('Fn',1)]]
    for r,row in enumerate(rows):
        x=-.848
        for name,s in row:
            x0=x+s*.055
            x+=.11*s
            mat=returnkey if name in ['ESC','Enter'] else opkey if len(name)>1 and name!='Space' else keycream
            btn=face("Key | "+name,base,(x0,.205-.1025*r,.106),s*.11-.012,.092,.014,.062,mat,.012,up)
            if len(name)==1 and name.isalnum():
                h.text("Print | "+name,name,(x0,.205-.1025*r,.138),.047,slate,parent=base,extrude=.00025,bevel=0)
    for row in range(5):
        for col in range(2):
            face("Macro key | F%02d"%(row*2+col+1),base,(-1.039+.093*col,.205-.1025*row,.106),.083,.092,.013,.062,opkey if row in [0,4] else shell,.011,up)
    for i,r in enumerate(['789','456','123','0.+']):
        for j,k in enumerate(r):
            m=opkey if k in ('.','+') else shell
            face("Keypad | "+k,base,(.864+j*.096,.1-i*.1025,.106),.085,.092,.013,.062,m,.011,up)
    h.box("Keyboard | num lock",(.884,.198,.092),(.07,.041,.019),amber,.004,parent=base)
    h.box("Keyboard | status", (1.006,.198,.092),(.118,.041,.019),opkey,.004,parent=base)
    return root,screen
