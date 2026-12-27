import subprocess, numpy as np, json, sys
W,H=1280,720
def reader(p):
    return subprocess.Popen(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE,bufsize=W*H*4)
a=reader('unit3-ravi-v3/deliver/Unit-03-Ravi-v3.mp4'); b=reader('unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4')
out=[]; acc=np.zeros((H//8,W//8),np.int32)
i=0
while True:
    x=a.stdout.read(W*H); y=b.stdout.read(W*H)
    if len(x)<W*H or len(y)<W*H: break
    X=np.frombuffer(x,np.uint8).reshape(H,W).astype(np.int16); Y=np.frombuffer(y,np.uint8).reshape(H,W).astype(np.int16)
    d=np.abs(X-Y); m=d>16
    n=int(m.sum())
    if n:
        ys,xs=np.nonzero(m); bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
        acc+=m[:H//8*8,:W//8*8].reshape(H//8,8,W//8,8).any(axis=(1,3))
    else: bb=None
    out.append([i+1,round(float(d.mean()),3),n,round(float(X.mean()-Y.mean()),3),bb])
    i+=1
json.dump(out,open('unit3-ravi-v3/review/framediff.json','w'))
np.save('unit3-ravi-v3/review/diffacc.npy',acc)
print(i)
