"""REV-U2-FLIGHT-APEX-2 independent probe: own composition/projection from live
spec, FIX1 keys dump for landing/bounce, depth-corrected element top."""
import copy, json, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT,'kit')); sys.path.insert(0, os.path.join(ROOT,'unit2-build'))
import sparse_keys as S, flight_apex as FA
P=lambda *a: os.path.join(ROOT,*a)
lay=json.load(open(P('unit2-build/spec/layout.json')))['objects']
anim=json.load(open(P('unit2-build/spec/anim.json')))
camd=json.load(open(P('unit2-build/spec/camera.json')))
intended=json.load(open(P('unit2-build/spec/intended-differences.json')))
chan={}
for c in anim['channels']: chan.setdefault(c['owner'],{})[(c['path'],c['index'])]=c['keys']
def val(o,p,i,f,d):
 k=chan.get(o,{}).get((p,i)); return S.eval_fcurve(k,f,'CONSTANT') if k else d
def rot(e):
 x,y,z=e
 Rx=np.array([[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]])
 Ry=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]])
 Rz=np.array([[np.cos(z),-np.sin(z),0],[np.sin(z),np.cos(z),0],[0,0,1]])
 return Rz@Ry@Rx
def world(n,f):
 o=lay[n]
 loc=[val(n,'location',i,f,o['loc'][i]) for i in range(3)]
 eul=[val(n,'rotation_euler',i,f,o['rot_euler'][i]) for i in range(3)]
 scl=[val(n,'scale',i,f,o['scale'][i]) for i in range(3)]
 M=np.eye(4); M[:3,:3]=rot(eul)@np.diag(scl); M[:3,3]=loc
 return world(o['parent'],f)@np.array(o['mpi'],float)@M if o.get('parent') else M
def project(pts,f):
 M=world(camd['object'],f); R=M[:3,:3]/np.linalg.norm(M[:3,:3],axis=0)
 fpx=camd['data']['lens']/camd['data']['sensor']*1280; out=[]
 for p in pts:
  rel=(np.asarray(p,float)-M[:3,3])@R
  out.append([640+fpx*rel[0]/-rel[2],360-fpx*rel[1]/-rel[2],-rel[2]])
 return np.array(out)
def desc(n):
 out=[]
 for k,v in lay.items():
  if v.get('parent')==n: out.append(k); out+=desc(k)
 return out
keys=json.load(open(P('unit2-build/dump/keys-FIX1.json')))
def fixkeys(c):
 return next(fc['keys'] for a,fcs in keys['actions'].items() if a==c['action']
             for fc in fcs if fc['path']==c['path'] and fc['index']==c['index'])
for fl in FA.FLIGHTS:
 L,C,o=fl['launch'],fl['land'],fl['owner']; fr=list(range(L,C+1))
 pts=np.array([world(o,f)[:3,3] for f in fr])
 xy=np.array([project([p],f)[0] for p,f in zip(pts,fr)])
 sc=np.array([val(o,'scale',0,f,1.0) for f in fr])
 top=xy[:,1]-fl['head_px']*sc*(xy[-1,2]/xy[:,2])
 apex=int(xy[:,1].argmin())
 worst=0.0; movers=[o]+[c['owner'] for c in fl.get('companions',[])]
 for mv in movers:
  for c in anim['channels']:
   if c['owner']!=mv or c['path'] not in ('location','scale'): continue
   fk=fixkeys(c)
   for f in range(C,C+41):
    worst=max(worst,abs(S.eval_fcurve(c['keys'],f,'CONSTANT')-S.eval_fcurve(fk,f,'CONSTANT')))
 print('%s launch_px(%.1f,%.1f) origin_world %s rise %.1f apex_i %d top_min %.1f@f%d scale %.3f/%.3f '
       'land+bounce_maxdiff %.3g movers %s' % (fl['row'],xy[0,0],xy[0,1],
       np.round(pts[0],3),xy[0,1]-xy[:,1].min(),apex,top.min(),fr[int(top.argmin())],
       sc[0],sc[apex],worst,movers))
# companion plaque offset preserved at launch/land (world)
for f in (110,117,126):
 a=world('ID | print galleon',f)[:3,3]; b=world('ID | galleon plaque',f)[:3,3]
 print('plaque offset f%d'%f, np.round(b-a,5), 'scales', [round(val(n,'scale',0,f,1),3) for n in ('ID | print galleon','ID | galleon plaque')])
# dictionary subtree screen bbox (origins only, approx) at tall launches
for f in (721,1561):
 names=[n for n in lay if n.startswith(('Dictionary','Cover |','Binding'))]
 xy=project([world(n,f)[:3,3] for n in names],f)
 print('dictionary origins bbox f%d x[%.0f,%.0f] y[%.0f,%.0f] n=%d'%(f,xy[:,0].min(),xy[:,0].max(),xy[:,1].min(),xy[:,1].max(),len(names)))
# yacht overlap: galleon element box (origin x-range proxy +-90px, top=head, bottom origin+10)
yacht=['Rank | yacht']+desc('Rank | yacht')
yxy=project([world(n,1577)[:3,3] for n in yacht],1577)
box=(yxy[:,0].min()-70,yxy[:,0].max()+70,yxy[:,1].min()-70,yxy[:,1].max()+70)
print('yacht proxy box x[%.0f,%.0f] y[%.0f,%.0f] yacht_z %.3f'%(box[0],box[1],box[2],box[3],world('Rank | yacht',1577)[2,3]))
for f in range(1561,1578):
 p=world('Rank | galleon',f)[:3,3]; xy=project([p],f)[0]; s=val('Rank | galleon','scale',0,f,1)
 print(' f%d gal_px(%.0f,%.0f) top %.0f z %.3f scale %.2f x_in_box %s origin_y_in_box %s'%(
  f,xy[0],xy[1],xy[1]-197*s, p[2],s, box[0]<=xy[0]<=box[1], box[2]<=xy[1]<=box[3]))
# intended entry equals FA data; apply idempotent on a copy
ent=[e for e in intended['differences'] if e.get('id')=='U2-FLIGHT-APEX']
print('intended entries',len(ent),'flights match FA', ent and ent[0]['flights']==FA.intended_entry()['flights'])
a2=copy.deepcopy(anim); FA.apply_anim(a2)
print('apply_anim idempotent (channels equal)', a2['channels']==anim['channels'])

# companion rigidity: offset should be rest_offset x grow (v1 fly(): centre+off*kfac)
rest=world('ID | galleon plaque',126)[:3,3]-world('ID | print galleon',126)[:3,3]
print('rest offset',np.round(rest,5))
for f in range(110,127):
 off=world('ID | galleon plaque',f)[:3,3]-world('ID | print galleon',f)[:3,3]
 g=val('ID | print galleon','scale',0,f,1)
 err=off-rest*g
 px=project([world('ID | galleon plaque',f)[:3,3],world('ID | galleon plaque',f)[:3,3]-err],f)
 print(' f%d grow %.3f offset_y %.4f rigid_y %.4f err_u %.4f err_px %.1f'%(f,g,off[1],rest[1]*g,abs(err[1]),abs(px[0,1]-px[1,1])))
