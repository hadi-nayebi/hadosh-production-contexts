import json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
PROJ=Path(__file__).resolve().parents[2]; SRC=PROJ/'unit4-build/dump'; INV=PROJ/'work/u4-spec-fill-inventory/inventory.py'
def run(mut):
 with tempfile.TemporaryDirectory(dir=PROJ/'work/rev-u4-spec-fill-inventory') as td:
  td=Path(td)
  for f in SRC.iterdir():
   if f.suffix=='.json': shutil.copyfile(f,td/f.name)
   else: os.symlink(f,td/f.name)
  if mut: mut(td)
  r=subprocess.run([sys.executable,str(INV)],capture_output=True,text=True,env=dict(os.environ,U4_DUMP_DIR=str(td)))
  return r.returncode,(r.stdout+r.stderr).strip().splitlines()[-1:]
def edit(name,fn):
 def m(td):
  p=td/name; d=json.loads(p.read_text()); fn(d); p.write_text(json.dumps(d))
 return m
cases=[
 ('honest control',None,0),
 ('tether dropped 4',edit('extras-v3.json',lambda d:d['tethers'].popitem()),2),
 ('acceptance FAIL',edit('v3-acceptance.json',lambda d:d.update(verdict='FAIL')),2),
 ('object removed 1375',edit('dump-v3.json',lambda d:d['objects'].pop()),2),
 ('unreadable added 11',edit('v3.json',lambda d:d['unreadable'].update({'X|y':'z'})),2),
 ('duplicate object name (swap one name to existing)',edit('dump-v3.json',lambda d:d['objects'][0].update(name=d['objects'][1]['name'])),None),
 ('collection moved to Atelier (layer counts shift)',edit('dump-v3.json',lambda d:[o.update(collections=[['01  •  Atelier',0]]) for o in d['objects'] if o['name']=='CRT | glass']),None),
]
for name,mut,want in cases:
 rc,last=run(mut); print(name,'rc',rc,last,'expected',want)
