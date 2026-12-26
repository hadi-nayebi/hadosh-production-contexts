"""U3-HUB-HEIGHT measurement from the accepted v6 dump (plain Python, vectorised; read-only)."""
import json,numpy as np,sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); U3=os.path.dirname(HERE); D=os.path.join(U3,'dump')+'/'
sys.path.insert(0,os.path.join(os.path.dirname(U3),'kit')); import arrows as A
v=json.load(open(D+'v6.json')); ix={k:i for i,k in enumerate(v['keys'])}
mw=np.memmap(D+'v6.mw.f32',dtype='<f4',mode='r',shape=(4084,1766,12)); pres=np.memmap(D+'v6.pres.u8',dtype='u1',mode='r',shape=(4084,1766))
g=json.load(open(D+'geom-v6.json')); d=json.load(open(D+'dump-v6.json'))
ch={}
for o in d['objects']: ch.setdefault(o['parent'],[]).append(o['name'])
def col(n): return np.asarray(mw[:,ix[n],:],float).reshape(4084,3,4)
def visv(n,Mc): return (np.asarray(pres[:,ix[n]])>0)&(np.linalg.norm(Mc[:,:,:3],axis=1).max(axis=1)>1e-3)
R={}
tray='B008 | Tray • fluted stoneware'; T=col(tray)
R['tray']=dict(world_z=sorted(set(np.round(T[:,2,3],6).tolist())), xy=T[0,:2,3].tolist(), rot_scale_identity=bool(np.allclose(T[:,:,:3],np.eye(3))))
S=g['surfaces'][tray]; V=np.array(S['verts']); ring=[V[r*40:(r+1)*40] for r in range(len(V)//40)]
R['tray']['rings']=[[float(r[:,2].min()),float(r[:,2].max()),float(np.abs(r[:,0]).max()),float(np.abs(r[:,1]).max())] for r in ring]
caps=[p for p in S['polys'] if len(p)!=4]; R['tray']['caps']=[[min(p),max(p),float(V[p,2].min()),float(V[p,2].max())] for p in caps]
for n in ['03.02   /   Size and history • origin','03.03   /   Place the boats • origin','03.04   /   Direction and comparison • origin','Grid • size and history','Grid • divisions']:
    C=col(n); R.setdefault('origins',{})[n]=sorted(set(map(tuple,np.round(C[:,:,3],6).tolist())))
boats=sorted(k.split('| ',1)[1] for k in ix if k.startswith('Shaft | '))
out={}
for b in boats:
    sh='Shaft | '+b; hd='Head | '+b; ah=[c for c in ch.get(hd,[]) if c.startswith('Arrowhead')]; assert len(ah)==1,(b,ah); ah=ah[0]
    Sc=col(sh); Hc=col(ah); m=visv(sh,Sc)&visv(ah,Hc); fr=np.nonzero(m)[0]+1
    mb=g['meshes'][sh]['evaluated']; hb=g['meshes'][ah]['evaluated']
    Sv=Sc[m]; Hv=Hc[m]
    e0=Sv[:,:,3]+Sv[:,:,2]*mb['bbox_min'][2]; e1=Sv[:,:,3]+Sv[:,:,2]*mb['bbox_max'][2]
    tip=Hv[:,:,3]+Hv[:,:,2]*hb['bbox_max'][2]; base=Hv[:,:,3]+Hv[:,:,2]*hb['bbox_min'][2]
    use1=np.linalg.norm(e1-tip,axis=1)>np.linalg.norm(e0-tip,axis=1); tail=np.where(use1[:,None],e1,e0)
    sd=2*mb['bbox_max'][0]*np.linalg.norm(Sv[:,:,0],axis=1); hr=hb['bbox_max'][0]*np.linalg.norm(Hv[:,:,0],axis=1)
    L=np.linalg.norm(tip-tail,axis=1); axz=np.abs((tip-tail)[:,2])/L
    full=hr>=0.999*hr.max()
    out[b]=dict(arrowhead=ah,frames=[int(fr[0]),int(fr[-1])],n=int(len(fr)),shaft_d=sorted(set(np.round(sd,6).tolist())),
      head_r_full=float(hr.max()), head_len_full=float(hb['bbox_max'][2]-hb['bbox_min'][2]), mesh_head_r=float(hb['bbox_max'][0]),
      len_full=[float(L[full].min()),float(L[full].max())], tail_xy_off_max=float(np.linalg.norm(tail[:,:2]-np.array([0.1,-0.58]),axis=1).max()),
      tail_z=sorted(set(np.round(tail[:,2],5).tolist())), axis_tilt_max=float(axz.max()),
      tip_xy_local_absmax=[float(np.abs(tip[:,0]-0.1).max()),float(np.abs(tip[:,1]+0.58).max())],
      base_xy_local_absmax=[float(np.abs(base[:,0]-0.1).max()),float(np.abs(base[:,1]+0.58).max())])
    sdm=float(np.max(sd)); hl,hbd=A.head_dims(sdm, float(L[full].min())); out[b]['std_head_len_r_at_min_len']=[hl,hbd/2]
R['boats']=out
# history cue arrows
for rh in ['B023 | Read history','B023 | Read history.001']:
    kids=ch[rh]; Rc=col(rh); m=visv(rh,Rc); fr=np.nonzero(m)[0]+1
    info=dict(children=kids,frames=[int(fr[0]),int(fr[-1])] if len(fr) else None, start_world=sorted(set(map(tuple,np.round(Rc[m][:,:,3],5).tolist()))))
    for k in kids:
        if k in g['meshes']: info[k+'.bbox']=[g['meshes'][k]['evaluated']['bbox_min'],g['meshes'][k]['evaluated']['bbox_max']]
        Kc=col(k); mk=m&visv(k,Kc)
        if mk.any(): info[k+'.world_scale_full']=np.round(np.linalg.norm(Kc[mk][:,:,:3],axis=1).max(axis=0),5).tolist(); info[k+'.loc']=sorted(set(map(tuple,np.round(Kc[mk][:,:,3],4).tolist())))[:3]
    R.setdefault('history',{})[rh]=info
# co-presence: history arrows vs boat arrows
hist=np.zeros(4084,bool)
for rh in ['B023 | Read history','B023 | Read history.001']: hist|=visv(rh,col(rh))
anyb=np.zeros(4084,bool)
for b in boats: anyb|=visv('Shaft | '+b,col('Shaft | '+b))
gd=visv('Grid • divisions',col('Grid • divisions'))
R['copresence']=dict(history_and_boats=int((hist&anyb).sum()), history_frames=int(hist.sum()), grid_and_history=int((hist&gd).sum()), grid_frames=[int(np.nonzero(gd)[0][0]+1),int(np.nonzero(gd)[0][-1]+1)])
json.dump(R,open(os.path.join(HERE,'measure.json'),'w'),indent=1)
print(json.dumps(R,default=float)[:6000])
