"""B055. A true 3D mean and one fixed word study, timed against the speech stem."""
import stage as s
import wireboats as wb
from stage import (bpy,np,forms,material,put,screen,F,line,project,depth,label,card,
                   inkline,tw,fontshape,mix,clamp,band,ramp,pulse,exp)

MIDDLE,AVERAGE=74.383333,75.373333
COINAGE=80.783333
TITLE=(640,237)
CREAM='FFF0C8'
GOLD='FFCA73'
MINT='83E7D6'

def _hull(name,role,width):
    shape='Wire boat | '+name+' | '+role
    if shape not in forms:
        data=bpy.data.curves.new(shape,'CURVE')
        data.dimensions='3D'
        data.resolution_u=1
        data.bevel_depth=width*.66
        data.bevel_resolution=0
        data.use_fill_caps=True
        data.materials.append(material())
        for group,path in wb.paths(name):
            if role!=group:
                continue
            poly=data.splines.new('POLY')
            poly.points.add(len(path)-1)
            poly.points.foreach_set('co',np.array([(*p,1.) for p in path],dtype='f4').ravel())
        forms[shape]=data
    return shape

def wires(t):
    # 13 completions. Centre speed is constant. Fade each hull before it can clip.
    if not 75.79<t<82.04:
        return
    s.layer='09  /  Thirteen wire portraits'
    pitch=166.
    crossing=round(COINAGE*s.FPS)/s.FPS
    speed=(pitch*(len(wb.NAMES)-1)+550)/(crossing-75.79)
    for i,name in enumerate(wb.NAMES):
        dx=(i-len(wb.NAMES)+1)*pitch-(t-crossing)*speed
        alpha=band(dx,-550,-404,404,550)
        if alpha<=.001:
            continue
        focus=exp(-(dx/184.)**2)
        z=1.4
        p=screen(640+dx,113,z)
        for role,(ink,width) in wb.PALETTE.items():
            shape=_hull(name,role,width)
            col=mix(ink,'FFF5CE',.28*focus)
            put(shape,shape,p,s.A,(.91+.09*focus)*z/F,col,alpha*(.65+.35*focus),.19,True)

def _example(t,at,x,root):
    # Equal baselines and point sizes on both sides of the title. A single
    # uninterrupted word with a contrasting ending, never a hyphen or divider.
    a=band(t,at-.05,at+.21,90.34,91.12)
    if a<.001:
        return
    y=TITLE[1]+21
    em=41*fontshape(root,'roman')[2]
    end_h=em/fontshape('ness','roman')[2]
    w0,w1=tw(root,41,'roman'),tw('ness',end_h,'roman')
    label('Root | '+root,root,'roman',x-w1*.5-1.5,y-20.5,41,CREAM,a)
    label('Suffix | '+root,'ness','roman',x+w0*.5+1.5,y-end_h*.5,end_h,MINT,a,.12)

def study(t):
    alpha=band(t,COINAGE-.19,COINAGE-.017,98.32,98.84)
    if alpha<.001:
        return
    s.layer='10  /  Word study'
    x,y=TITLE
    held=pulse(t,96.10,.71)
    # The whole word is one editable ink object with a fixed camera-space pose.
    card('Keystone | amber edge',x,y,366,103,16,mix('ECB563','FFF0A5',held),alpha,.56,.954)
    card('Keystone | porcelain',x,y,358,95,12,mix(CREAM,'FFF9DC',held),alpha,.07,.93)
    label('Name • boatness','boatness','roman',x,y-3,51,'142835',clamp(2*alpha),0,.89)
    aside=band(t,84.21,84.72,85.70,86.24)
    label('Aside | coinage','a made-up word','script',x,133,44,MINT,aside,.12)
    # First call attention to the common ending. The focus then switches to
    # the unusual noun in the original word, exactly where it already sits.
    a=band(t,86.04,86.34,90.31,90.92)
    if a:
        inkline('Ending | ness',644,y+32,644+144*ramp(t,86.04,86.46),y+32,4.6,'08776C',a,0,.88)
    _example(t,87.803333,241,'kind')
    _example(t,88.453333,1039,'dark')
    root=band(t,89.77,90.06,91.45,92.12)
    if root:
        inkline('Root | boat',493,y+32,493+146*ramp(t,89.77,90.16),y+32,4.6,'C07125',root,0,.88)

def average(t,points,FAR,mean):
    """Advance along the real FAR-to-mean vector at an eased screen-space speed."""
    if t<MIDDLE or t>=100.98:
        return
    s.layer='08  /  Mean • 13 boat vectors'
    progress=ramp(t,MIDDLE,AVERAGE+.125)
    opacity=ramp(t,MIDDLE,MIDDLE+.13)*(1-ramp(t,100.26,100.98))
    if opacity<=.001:
        return
    if len(points)!=13:
        raise ValueError('Expected thirteen vessel endpoints for the mean')
    z0,z1=depth(FAR),depth(mean)
    def along(k):
        return FAR.lerp(mean,k*z0/((1-k)*z1+k*z0))
    end=along(progress)
    x0,y0=project(FAR)
    x1,y1=project(mean)
    span=max(1.,((x0-x1)**2+(y0-y1)**2)**.5)
    head=min(28./span,progress*.72)
    foot=along(progress-head)
    a=depth(foot)/F
    pulse_strength=.68*pulse(t,COINAGE,.58)+.52*pulse(t,75.58,.43)+.35*pulse(t,94.48,.84)
    # A warm shaft stays distinguishable from its source directions. Its point
    # is the exact 3D average and never bobs, overshoots, or grows a second tip.
    # A narrow ink edge behind the arrow preserves the shaft against nearby vectors.
    def rear(p):
        return s.C+(p-s.C)*1.027
    line('Mean • shaft edge',rear(FAR),rear(foot),5.6*a,'0A1924',opacity,.0,flat=True)
    line('Mean • tip edge',rear(along(progress-1.055*head)),rear(along(progress+.12*head)),13.5*a,'0A1924',opacity,.0,'tip',True)
    line('Mean • shaft',FAR,along(progress-.96*head),3.8*a,mix('FFBF52','FFDF93',pulse_strength),opacity,.72,flat=True)
    line('Mean • head',foot,end,10.9*a,mix('FFCD5F','FFEFAC',pulse_strength),opacity,.68,'tip',True)
    wires(t)
    study(t)
