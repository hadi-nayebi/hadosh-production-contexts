from pathlib import Path as P
import json,zipfile,hashlib,sys
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
out=P('out5');out.mkdir(exist_ok=True)
def pack(k,files):
 f=out/('Direction-Chapter-02-R5-'+k+'.zip')
 assert len(set(files))==len(files)
 with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as z:
  data=''
  for name in files:
   z.write(name);data+=f'{sha(P(name))}  {name}\n'
  z.writestr('SHA256-'+k+'-R5.txt',data)
 with zipfile.ZipFile(f) as z:assert not z.testzip()
 print(f,len(files),f.stat().st_size,sha(f),flush=True)
scene='START-R5.md final5/Chapter-2.blend final5/cues.json final5/Chapter-2.txt final5/Comparison.md final5/Narration.txt final5/sound/Chapter.flac r2/art/Studio.blend r2/art/grid.blend r3/FONTS.md r3/open_camera.py r3/paint.cc r3/project.py r3/camera/glass.cc r3/camera/glass.inc windows5.sh render_all5.sh join5.py inspect_movie5.py geometry5.py timeline5.py inspect5.py r4data.py r2/motion/measurements.json'.split()
scene+=['final5/qa/'+i for i in 'geometry.json scene.json bed.json mix.json reading.json groups.json study.json'.split()]
if 'Proof' not in sys.argv:scene+=['final5/qa/'+i for i in 'assembly.json movie.json pictures.sha256 listening.jpg relocated.json'.split()]
build='rebuild5.sh rev/Chapter-2.blend rev/sound/Passage.flac rev/sound/Voice.flac rev/cues4.json r3/sound/Voice-A.flac r3/sound/cues-A.csv r2/sound/media/Bed.flac prior5/sound/media/Workshop.mp3 r2/animate.py r2/arrows.py r2/motion/__init__.py layout4.py samples4.py transfer4.py revise4.py script3.py audio4.py materials.py chapter5.py visual5.py wood5.py mix5.py makebed5.py score5.py analysis5.py pack5.py'.split()
build+=[str(i) for i in sorted(P('r2/motion').glob('*.json')) if i.name!='measurements.json']
build+=[str(i)for i in sorted(P('final5/takes').glob('*')) if i.suffix in ('.json','.wav')]
stems='final5/sound/Voice.flac final5/sound/Bed.flac'.split()
for k,files in zip(['Build','Sound','Scene'],[build,stems,scene]):
 if len(sys.argv)==1 or k in sys.argv:pack(k,files)
