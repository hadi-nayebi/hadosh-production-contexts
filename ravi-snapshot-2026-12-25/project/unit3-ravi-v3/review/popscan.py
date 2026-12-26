import subprocess, numpy as np, json
W,H=1280,720
def reader(p):
    return subprocess.Popen(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE,bufsize=W*H*4)
a=reader('unit3-ravi-v3/deliver/Unit-03-Ravi-v3.mp4'); b=reader('unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4')
pa=pb=None; out=[]; i=0
while True:
    x=a.stdout.read(W*H); y=b.stdout.read(W*H)
    if len(x)<W*H or len(y)<W*H: break
    X=np.frombuffer(x,np.uint8).reshape(H,W).astype(np.int16); Y=np.frombuffer(y,np.uint8).reshape(H,W).astype(np.int16)
    i+=1
    if pa is not None:
        ta=np.abs(X-pa)>40; tb=np.abs(Y-pb)>40
        extra=ta & ~tb
        # dilate tb a bit by 2px to tolerate moved edges
        n=int(extra.sum())
        bb=None
        if n>150:
            ys,xs=np.nonzero(extra); bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
        out.append([i,int(ta.sum()),int(tb.sum()),n,bb])
    pa,pb=X,Y
json.dump(out,open('unit3-ravi-v3/review/popscan.json','w'))
print(i)
