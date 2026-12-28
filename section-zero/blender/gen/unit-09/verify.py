"""Verify the scene's local dependencies and the decoded movie, not just its filename."""
from pathlib import Path
import subprocess as sp,sys,hashlib,json,argparse,os
os.environ['OPENBLAS_NUM_THREADS']='1'
P=Path(__file__).resolve().parent
from assemble09 import movie
def digest(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def verify(film=None):
 for line in (P/'SHA256SUMS').read_text().splitlines():
  want,key=line.split('  ',1);p=(P/key).resolve()
  assert p.is_relative_to(P) and digest(p)==want,key
 dep=json.loads((P/'filmwork/unit9-build/dependencies.json').read_text())
 for k,v in dep.items():assert digest(P/'filmwork'/k)==v,k
 receipt=json.loads((P/'checks/receipt.json').read_text())
 assert receipt['scene_sha256']==digest(P/'filmwork/unit9-final/Picture-09-GEN.blend')
 assert receipt['mix_sha256']==digest(P/'filmwork/audio/Unit-09.wav')
 t=json.loads((P/'filmwork/unit9-build/spec/timing.json').read_text())
 a=json.loads((P/'filmwork/unit9-build/spec/approved.json').read_text())
 r=json.loads((P/'filmwork/unit9-build/spec/render.json').read_text())
 assert [(c['id'],c.get('text') or '') for c in t['cues']]==[(c['id'],c.get('text') or '') for c in a['cues']]
 assert [[c['id'],round(c['start']*30)+1] for c in t['cues']]==r['markers']
 assert len(t['cues'])==12 and t['samples']==1600*r['frame_end']==1600*t['frames']
 assert t.get('performance')=='measured' and not t.get('study_only'), 'A working guide cannot pass final voice verification'
 assert min(b['start']-a['end'] for a,b in zip(t['cues'],t['cues'][1:]) if a['text'] and b['text'])>.599
 if film:
  h=digest(film);entry=next((r for r in receipt['films'] if r['sha256']==h),None)
  if entry is None:raise ValueError('Movie does not match this source package')
  movie(film,entry['frames'])
  sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',str(film),'-map','0:v','-map','0:a','-f','null','-'],check=True)
  print('Verified',entry['frames'],'frames plus stereo audio',h)
 print('OK • package, media identities, script and clock',flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--film',type=Path);verify(ap.parse_args().film)
