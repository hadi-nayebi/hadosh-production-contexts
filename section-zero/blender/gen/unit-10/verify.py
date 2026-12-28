"""Verify only the package in front of you. A different movie must fail verification."""
from pathlib import Path
import argparse,json,hashlib,sys,subprocess
P=Path(__file__).resolve().parent
def sha(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def check(rows,root):
 for name,expected in rows.items():
  f=root/name
  if not f.is_file() or sha(f)!=expected:raise ValueError('File differs: '+name)
def verify(film=None):
 check(json.loads((P/'filmwork/unit10-build/dependencies.json').read_text()),P/'filmwork')
 if (P/'manifest.json').exists():
  meta=json.loads((P/'manifest.json').read_text())
  check(meta['files'],P)
  print('Files verified',len(meta['files']))
 if film:
  rec=json.loads((P/'checks/movie.json').read_text())
  if sha(film)!=rec['sha256']:raise ValueError('Different movie')
  from assemble10 import movie
  movie(film,4635)
  print('Verified',film,rec['sha256'])
 if (P/'filmwork/audio/mix10.json').exists():
  voice=json.loads((P/'filmwork/audio/mix10.json').read_text())
  if sha(P/'filmwork/audio/Unit-10.wav')!=voice['mix_sha256']:raise ValueError('Different soundtrack')
 subprocess.run([sys.executable,str(P/'checks/clock.py')],check=True)
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--film',type=Path);verify(a.parse_args().film)
