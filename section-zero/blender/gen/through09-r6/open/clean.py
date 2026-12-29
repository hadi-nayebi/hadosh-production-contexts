"""R6 integration. Work on copies of the camera scenes, preserving placement marks and true origins."""
import bpy,sys,os,json,time,math,hashlib
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as view
from pathlib import Path
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from reprint import remove
from boundary import blind,restrict
s=bpy.context.scene;u=3 if s.frame_end==4084 else 4;r=s.render
jobs=json.load(open(root/f'jobs{u}.json'))
frames=jobs['poses']
out=Path(os.getenv('RENDER_ROOT',str(root)))/f'render{u}';out.mkdir(parents=True,exist_ok=True)
camera_pins=remove(s)
if u==3:
 row=json.load(open(root/'early3.json'))
 for i in [43,44,46,47,49,50,62,63,65,66]:
  o=s.objects[f'Porcelain pin.{i:03d}']
  assert o.parent.name.startswith('B022 | Pin ')
  start=min(int(f) for f in row if o.name in row[f])
  for path in ('visible_camera','visible_diffuse','visible_shadow','visible_glossy','visible_transmission','visible_volume_scatter'):
   setattr(o,path,True);o.keyframe_insert(path,frame=start-1)
   setattr(o,path,False);o.keyframe_insert(path,frame=start)
  print('Stand to arrow',o.name,start,flush=True)
exp='B033' if u==3 else 'B040'
old=next(i for i in bpy.data.images if i.name.startswith(exp))
asset=root/(exp+'.png')
pic=bpy.data.images.load(str(asset),check_existing=False);pic.pack();pic.filepath='//../../'+asset.name
assert pic.packed_file and bytes(pic.packed_file.data)==asset.read_bytes()
old.user_remap(pic);bpy.data.images.remove(old)
pic.name=exp+' | Clean map';s[exp+' exposure sha256']=hashlib.sha256(asset.read_bytes()).hexdigest()
s[f'unit{u}_exposure']=pic.name
if os.getenv('WRITE_NATIVE','no')=='yes':
 s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(root/f'Chapter-1/out/0{u}-replay.blend'),compress=True,relative_remap=False,copy=True)
if os.getenv('NATIVE_ONLY','no')=='yes':frames={}
r.threads_mode='FIXED';r.threads=int(os.getenv('THREADS','2'));r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.resolution_percentage=75;r.image_settings.compression=26
r.use_sequencer=False;r.use_persistent_data=True;r.use_border=r.use_crop_to_border=True
s.cycles.samples=4;s.cycles.use_denoising=False
m=blind(s)
def aperture(f):
 s.frame_set(f)
 meta=frames[str(f)]
 pts=meta['points']
 # Include the old pin shadow footprint as well as the mesh in the conform.
 if u==4 and f<=18:pts=[[x,y,z+5.0] for x,y,z in pts]
 assert all(not pin.visible_camera and not pin.visible_shadow for pin in camera_pins)
 regions=[(x,y,math.ceil(z*1.25+12)) for x,y,z in pts]
 paper=None
 if meta['exposure']:
  papername='Photo | Full frame' if u==4 else json.load(open(root/'Chapter-1/unit3-build/layout.json'))['shutter']['paper']
  ob=s.objects[papername]
  coords=[view(s,s.camera,ob.matrix_world@Vector(p)) for p in ob.bound_box]
  p=[(p.x*960,(1-p.y)*540) for p in coords]
  l,t=[min(c) for c in zip(*p)];g,b=[max(c) for c in zip(*p)]
  paper=[round(l),round(t),round(g),round(b)]
  for xx in range(round(l),round(g)+30,30):
   for yy in range(round(t),round(b)+30,30):regions.append((xx,yy,27))
 restrict(s,regions,960,540,m)
 x0=max(0,int(min(x-q for x,y,q in regions)));x1=min(960,int(max(x+q for x,y,q in regions))+1)
 y0=max(0,int(min(y-q for x,y,q in regions)));y1=min(540,int(max(y+q for x,y,q in regions))+1)
 r.border_min_x=(x0+.015)/960;r.border_max_x=min(1,(x1+.015)/960)
 r.border_min_y=(540-y1+.015)/540;r.border_max_y=min(1,(540-y0+.015)/540)
 return dict(x=x0,y=y0,frame=f,points=pts,paper=paper,w=x1-x0,h=y1-y0)
pilot=([2964,2751,1561,2221,2981,3712] if u==3 else [811,951,1350,102,254,1850,741,431,1])
order=sorted(set(int(k) for k in frames))
special=list(dict.fromkeys(min(order,key=lambda g:abs(g-v)) for v in pilot)) if order else []
if os.getenv('TEST_ONLY')!='1':special.extend(f for f in order if f not in special)
if os.getenv('ONLY_POSES'):
 special=list(map(int,os.environ['ONLY_POSES'].split()))
 assert set(special)<=set(order)
for j,f in enumerate(special):
 dst=out/f'{f:04d}.png'
 if dst.is_file() or dst.with_suffix('.npz').is_file():continue
 t=time.time()
 data=aperture(f)
 dest=dst.with_suffix('.part.png')
 r.filepath=str(dest)
 assert 'FINISHED' in bpy.ops.render.render(write_still=True)
 with dest.open('rb') as h:h=h.read(24)
 assert [int.from_bytes(h[k:k+4],'big') for k in (16,20)]==[data['w'],data['h']]
 dst.with_suffix('.json').write_text(json.dumps(data));dest.replace(dst)
 print('TAKE',u,f,j+1,len(order),round(time.time()-t,2),data['paper'],flush=True)
