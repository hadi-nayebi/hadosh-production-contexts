from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parent
def sha(f):
 with f.open('rb')as handle:return hashlib.file_digest(handle,'sha256').hexdigest()
def verify():
 files=json.loads((root/'manifest.json').read_text())['files']
 for n,x in files.items():
  if sha(root/n)!=x:raise ValueError('Different file '+n)
 if len(sys.argv)>1:
  media=json.loads((root/'checks/movies.json').read_text())
  for name in sys.argv[1:]:
   f=Path(name)
   if f.name not in media or sha(f)!=media[f.name]['sha256']:raise ValueError('Different movie '+f.name)
 print('Verified',len(files),'files and',len(sys.argv)-1,'movies')
if __name__=='__main__':verify()
