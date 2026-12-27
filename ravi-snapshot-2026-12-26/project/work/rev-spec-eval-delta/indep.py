"""REV-KIT-SPEC-EVAL-DELTA independent proof: own Blender-order composition (confirmed in Blender 4.3.2, bl_order),
vs v6 dump; live spec_eval vs v6; own known-bads at drawn full-size frames."""
import json, os, sys, copy, numpy as np
R0 = os.path.expanduser('~/workspace/projects/section-zero-blender'); sys.path.insert(0, R0+'/kit')
import spec_eval as E, check_expect as X
TOL = X.COMP_TOL
L = json.load(open(R0+'/unit3-build/spec/layout.json')); A = json.load(open(R0+'/unit3-build/spec/anim.json'))
v = json.load(open(R0+'/unit3-build/dump/v6.json')); NF = v['n_frames']; ix = {k:i for i,k in enumerate(v['keys'])}
mw = np.fromfile(R0+'/unit3-build/dump/v6.mw.f32','<f4').reshape(NF,len(v['keys']),3,4)
pres = np.fromfile(R0+'/unit3-build/dump/v6.pres.u8','u1').reshape(NF,len(v['keys']))
O = L['objects']
def eul(r):
    x,y,z = r; cx,sx,cy,sy,cz,sz = np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
    Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Rz@Ry@Rx
by={};st={}
for c in A['channels']:
    if c['owner_kind']=='OBJECT': by.setdefault(c['owner'],[]).append(c)
for s in A['static']:
    if s['owner_kind']=='OBJECT': st.setdefault(s['owner'],[]).append(s)
def trs_vals(n,f):
    o=O[n]; v_={'location':list(o['loc']),'rotation_euler':list(o['rot_euler']),'scale':list(o['scale'])}
    for s in st.get(n,[]):
        if s['path'] in v_: v_[s['path']][s['index']]=s['value']
    for c in by.get(n,[]):
        if c['path'] in v_: v_[c['path']][c['index']]=E.ch_value(c,f)
    fac=o.get('label_rescale')
    if fac is not None and not any(c['path']=='scale' for c in by.get(n,[])+st.get(n,[])): v_['scale']=[q*fac for q in v_['scale']]
    return v_
def basis(n,f,variant='blender'):
    t=trs_vals(n,f); d=O[n].get('delta') or {}
    dl=np.array(d.get('loc',[0,0,0]),float); dr=d.get('rot',[0,0,0]); ds=np.array(d.get('scale',[1,1,1]),float)
    loc=np.array(t['location'],float); sc=np.array(t['scale'],float); R=eul(t['rotation_euler'])
    M=np.eye(4)
    if variant=='blender': M[:3,:3]=eul(dr)@R@np.diag(sc*ds); M[:3,3]=loc+dl
    elif variant=='none': M[:3,:3]=R@np.diag(sc); M[:3,3]=loc
    elif variant=='dscale_add': M[:3,:3]=eul(dr)@R@np.diag(sc+ds-1); M[:3,3]=loc+dl
    elif variant=='dloc_local': M[:3,:3]=eul(dr)@R@np.diag(sc*ds); M[:3,3]=loc+R@(sc*dl)
    elif variant=='dscale_on_loc': M[:3,:3]=eul(dr)@R@np.diag(sc*ds); M[:3,3]=(loc+dl)*ds
    elif variant=='R_dR': M[:3,:3]=R@eul(dr)@np.diag(sc*ds); M[:3,3]=loc+dl
    return M
def world(n,f,var,who):
    o=O[n]; p=world(o['parent'],f,var,who) if o['parent'] else np.eye(4)
    return p@np.array(o['mpi'])@basis(n,f,var if (who is None or n in who) else 'blender')
delta=[n for n,o in O.items() if o.get('delta')]
def chain(n):
    c=[]
    while n: c.append(n); n=O[n]['parent']
    return c
CAM={'B033','Flash'}
dchain=sorted(n for n in O if set(chain(n))&set(delta) and not set(chain(n))&CAM)
out={'tol':TOL,'delta_objects':len(delta),'delta_chain_objects':len(dchain)}
# A. every frame, every delta-chain object: own composition and live spec_eval vs v6, drawn frames
wo=we=0.0; over_o=[]; over_e=[]; agree=0.0
for f in range(1,NF+1):
    W=E.composition_expected(L,A,f,dchain)
    for n in dchain:
        g=mw[f-1,ix[n]].astype(float); m=world(n,f,'blender',None)
        eo=np.abs(m[:3,:4]-g).max(); ee=np.abs(W[n][:3,:4]-g).max(); agree=max(agree,np.abs(m-W[n]).max())
        if pres[f-1,ix[n]]:
            wo=max(wo,eo); we=max(we,ee)
            if eo>TOL: over_o.append((f,n,eo))
            if ee>TOL: over_e.append((f,n,ee))
out['A']=dict(frames=NF,own_worst_drawn=wo,live_worst_drawn=we,own_over=len(over_o),live_over=len(over_e),own_vs_live_max=agree,first=over_e[:5])
# B. comp-bad rows
rows=json.load(open(R0+'/work/rev-c1-inputs/comp-bad.json'))
cnt=dict(rows=len(rows),cam=0,cam_fail=0,delta=0,delta_pass=0)
for r in rows:
    W=E.composition_expected(L,A,r['f'],[r['n']])[r['n']]
    e=np.abs(W[:3,3]-np.array(r['got_t'])).max()
    if set(chain(r['n']))&CAM: cnt['cam']+=1; cnt['cam_fail']+=e>TOL
    else: cnt['delta']+=1; cnt['delta_pass']+=e<=TOL
out['B']=cnt
# C. known-bads at drawn full-size frames, per delta object
kb=[]
for n in delta:
    kids=[k for k in dchain if n in chain(k)]
    sc=[(np.linalg.norm(mw[f-1,ix[n]][:3,0]) if pres[f-1,ix[n]] else -1, f) for f in range(1,NF+1)]
    s,fd=max(sc)
    for var in ('none','dscale_add','dloc_local','dscale_on_loc'):
        e=max(np.abs(world(k,fd,var,{n})[:3,:4]-mw[fd-1,ix[k]]).max() for k in kids)
        kb.append((n,fd,round(float(s),4),var,float(e),bool(e>TOL)))
out['C_known_bads']=kb
out['C_caught']=sum(k[5] for k in kb); out['C_total']=len(kb)
out['C_blind']=[k for k in kb if not k[5]]
json.dump(out,open('indep.json','w'),indent=1,default=float)
print(json.dumps({k:v for k,v in out.items() if k!='C_known_bads'},indent=1,default=float))
