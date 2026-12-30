"""Direction · Chapter 3. One local comparison on the journey down the boat bearing.
The base is a station on the route. The near and far limbs use a fixed world
basis sampled from the inherited R5 survey, independent of the live camera.
"""
from math import radians, sin
from pathlib import Path
import json
from mathutils import Matrix, Vector as V, Quaternion
import grammar_ink as g
import grammar_hull as hull

O=V((-18.839799880981445,-10.593050003051758,-18.340229034423828))
R=Matrix(((-.243776,-.673408,.697922),(.91523,.07832,.395248),(-.320824,.735111,.59723))).to_quaternion().to_matrix()
BASE=V((0,0,4.68))
def view(yaw=-27,pitch=-10):
    return Matrix.Rotation(radians(yaw),3,'Y')@Matrix.Rotation(radians(pitch),3,'X')

GOLD=g.color('ffc574',1.12)
WHITE=g.WHITE
BLUE=g.color('69d7ff',1.1)
MINT=g.color('a0ecab',1.03)
CYAN=g.color('62efed',1.47)
X,Y,Z=g.X,g.Y,g.Z
P=V
ZERO=g.ZERO
sec=g.seconds
def env(a,b,peak=1.,att=20,release=26):
    return g.fade(a,a+att,b-release,b,peak)
def dot(parent,n,p,r,c,window):
    o=g.new(n,g.profile['Origin'],parent,p,c,window)
    o.scale=(r,)*3
    return o
def limb(par,n,p,c,a,b,*,r=.0065,w=.023,h=.070,window=None,opening=35):
    # Shared +Z profiles terminate exactly at the requested tip.
    axis=p.normalized()
    L=p.length
    win=window or env(a,b)
    shaft=g.new(n+' · shaft',g.profile['Shared shaft'],par,ZERO,c,win)
    head=g.new(n+' · head',g.profile['Shared head'],par,ZERO,c,win)
    shaft.rotation_quaternion=head.rotation_quaternion=axis.to_track_quat('Z','Y')
    mult=[(a,.012),(a+opening,1.)]
    g.key(shaft,'scale',[(f,(r*m,r*m,(L-.93*h)*m)) for f,m in mult])
    g.key(head,'scale',[(f,(w*m,w*m,h*m)) for f,m in mult])
    g.key(head,'location',[(f,axis*((L-h)*m)) for f,m in mult])
    return shaft,head

# The fleet and the interpretation of the step have one source, including color.
SURVEY=json.loads(Path(__file__).with_name('fleet.json').read_text())
FLEET=SURVEY['tips']

def dinghy(root):
    # One hull throughout. The hinge pins unlock as the design is considered.
    # The heel pin and both sails stay down until the first use as a noun.
    mount=g.new('Folding boat | acting',None,root)
    mount['source']='Direction 10 R5 • folding.hull, folding.rig'
    mount['hoist_frame']=3880
    mount['underway_frame']=4040
    mount.scale=(1.09,)*3
    a,b=sec(3490),sec(4640)
    ship=g.new('Folding boat | hinges and mast',None,mount)
    hull.hull(hull.Diagram(ship,a,b),lambda u:sec(3460+165*u))
    hull.rig(ship,sec(3863),b,a)
    # The boat sits to the right of the bearing. No wake or surge until the verb.
    g.key(mount,'location',[(3490,(.675,-.02,.13)),(4040,(.675,-.02,.13)),
        (4090,(.95,.02,.11)),(4240,(1.48,.04,-.055)),(4370,(1.56,-.015,-.15)),
        (4480,(1.44,-.36,-.14)),(4640,(1.36,-.38,-.11))])
    poses=[]
    for f in range(3490,4641,5):
        velocity=g.ramp(f,4040,4078)
        tick=(f-4040)/30.
        q=(Quaternion(Y,radians(-12+5*velocity*sin(.8*tick)))@
           Quaternion(X,radians(9+velocity*2.2*sin(1.73*tick)))@
           Quaternion(Z,radians(velocity*(1.7*sin(2.3*tick)+1.2))))
        poses.append((f,q))
    g.key(ship,'rotation_quaternion',poses,'LINEAR')
    wake=hull.Diagram(mount,sec(4045),sec(4400))
    for j in range(3):
        points=[(-.39-.46*k/33,.056-.018*j+.008*sin(.52*k+j),.10+.046*j+.003*k) for k in range(34)]
        o=wake.stroke('slipstream '+str(j),[points],3.2-j*.33,'69d7ff',opacity=.58-j*.11)
        hull.move(o,'location',sec(4045),sec(4400),lambda t:(.043*sin(2.9*t+j),.006*sin(3.6*t+j),0))
    return mount

def build(step=None):
    """Native Chapter 3 keys. The camera, world and editorial clock are caller-owned."""
    if step is None: step=SURVEY["step"]
    assert step>0 and len(FLEET)==13
    g.initialise()
    base=g.new('Grammar | shared comparison',None,None,O+R@BASE)
    base.rotation_quaternion=(R@view()).to_quaternion()
    base['station_local']=tuple(BASE)
    base['illustrative_step']=float(step)
    base['step_magnification']=1.
    base['usage_note']='One spelling, two uses. The noun sail is illustrative. Only the verb is a map leaf.'
    dot(base,'Grammar | joint',ZERO,.032,WHITE,env(3540,5340))
    dot(base,'Grammar | highlight',ZERO,.057,GOLD,env(3540,5340,.13))
    dinghy(base)
    # Names initially travel together. The four rays have one shared mathematical base.
    stem=P((-1.15,.70,.15))
    ph=P((-1.19,-.61,-.04))
    adj=P((1.08,.60,.10))
    noun=[(3540,0.),(3590,1.),(4050,1.),(4100,.67),(4500,.62),(4570,.30),
          (4980,.30),(5060,1.),(5290,1.),(5350,0.)]
    limb(base,'Grammar | noun',stem,GOLD,3540,5350,window=noun,opening=53)
    for i,(word,v) in enumerate([('boat',(-1.23,.95,.17)),('invention',(-1.42,.59,.035)),('idea',(-1.34,.26,-.18))]):
        p=P(v)
        f=3550+i*26
        # The strands gather in the noun direction, with all local starts fixed.
        hinge=g.new('Grammar | gather '+word,None,base)
        hinge['usage_id']='example:'+word+':noun'
        limb(hinge,'Grammar | name '+word,p,WHITE,f,3820,r=.0039,w=.016,h=.045,window=env(f,3820,.63))
        g.key(hinge,'rotation_quaternion',[(3747,Quaternion()),(3814,p.rotation_difference(stem))])
        g.key(hinge,'scale',[(3747,(1.,)*3),(3814,(stem.length/p.length,)*3)])
        inset={'invention':-111,'boat':-65,'idea':-60}[word]
        g.label('Grammar name • '+word,base,word,p,(inset,0),38,WHITE,env(f+27,3760))
    g.label('Grammar • noun',base,'noun',stem,(0,-65),39,GOLD,
        [(3785,0),(3810,1),(4410,1),(4470,.53),(4990,.53),(5040,1),(5280,1),(5325,0)])
    # A noun is an occurrence, the verb has its own permanent lexical ID.
    tag=g.label('Sail as a thing',base,'sail',stem,(0,39),50,WHITE,env(3891,4460))
    tag['usage_id']='example:sail:noun'
    limb(base,'Grammar | verb',ph,BLUE,4040,4630,opening=50,
         window=[(4040,0.),(4075,1.),(4440,1.),(4500,.46),(4580,.46),(4630,0.)])
    tag=g.label('Sail as an action',base,'sail',ph,(0,-39),50,WHITE,env(4084,4470))
    tag['usage_id']='word:sail'
    g.label('Grammar • verb',base,'verb',ph,(0,59),39,BLUE,env(4133,4590))
    # Only the adjective is introduced on this final bearing. The name is withheld.
    limb(base,'Grammar | adjective',adj,MINT,4430,5100,opening=56)
    g.label('Grammar • adjective',base,'adjective',adj,(0,122),38,MINT,env(4510,5024))
    g.label('Quality • clever',base,'clever',adj,(-84,42),46,WHITE,env(4472,5070))
    delta=X*step
    # Keep the original word fixed while the small change appears; translate
    # the very same two parts without altering direction, length or handedness.
    carrier=g.new('Suffix | borrowed displacement',None,base,adj)
    g.key(carrier,'location',[(4800,adj),(5020,adj),(5066,(.09,.995,.09)),(5120,stem),(5350,stem)])
    limb(carrier,'Suffix | ness',delta,CYAN,4800,5350,r=.006,w=.016,h=min(.040,step*.45),opening=21)
    g.label('Quality • cleverness',base,'cleverness',adj+delta,(139,24),46,CYAN,env(4818,5040))
    g.label('Borrowed ending',carrier,'-ness',delta,(5,66),40,CYAN,env(5000,5152))
    # Silent, subdued link back to the established noun bearing, drawn behind
    # the comparison words. Both endpoints belong to that single base.
    tab=adj+delta
    pts=[]
    for i in range(65):
        u=i/64.
        pts.append((1-u)*tab+u*stem+P((0,-.36,-.28))*(4*u*(1-u)))
    g.line('Grammar | name a quality',base,[pts[i:i+3] for i in range(0,64,4)],.0034,GOLD,
           g.fade(sec(4875),sec(4910),sec(4978),sec(5014),.46))
    g.label('Grammar • boat',base,'boat',stem,(-93,6),47,WHITE,env(5050,5335))
    g.label('Grammar • boatness',base,'boatness',stem+delta,(132,54),47,CYAN,env(5150,5335))
    # The centroid equals the named result at full extension. All rays start
    # at the shared anchor. Fanning is optical recall, not a new classification.
    mean=sum((P(v) for v in FLEET.values()),P((0,0,0)))/len(FLEET)
    for i,(name,pos) in enumerate(FLEET.items()):
        tip=stem+delta+(R@view()).transposed()@Matrix(SURVEY['rotation'])@(P(pos)-mean)*4.65
        shaft,head=limb(base,'Fleet recall | '+name,tip,SURVEY['id_colors'][name][:3],5100,5310,r=.0027,w=.010,h=.029,
                   window=env(5100,5310,.32),opening=36)
        head['vehicle']=name
        head['set']='Chapter 2 • thirteen vessels'
    return base

def audit():
    """Check a newly generated chapter in Blender before conforming for voice.
    The caller's current frame and subframe are restored even on a failure.
    """
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    scene=bpy.context.scene
    old=(scene.frame_current,scene.frame_subframe)
    obs=scene.objects
    stage=obs['Grammar | shared comparison']
    def alpha(name):
        o=obs[name]
        return 0. if o.hide_render else o.color[3]
    def tip(n):
        return obs[n+' · head'].matrix_world@Z
    def pixel(p):
        q=world_to_camera_view(scene,scene.camera,p)
        assert q.z>0
        return P((q.x*1280,(1-q.y)*720))
    result={}
    try:
        for f,on,off in [
            (3980,('Text | Sail as a thing','Fold • hem'),('Grammar | verb · shaft','Fold • slipstream 0')),
            (4200,('Text | Sail as a thing','Text | Sail as an action','Grammar | verb · shaft'),('Grammar | adjective · head',)),
            (4730,('Text | Quality • clever','Grammar | adjective · shaft'),('Text | Quality • cleverness','Suffix | ness · head')),
            (4920,('Text | Quality • clever','Text | Quality • cleverness','Suffix | ness · head'),('Text | Grammar • boatness',)),
            (5230,('Text | Grammar • boatness','Text | Grammar • boat','Suffix | ness · head'),('Text | Quality • clever',))]:
            scene.frame_set(f)
            assert all(alpha(n)>.1 for n in on),(f,on)
            assert all(obs[n].hide_render for n in off),(f,off)
            for role in ('noun','verb','adjective'):
                o=obs['Grammar | '+role+' · shaft']
                # Hidden viewport objects need not have an evaluated matrix on a random seek.
                assert o.parent==stage and o.location.length<1.e-7,(f,role,o.parent,o.location)
                if not o.hide_render:
                    assert (o.matrix_world.translation-stage.matrix_world.translation).length<1e-5,(f,role,o.matrix_world.translation,stage.matrix_world.translation)
            if f in (4920,5230):
                suffix=tip('Suffix | ness')
                source=tip('Grammar | '+('adjective' if f==4920 else 'noun'))
                step=(suffix-source).length
                assert abs(step-stage['illustrative_step'])<1e-5,step
                result[str(f)]={'world_gap':step,'projected_px':(pixel(suffix)-pixel(source)).length}
                if f==5230:
                    center=sum((tip('Fleet recall | '+w) for w in FLEET),P((0,0,0)))/13
                    result[str(f)]['centroid_error']=(center-suffix).length
                    assert (center-suffix).length<2e-5
        assert obs['Text | Quality • clever'].data==obs['Shade | Quality • clever'].data
        return result
    finally:
        scene.frame_set(old[0],subframe=old[1])
