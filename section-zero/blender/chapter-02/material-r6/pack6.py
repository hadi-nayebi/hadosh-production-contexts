from pathlib import Path as P
import json,zipfile,hashlib,sys
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=P('out6');out.mkdir(exist_ok=True)
def pack(k,files):
 f=out/('Direction-Chapter-02-R6-'+k+'.zip')
 assert len(set(files))==len(files)
 with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as z:
  data=''
  for name in files:
   z.write(name);data+=f'{sha(P(name))}  {name}\n'
  z.writestr('SHA256-'+k+'-R6.txt',data)
 with zipfile.ZipFile(f) as z:assert not z.testzip()
 print(f,len(files),f.stat().st_size,sha(f),flush=True)
scene='START-R6.md final6/Chapter-2.blend final6/cues.json final6/Chapter-2.txt final6/Comparison.md final6/Narration.txt final6/sound/Chapter.flac r2/art/Studio.blend r2/art/grid.blend r3/FONTS.md r3/open_camera.py r3/paint.cc r3/project.py r3/camera/glass.cc r3/camera/glass.inc windows6.sh render_all6.sh join6.py inspect_movie6.py geometry6.py timeline5.py inspect6.py r4data.py map6.py proof6.py layout4.py r2/motion/__init__.py'.split()
scene+=[str(i)for i in sorted(P('r2/motion').glob('*.json'))]
scene+=['final6/qa/'+i for i in 'geometry.json scene.json bed.json mix.json reading.json partition.json study.json'.split()]
if 'Proof' not in sys.argv:scene+=['final6/qa/'+i for i in 'assembly.json movie.json pictures.sha256 isolation.json scope.json motion.json excerpt.json listening.jpg relocated.json'.split()]
build='rebuild6.sh verify6.sh study6.sh final5/Chapter-2.blend final5/sound/Chapter.flac final5/sound/Voice.flac final5/sound/Bed.flac final5/cues.json final5/Chapter-2.txt final5/qa/assembly.json final5/qa/pictures.sha256 r2/animate.py r2/arrows.py samples4.py revise4.py script3.py audio4.py materials.py chapter6.py voice6.py illustrate6.py stage6.py wall6.py mix6.py isolate6.py pack6.py env scope6.py motioncheck6.py proofmovie6.py excerpts6.sh check_rebuild6.py'.split()
build+=[str(i) for i in sorted(P('final6/takes').glob('*')) if i.suffix in ('.json','.wav')]
stems='final6/sound/Voice.flac final6/sound/Bed.flac'.split()
for k,files in zip(['Build','Sound','Scene'],[build,stems,scene]):
 if len(sys.argv)==1 or k in sys.argv:pack(k,files)
