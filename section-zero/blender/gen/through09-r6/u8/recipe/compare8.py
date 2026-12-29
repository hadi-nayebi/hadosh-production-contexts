"""Compare decoded RGB pixels at the eight unedited joins, plus four installed renders."""
from pathlib import Path
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
from PIL import Image
import json,sys,hashlib
def rgb(p):
 with Image.open(p) as im:
  assert im.size==(1280,720)
  return np.asarray(im.convert('RGB')).astype(np.int16)
def compare(before,after):
 a=rgb(before);b=rgb(after)
 z=np.abs(a-b)
 return dict(sha256_before=hashlib.sha256(a.astype(np.uint8).tobytes()).hexdigest(),sha256_after=hashlib.sha256(b.astype(np.uint8).tobytes()).hexdigest(),max_abs=int(z.max()),mae=float(z.mean()),pixels_changed=int((z.max(2)>0).sum()),pixels_over_8=int((z.max(2)>8).sum()))
def main():
 root=Path(sys.argv[1])
 output=Path(sys.argv[2])
 record={}
 for key,old,frames in [('bracketing','GEN',[178,316,820,915,2395,2471,2981,3087]),('installed','',[224,844,2446,3030])]:
  rows={}
  for n in frames:
   name='%05d.png'%n
   rows[n]=compare(root/old/name,root/'Direction-R6'/name)
   print(key,n,rows[n]['mae'],rows[n]['pixels_over_8'])
  record[key]=rows
 output.write_text(json.dumps(record,indent=2)+'\n')
if __name__=='__main__':main()
