from PIL import Image;import numpy as np
I=np.asarray(Image.open('origin-grid/build-final/B040-exposure-v3.png').convert('L')).astype(float)
for x in (1050,1150,1250,1275):
  col=I[340:420,x-2:x+3].mean(1); bg=np.median(col); c=col-bg
  # list lines: runs above half of local peak
  out=[];y=0
  while y<len(c):
    if c[y]>4:
      s=y
      while y<len(c) and c[y]>4:y+=1
      seg=c[s:y];pk=seg.max();w=(seg>=pk/2).sum();out.append((340+s,round(pk,1),int(w)))
    y+=1
  print(x,'bg',bg,'(y,peak,FWHMpx)',out)
