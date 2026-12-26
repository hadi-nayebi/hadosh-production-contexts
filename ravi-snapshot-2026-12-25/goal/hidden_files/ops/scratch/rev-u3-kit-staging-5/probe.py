import os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/kit-staging'))
import world_sizing as W, arrow_seat as A
SD=0.014; hl,hb=A.standard_head(SD); FULL=[hb,hb,hl]
def ov(t,f=.612,m='shrink'): return {'factor':f,'mode':m,'source':'world_overlap','timing':t}
def sm(t): return t*t*(3-2*t)
def kk(a,b,c,rp=20):
    def k(f):
        if f<a or f>b: return 1.0
        if f<a+rp: return 1-(1-c)*sm((f-a)/rp)
        if f<=b-rp: return c
        return c+(1-c)*sm((f-(b-rp))/rp)
    return k
def wrec(rest,kf,spans,o,sd=SD,length=None,life=(10,199)):
    dims={f:[rest[i]*kf(f) for i in range(3)] for f in range(life[0],life[1]+1)}
    r={'name':'Head | houseboat','sizing':'world','life':life,'fcurves':['scale'] if spans else [],'dims':dims,
       'size_spans':spans,'overlap':o,'shaft_d':sd,'scale_keys':{f:[kf(f)]*3 for f in dims} if spans else None}
    if length is not None: r['length']=length
    return r
def seat(lf,o,sd=SD,length=None):
    h,b=A.standard_head(sd,length)
    r={'id':'houseboat','shaft_d':sd,'head_len':h*lf,'head_base_d':b*lf,'surface_z':.086,'axis_z':.086+b*lf/2,'overlap':o}
    if length is not None: r['length']=length
    return r
SP=lambda a,b:{'kind':'overlap','first':a,'last':b,'world_overlap':True}
res=[]
def case(n,holes,detail): res.append(holes); print(('HOLE ' if holes else 'ok   ')+n+'  -> '+str(detail)[:220])
# P1 world shaft_d scaled x0.612: world thinks standard is x0.612 head, so settled x0.612 + episode -> x0.375 true
s612=[x*.612 for x in FULL]
ra=A.check_arrow(seat(.612,ov('static'))); rw=W.check_world_sizing(wrec(s612,kk(30,79,.612),[SP(30,79)],ov('episode'),sd=SD*.612))
case('P1 records disagree on shaft_d+timing (seat static SD, world episode SD*0.612): x0.375 true min passes both', ra==[] and rw==[], ra+rw)
# P1b same timing, world shaft_d scaled
ra=A.check_arrow(seat(1.0,ov('episode'))); rw=W.check_world_sizing(wrec(s612,kk(30,79,.612),[SP(30,79)],ov('episode'),sd=SD*.612))
case('P1b both episode, seat std head, world settled x0.612 via shaft_d x0.612', ra==[] and rw==[], ra+rw)
# P2 length clamp: world record length so 0.35*L = 0.612*8.5*SD
L=0.612*8.5*SD/0.35
h2,b2=A.standard_head(SD,L)
rw=W.check_world_sizing(wrec([b2,b2,h2],kk(30,79,.612),[SP(30,79)],ov('episode'),length=L))
ra=A.check_arrow(seat(.612,ov('static')))
case('P2 world length clamps standard to x%.3f; seat static x0.612 (no length)'%(h2/hl), ra==[] and rw==[], ra+rw)
# P3 same record values in both (the honest pair) at 0.904 double
for t in ('static','episode'):
    ra=A.check_arrow(seat(.904,ov(t,.904))); rw=W.check_world_sizing(wrec([x*.904 for x in FULL],kk(30,79,.904),[SP(30,79)],ov(t,.904)))
    case('P3 x0.904 double, timing %s'%t, ra==[] and rw==[], ra+rw)
# P4 tolerance stack: settled at 0.98 std, episode at factor
ra=A.check_arrow(seat(.98,ov('episode'))); rw=W.check_world_sizing(wrec([x*.98 for x in FULL],kk(30,79,.612),[SP(30,79)],ov('episode')))
case('P4 settled 0.98 std (inside 2%%), episode x0.612 -> min %.3f of std (not double)'%(.98*.612), False, ra+rw)
# P5 multi-span episode, second span at different factor
def k2(f): return kk(30,79,.612)(f)*kk(120,169,.375/.612*1.0 if False else .612)(f)
rw=W.check_world_sizing(wrec(FULL,k2,[SP(30,79),SP(120,169)],ov('episode')))
case('P5 two episodes x0.612 each (honest) passes', rw!=[], rw)
def k3(f): return kk(30,79,.612)(f) if f<100 else kk(120,169,.375)(f)
rw=W.check_world_sizing(wrec(FULL,k3,[SP(30,79),SP(120,169)],ov('episode')))
case('P5b second episode at x0.375 refused', rw==[], rw)
# P6 overlapping spans nested/adjacent stacking the factor
def k4(f): return kk(30,79,.612)(f)*kk(60,119,.612)(f)
rw=W.check_world_sizing(wrec(FULL,k4,[SP(30,79),SP(80,119)],ov('episode')))
case('P6 two spans whose shrinks multiply (x0.375 at overlap)', rw==[], rw)
# P7 static with entrance span only (no overlap span) passes; static with scale animated undeclared
rw=W.check_world_sizing(wrec(s612,lambda f:1.0,[],ov('static')))
case('P7 static, no span, settled x0.612 passes', rw!=[], rw)
# P8 thinner episode tied
th=lambda f: kk(30,79,.612)(f)
d={f:[hb*th(f),hb*th(f),hl] for f in range(10,200)}
r=wrec(FULL,lambda f:1.0,[SP(30,79)],ov('episode',m='thinner')); r['dims']=d; r['fcurves']=['scale']; r['scale_keys']={f:[th(f),th(f),1.0] for f in d}
rw=W.check_world_sizing(r); case('P8 thinner episode honest passes', rw!=[], rw)
# P9 world record with overlap dict but timing omitted -> named
o=ov('episode'); del o['timing']; rw=W.check_world_sizing(wrec(FULL,kk(30,79,.612),[SP(30,79)],o)); case('P9 timing missing named', not any('timing' in x for x in rw), rw)
# P10 world record overlap None, seat record static x0.612 (declaration in one record only)
rw=W.check_world_sizing(wrec(s612,lambda f:1.0,[],None)); ra=A.check_arrow(seat(.612,ov('static')))
case('P10 world undeclared settled x0.612 + seat static x0.612 (consistent physical head, no double)', False, ra+rw)
print('holes',sum(res),'of',len(res))
