import sys,os,json,math
W=os.getcwd(); sys.path.insert(0,W+'/tools'); sys.path.insert(0,W+'/system/capture')
import scene_include, scene_motion as sm
spec=scene_include.load('system/scenes/section-zero-b001-035.final.json')
sc=sm.Scene(spec); fps=30
want=sys.argv[1].split(','); t0=float(sys.argv[2]); t1=float(sys.argv[3])
for path,n,tr,ckp,cks,vis in sc.nodes():
    if n.get('id') not in want: continue
    fr=[f for f in range(int(round(t0*fps)),int(round(t1*fps))+1)]
    ch=sm.channels(sc,n,tr,cks,fr)
    op=tr.get('opacity')
    print('##',path,'visible',[ (r[0]/30,r[-1]/30) for r in sm.runs([f for f in vis if fr[0]<=f<=fr[-1]])], 'chans',list(ch))
    xs=ch.get('x'); ys=ch.get('y')
    for i,f in enumerate(fr):
        loc=sm.local_time(cks,f/fps)
        row=f"{f/30:8.3f} loc {loc:8.3f}"
        for k,v in ch.items(): row+=f" {k}={v[i]:.2f}"
        if xs and ys and i>0: row+=f" v={math.hypot(xs[i]-xs[i-1],ys[i]-ys[i-1]):.2f}px/f"
        elif xs and i>0: row+=f" vx={xs[i]-xs[i-1]:.2f}"
        if isinstance(op,list): row+=f" op={sm.sample(op,loc,1):.2f}"
        print(row)
