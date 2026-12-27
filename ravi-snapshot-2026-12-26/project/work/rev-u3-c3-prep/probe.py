import json,math,os,shutil,subprocess,sys
import numpy as np
P='/home/hatch/workspace/projects/section-zero-blender'; os.chdir(P)
h=json.load(open('unit3-build/dump/v6.json')); keys=h['keys']; idx={k:i for i,k in enumerate(keys)}
mw=np.memmap('unit3-build/dump/v6.mw.f32',dtype='<f4',mode='r').reshape(h['n_frames'],len(keys),3,4)
pres=np.memmap('unit3-build/dump/v6.pres.u8',dtype=np.uint8,mode='r').reshape(h['n_frames'],len(keys))
sdna=json.load(open('unit3-build/dump/sdna-v6.json'))
objs=sdna['objects']
par={n:o.get('parent') for n,o in objs.items()}
exp={'Arrowhead.%03d'%i:b for i,b in enumerate(['galleon','yacht','runabout','canoe','kayak','coracle','longship','trireme','carrack','hovercraft','houseboat','speedboat'],2)}
print('parentage exact:',all(par.get(k)=='Head | '+v for k,v in exp.items()),[(k,par.get(k)) for k in exp])
ar={e['id']:e for e in json.load(open('unit3-build/spec/arrows.json'))['map_arrows']['items']}
for b,e in ar.items():
 M=np.asarray(mw[:,idx['Shaft | '+b]],dtype=np.float64)
 z=np.linalg.norm(M[:,:3,2],axis=1); drawn=(pres[:,idx['Shaft | '+b]]==1)&(np.linalg.norm(M[:,:3,0],axis=1)>1e-3)
 print(b,'first',int(np.argmax(drawn))+1,'len spec %.9f maxZ %.9f diff %.2e'%(e['length'],z.max(),abs(z.max()-e['length'])))
# head mesh dims
for n in ('Arrowhead.002','Arrowhead.005','Arrowhead.006'):
 o=objs[n]; mesh=sdna['meshes'].get(o['data'],{}); print(n,'data',o['data'],'mesh dims',mesh.get('dims') or mesh.get('dimensions') or list(mesh)[:8])
# cut stillness: max matrix diff over drawn-in-either
def drawnmask(f):
 M=np.asarray(mw[f-1],dtype=np.float64); sc=np.linalg.norm(M[:,:3,:3],axis=1).max(axis=1)
 return (pres[f-1]==1)&(sc>1e-3)
for a in (1300,1301,1302,1303,1304,1305):
 m=drawnmask(a)|drawnmask(a+1)
 d=np.abs(np.asarray(mw[a],dtype=np.float64)-np.asarray(mw[a-1],dtype=np.float64))[m].max()
 print('diff %d->%d drawn-max %.3e'%(a,a+1,d))
# camera tip margins C3: focal 35, sensor 36mm wide, 1280x720
bm={b['boat']:b for b in json.load(open('unit3-build/spec/boats_map.json'))['boats']}
hub=json.load(open('unit3-build/spec/sets.json'))['grid']['instance']['origin']
cam=idx[[k for k in keys if k.startswith('Camera')][0]]
worst=(1e9,None)
for b,e in ar.items():
 ang=math.radians(bm[b]['angle_deg']); tip=np.array([hub[0]+e['length']*math.cos(ang),hub[1]+e['length']*math.sin(ang),hub[2],1.0])
 M=np.asarray(mw[:,idx['Shaft | '+b]],dtype=np.float64); drawn=(pres[:,idx['Shaft | '+b]]==1)&(np.linalg.norm(M[:,:3,0],axis=1)>1e-3)
 for f in range(1303,2189):
  if not drawn[f-1]: continue
  C=np.vstack([np.asarray(mw[f-1,cam],dtype=np.float64),[0,0,0,1]])
  v=np.linalg.inv(C)@tip
  if v[2]>=-1e-9: print('BEHIND',b,f); continue
  x=640+ (35/36*1280)*v[0]/-v[2]; y=360-(35/36*1280)*v[1]/-v[2]
  m=min(x,1280-x,y,720-y)
  if m<worst[0]: worst=(m,(b,f,round(x),round(y)))
print('C3 tip worst margin px %.1f'%worst[0],worst[1])
# plants: duplicate mapping, unknown boat, conflict, unmapped drawn (rename in synth copy header? use compare copy edits)
W='work/rev-u3-c3-prep'; SYN='work/u3-c3-map-arrows-prep/synth'
def run(script,tag):
 out=f'{W}/{tag}.json'; r=subprocess.run([sys.executable,script,SYN,'--gen','gen','--ref','unit3-build/dump/v6','--out',out],capture_output=True,text=True)
 p=json.load(open(out)) if os.path.exists(out) else {}
 return r.returncode,[f[2] for f in p.get('fails',[])]
def variant(tag,old,new,spec_edit=None):
 root=f'{W}/{tag}'; shutil.rmtree(root,ignore_errors=True); os.makedirs(root+'/unit3-build')
 s=open('unit3-build/compare_gen_u3.py').read(); assert old in s,tag
 open(root+'/unit3-build/compare_gen_u3.py','w').write(s.replace(old,new,1))
 if spec_edit:
  shutil.copytree('unit3-build/spec',root+'/unit3-build/spec',ignore=shutil.ignore_patterns('__pycache__')); spec_edit(root+'/unit3-build/spec')
 else: os.symlink(os.path.abspath('unit3-build/spec'),root+'/unit3-build/spec')
 return root+'/unit3-build/compare_gen_u3.py'
print('dup mapping (canoe->galleon):',run(variant('dup',"'Arrowhead.005': 'Arrowhead | canoe'","'Arrowhead.005': 'Arrowhead | galleon'"),'dup'))
print('unknown boat:',run(variant('unk',"'Arrowhead.005': 'Arrowhead | canoe'","'Arrowhead.005': 'Arrowhead | dinghy'"),'unk'))
def conflict(spec):
 d=json.load(open(spec+'/intended-differences.json'))
 d['built_names']={'Arrowhead.005':'Arrowhead | kayak'}
 json.dump(d,open(spec+'/intended-differences.json','w'))
# does compare read built_names from differences entries? check shape first in main code via grep outside
print('conflict plant:',run(variant('conf',"'Arrowhead.005': 'Arrowhead | canoe'","'Arrowhead.005': 'Arrowhead | canoe'",conflict),'conf'))
