import subprocess as sp, numpy as np, json
W='/home/hatch/workspace/projects/section-zero-blender/'
def frames(path):
    p=sp.Popen(['ffmpeg','-v','error','-threads','2','-i',path,'-f','rawvideo','-pix_fmt','gray','-'],stdout=sp.PIPE)
    FS=1280*720
    while True:
        b=p.stdout.read(FS)
        if len(b)<FS: break
        yield np.frombuffer(b,dtype=np.uint8).copy()
    p.wait()
diff=[]; yavg={}; keep={}
for i,(a,b) in enumerate(zip(frames(W+'unit4-ravi-v1/deliver/Unit-04-Ravi-v1-pre-reviewfix.mp4'),
                             frames(W+'unit4-ravi-v1/items/R-merge/final.mp4')),1):
    diff.append(np.abs(a.astype(int)-b.astype(int)).mean())
    if 689<=i<=712: yavg[i]=float(b.mean())
    if i in (1815,1816,1928): keep[i]=b
diff=np.array(diff); print('frames compared',len(diff))
spans={'copy251-500':(251,500),'copy946-1195':(946,1195),'copy1446-1815':(1446,1815),
 'encGOP unchanged':None,'c1 4-16':(4,16),'flash675-718':(675,718),'hist1393-1414':(1393,1414),'tail1816-1928':(1816,1928)}
for k,v in spans.items():
    if v is None:
        d=np.concatenate([diff[16:250],diff[500:674],diff[718:945],diff[1195:1392],diff[1414:1445]])
    else: d=diff[v[0]-1:v[1]]
    print(k,'mean',round(float(d.mean()),4),'max',round(float(d.max()),4),'identical',int((d==0).sum()),'/',len(d))
peak=max(yavg,key=yavg.get); print('YAVG',{k:round(v,1) for k,v in yavg.items()},'peak out',peak)
last=keep[1928]; print('last mean',round(float(last.mean()),4),'px gray>200',int((last>200).sum()))
u5=next(frames(W+'unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4'))
d=np.abs(last.astype(int)-u5.astype(int)); print('4->5 join mean',round(float(d.mean()),4),'px>30',int((d>30).sum()))
d=np.abs(keep[1815].astype(int)-keep[1816].astype(int)); print('seam1815-16 mean',round(float(d.mean()),4),'px>30',int((d>30).sum()))
json.dump(dict(flash_peak_out=peak,last_mean=float(last.mean())),open(W+'unit4-ravi-v1/items/R-merge/qa.json','w'),indent=1)
