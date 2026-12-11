import sys,os,json
W=os.getcwd(); sys.path.insert(0,W+'/tools'); sys.path.insert(0,W+'/system/capture')
import scene_include, scene_motion as sm
spec=scene_include.load('system/scenes/section-zero-b001-035.final.json')
sc=sm.Scene(spec)
T=float(sys.argv[1]); f=int(round(T*30))
for path,n,tr,ckp,cks,vis in sc.nodes():
    if f not in vis: continue
    if path.count('/')>int(sys.argv[2] if len(sys.argv)>2 else 4): continue
    loc=sm.local_time(cks,T); op=tr.get('opacity'); o=sm.sample(op,loc,1) if op is not None else 1
    extra=''
    if n.get('type')=='views': extra=f" pose={sm.sample(sc.track(n['tracks']['pose']),loc,0):.2f} nviews={len(n['views'])} interp={n.get('interpolate')} H={'yes' if len(n['views'][0])>5 else 'no'}"
    print(f"{path} [{n.get('type')}] op={o:.2f}{extra} follow={n.get('follow')} cam={n.get('camera')}")
