import json,os,hashlib
rel='system/scenes/section-zero/b001-005.json'
def load(root): return json.load(open(os.path.expanduser(f'~/workspace/scratch/{root}/{rel}')))
def gsha(root):
 b=open(os.path.expanduser(f'~/workspace/scratch/{root}/{rel}'),'rb').read()
 return hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
def book(d): return [g for g in d['nodes']['in-film-4'] if g.get('id')=='book'][0]
def pages(d):
 out={}
 def w(n):
  if isinstance(n,dict):
   if str(n.get('id','')).startswith('turning-page'): out[n['id']]=n.get('time')
   for v in n.values(): w(v)
  elif isinstance(n,list):
   for v in n: w(v)
 w(book(d)); return out
screen={'turning-page-2':6.16,'turning-page-3':6.58}  # CLOCK_TABLE.md:19,24
for root in ['7176-root-pristine','7176-root','7180-root']:
 d=load(root); print(root,'blob',gsha(root)[:12],'book_clock',book(d).get('clock'))
 for k,v in sorted(pages(d).items()):
  extra=f" offset(screen-key)={screen[k]-v[0]:+.4f}" if k in screen else ''
  print(' ',k,v,extra)
