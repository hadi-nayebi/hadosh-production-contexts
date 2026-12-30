"""One engraved hull and paddle. Both sightings follow live world anchors.
The closing entry cites eight existing lexical bearings for its nine words.
"""
from math import radians, sin, pi
from mathutils import Vector as V, Quaternion
import bpy
import space09 as S
import bundles

GROUP='62 • The definition of canoe'
SOURCE='58faee95e07e7302fd5fa32d87f88e12935994801a31586281028f33dce02b2d'
X,Y,Z=S.X,S.Y,S.Z
def color(h, power=1.): return S.color('#'+h,power)
gold=color('ffca73',1.2)
ivory=color('fff5df',1.17)
mint=color('80ebc3',1.12)
blue=color('7cddff',1.13)
ink={'long':mint,'narrow':mint,'move':blue,'boat':gold,'paddle':gold,
     'a':color('ace7b5'),'you':color('ff9fb4'),'with':color('8bbfff'),
     'canoe':color('ffe692',1.2)}
def sec(f): return (f-1)/30.
def keys(o,k,seq):
    for f,v in seq:
        setattr(o,k,v)
        o.keyframe_insert(data_path=k,frame=f)
def show(o,env):
    S.exposed(o,[(sec(f),v) for f,v in env])
    return o
def stroke(n,parent,lines,r,col):
    curve=bpy.data.curves.new(n,'CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=r
    curve.bevel_resolution=2
    curve.use_fill_caps=True
    curve.materials.append(S.ink)
    for line in lines:
        spl=curve.splines.new('POLY')
        spl.points.add(len(line)-1)
        spl.points.foreach_set('co',[v for pt in line for v in (*pt,1)])
    ob=S.obj(n,curve,GROUP,parent)
    ob.color=col
    return ob

def carrier(first,last):
    # The two constraints blend only in the hidden interval. This retains
    # one editable object, including the actual paddle joints, in both views.
    rig=S.obj('Canoe | sight',None,GROUP)
    for i,target in enumerate([first,last]):
        c=rig.constraints.new('COPY_LOCATION')
        c.name='Follow '+target.name
        c.target=target
        c.owner_space=c.target_space='WORLD'
        if i:keys(c,'influence',[(3150,0.),(6400,1.)])
    S.bill(rig)
    probe=S.obj('Range | Engraving',None,GROUP,S.cam)
    probe.constraints.new('COPY_LOCATION').target=rig
    sheet=S.obj('Canoe | optical measure',None,GROUP,rig)
    sheet['source_sha256']=SOURCE
    for i in range(3):
        driver=sheet.driver_add('scale',i).driver
        var=driver.variables.new()
        var.name='z';var.type='TRANSFORMS'
        t=var.targets[0]
        t.id=probe;t.transform_type='LOC_Z';t.transform_space='LOCAL_SPACE'
        v=driver.variables.new()
        v.name='lens';v.type='SINGLE_PROP'
        v.targets[0].id_type='CAMERA';v.targets[0].id=S.cam.data;v.targets[0].data_path='lens'
        driver.expression='max(0.00001,-z)*36/(1280*lens)'
    return sheet

def engraving(page):
    base=S.obj('Canoe • engraving',None,GROUP,page)
    keys(base,'location',[(2850,(-10,133,0)),(2942,(0,125,0)),(3023,(0,120,0)),
                          (3057,(0,111,0)),(3071,(0,99,0)),(3083,(2,103,0)),
                          (3102,(8,100,0)),(3149,(29,103,0)),
                          (6450,(376,183,0)),(6518,(415,186,0)),(6850,(415,188,0))])
    keys(base,'scale',[(2850,(.90,)*3),(2910,(1.1,)*3),(3149,(1.1,)*3),(6450,(1.,)*3)])
    keys(base,'rotation_quaternion',[(f,Quaternion(Y,radians(yaw))@Quaternion(X,radians(angle)))
        for f,yaw,angle in [(2850,14,17),(2920,-5,35),(2980,-10,27),(3060,-5,15),
                            (3075,-2,19),(3110,5,17),(3149,9,19),(6450,12,17),
                            (6548,0,34),(6665,-10,24),(6850,8,21)]])
    # Native R5 coda.plate survey and stroke order. Replace its historical
    # local seconds with chapter cues. No historical camera or scene needed.
    def line(name,paths,r,c,start=242.52,stop=243.89,alpha=1.,mount=base):
        ob=stroke('Canoe • '+name,mount,paths,r,c)
        a=2851+round((start-242.39)*25)
        b=2851+round((stop-242.39)*25)
        keys(ob.data,'bevel_factor_end',[(a,.0001),(b,1.)])
        show(ob,[(a,0),(a+9,alpha),(3126,alpha),(3149,0),
                 (6450,0),(6473,alpha),(6850,alpha),(6851,0)])
    def hull(t,h=1.,side=1):
        above=abs(t)
        free=above**7
        return (-165*t*(1-.124*(1-h)), -.5-18*(1-h)+22*free*h+4*above**3,
                side*32*(1-t*t)*(.68+.32*h))
    def edge(k,side):return [hull(i/40,k,side) for i in range(-40,41)]
    def band(t):return [hull(t,1,-1),hull(t,1,1)]
    line('far inwale',[edge(1,-1)],1.28,color('62b7ab'),242.39,243.52,.88)
    line('keel',[edge(0,1)],1.21,gold,242.5,243.86)
    line('rising ends',[[hull(t,j*.05,1) for j in range(21)] for t in (-1,1)],1.51,ivory,243.1,243.74)
    line('ribs',[[hull(t*.1,j*.25,1) for j in range(5)] for t in range(-9,10)],.63,color('5eaaa8'),243.33,244.52,.72)
    line('planking',[edge(.33,1),edge(.67,1)],.65,mint,242.83,244.41,.76)
    line('thwarts',[band(t) for t in (-.34,.34)],1.51,ivory,243.56,244.18)
    line('seats',[band(t) for t in (-.62,-.57,.57,.62)],1.32,gold,243.8,244.37,.86)
    line('sheer',[edge(1,1)],1.52,ivory,242.49,243.72)
    line('rub rail',[edge(.85,1)],.85,gold,243.04,244.02)
    paddle=S.obj('Canoe • paddle',None,GROUP,base,(52,7,39))
    line('shaft',[[(-57,0,0),(38,0,0)]],1.68,gold,246.04,246.63,1.,paddle)
    line('grip',[[(-57,4,0),(-57,-4,0)]],2,ivory,246.28,246.54,1.,paddle)
    blade=[(26,0,0),(33,5,0),(43,7,0),(64,8,0),(71,6,0),(73,0,0)]
    line('blade',[blade+[(x,-y,z) for x,y,z in blade[::-1]]],1.48,ivory,246.42,246.99,1.,paddle)
    line('flute',[[(38,0,0),(67,0,0)]],1.1,gold,246.72,247.18,1.,paddle)
    keys(paddle,'rotation_quaternion',[(f,Quaternion(Z,radians(angle))) for f,angle in
         [(2941,-5),(2979,-38),(3032,-26),(3070,-32),(3099,-43),(3149,-28),
          (6450,-22),(6516,-34),(6616,-40),(6728,-28),(6850,-36)]])
    # When the listener knows it floats, the hull settles on the surface.
    # The two occluded sides and reflected lines appear after the answer.
    for j in range(4):
        paths=[]
        for side in (-1,1):
            span=96+29*j
            paths.append([(side*(span+i*4),75-j*5+1.8*sin(i*.39+j),-20-j*7) for i in range(25)])
        wake=stroke('Water | ripple '+str(j),page,paths,1.-j*.10,blue)
        a=3054+j*5
        keys(wake.data,'bevel_factor_end',[(a,.001),(a+24,1.)])
        keys(wake,'location',[(a,(0,0,0)),(3149,(10+j*3,-2*j,0))])
        show(wake,[(a,0),(a+14,.78-j*.13),(3120,.68-j*.12),(3149,0)])
    return base,paddle

def dictionary(page):
    # Editable Lora on shared baselines. Each token owns both its ink and
    # backing. Measure the real Blender outlines before setting the gaps.
    rows=[('canoe','noun'),('A','long,','narrow'),('boat','you','move'),('with','a','paddle.')]
    assert ' '.join(t for row in rows[1:] for t in row)=='A long, narrow boat you move with a paddle.'
    body=[]
    for j,row in enumerate(rows):
        line=[]
        for i,word in enumerate(row):
            n='Entry | '+str(j)+'.'+str(i)+' • '+word
            data=bpy.data.curves.new('Lora | '+n,'FONT')
            data.font=S.font
            data.body=word
            data.align_x='LEFT'
            data.align_y='TOP_BASELINE'
            data.resolution_u=10
            data.materials.append(S.ink)
            size=(88 if i==0 else 41) if j==0 else 58
            ob=S.obj(n,data,GROUP,page)
            ob.scale=(size,)*3
            line.append((ob,size))
        body.append(line)
    bpy.context.view_layer.update()
    for j,row in enumerate(body):
        bounds=[(min(p[0] for p in ob.bound_box)*size,max(p[0] for p in ob.bound_box)*size)
                for ob,size in row]
        widths=[r-l for l,r in bounds]
        # Make the spacing depend on visible ink, not string length.
        if min(widths)<=0:
            raise ValueError('Missing live font outline for definition row '+str(j))
        gap=30 if j==0 else 16
        cursor=415-(sum(widths)+gap*(len(row)-1))*.5
        for i,(ob,size) in enumerate(row):
            x,y=cursor-bounds[i][0],[63,-27,-96,-165][j]
            cursor+=widths[i]+gap
            ob.location=(x,y,2)
            shadow=S.obj('Shade | '+ob.name,ob.data,GROUP,page,(x+1,y-1.5,.1))
            shadow.scale=ob.scale
            shadow.color=(.001,.006,.012,1.)
            name=ob.data.body.lower().strip(',.')
            a=(6461+18*i) if j==0 else (6512+31*(j-1)+9*i)
            ob.color=ink['canoe'] if name=='canoe' else color('bde3dc') if name=='noun' else ivory
            if j:
                ob['word_id']='word:'+name
                for f,tone in [(a,ivory),(a+20,ink[name]),(a+40,ivory),
                               (6636+10*(j-1)+4*i,ivory),(6650+10*(j-1)+4*i,ink[name]),
                               (6784,ink[name]),(6820,ivory)]:
                    for k in range(3):
                        ob.color[k]=tone[k]
                        ob.keyframe_insert(data_path='color',index=k,frame=f)
            for obj,strength in ((ob,1.),(shadow,.88)):
                show(obj,[(a,0),(a+17,strength),(6850,strength),(6851,0)])
    for n,paths,r,tint in [
        ('rule',[[(x,37,0),(y,37,0)] for x,y in ((236,405),(425,594))],.88,color('bf995b')),
        ('compass point',[[(415,41,0),(420,37,0),(415,33,0),(410,37,0),(415,41,0)]],1.15,gold)]:
        ob=stroke('Entry | '+n,page,paths,r,tint)
        show(ob,[(6480,0),(6505,.95),(6850,.95),(6851,0)])
        keys(ob.data,'bevel_factor_end',[(6480,.0001),(6515,1.)])
    return body

def bearings(last):
    # Project the actual world vectors on a smaller scale. The word "a"
    # occurs twice in the text and has only one bearing in this example.
    root=S.obj('Definition | word bearings',None,GROUP)
    root.constraints.new('COPY_LOCATION').target=last
    arrows={}
    for j,name in enumerate(('a','long','narrow','boat','you','move','with','paddle')):
        target=bundles.node('word:'+name)-S.O
        pos=target.normalized()*.69
        pair=S.arrow('Read | '+name,GROUP,root,S.zero,pos,ink[name],.005,.068,.022)
        a=6636+5*j
        for f,k in ((a,.02),(a+20,1.)):
            S.morph(pair,sec(f),S.zero,pos*k,.005*k,.068*k,.022*k)
        for ob in pair:
            ob['source_id']='word:'+name
            show(ob,[(a,0.),(a+12,.97),(6750,.96),(6815,.30),(6850,.30),(6851,0.)])
        arrows[name]=pair
    return arrows

def build(first,last):
    if first is None or last is None:
        raise ValueError('Both canoe sightings need a world anchor')
    page=carrier(first,last)
    hull,paddle=engraving(page)
    S.title('Canoe study','canoe',page.parent,S.zero,*map(sec,[2871,2894,3121,3149]),
            offset=(70,32),g=GROUP,tint=ink['canoe'],px=47)
    words=dictionary(page)
    arrows=bearings(last)
    return dict(page=page,hull=hull,paddle=paddle,words=words,arrows=arrows)
