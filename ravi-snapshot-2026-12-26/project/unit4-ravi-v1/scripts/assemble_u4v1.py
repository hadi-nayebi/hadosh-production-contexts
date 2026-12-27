"""Assemble Unit-04-Ravi-v1.mp4 yuv420p frame-exact. Rendered numbering 1..1900 (C8 pull shifted >=1279 by -8);
unchanged frames from Cut16 film Unit4 (film frame 8250=local1). Assembly pauses in rendered numbering:
holds after 318(+10) 760(+8) 1160(+9) 1506(+17, orig1514) 1777(+20, orig1785); drops 656-682, 1264-1272."""
import sys,os,json,subprocess as sp
P=os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0,P+'kit'); import encode as ENC
W=P+'unit4-ravi-v1/'; FILM=P+'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; OFF=8249
FS=1280*720*3//2
segs=[('s01',1,47),('s02',75,92),('s03',230,250),('s04',358,378),('s05',490,518),('s06',560,630),('s07',684,800),('s08',1060,1075),('s09',1271,1450),('s10',1451,1650),('s11',1651,1800),('s12',1801,1900)]
src={}
for name,a,b in segs:
    f=W+'work/seg/%s.mp4'%name; assert os.path.exists(f),f
    for g in range(a,b+1): src[g]=(f,a)
DROPS=set(range(656,683))|set(range(1264,1273))
HOLDS={318:10,760:8,1160:9,1506:17,1777:20}
order=[]
for f in range(1,1901):
    if f in DROPS: continue
    order.append(f); order += [f]*HOLDS.get(f,0)
assert len(order)==1928, len(order)
# runs by source file; Cut16 frames use film index OFF+f-1 (0-based)
runs=[]
for g in order:
    f,a=src.get(g,(FILM,1-OFF))  # for film, index0 = g-1+OFF => a=1-OFF
    if runs and runs[-1][0]==f and runs[-1][2]==g-1 and runs[-1][3]=='run': runs[-1][2]=g
    elif runs and runs[-1][0]==f and runs[-1][2]==g and runs[-1][3]=='hold': runs[-1][4]+=1
    elif runs and runs[-1][2]==g: runs.append([f,g,g,'hold',1,a])
    else: runs.append([f,g,g,'run',1,a])
out=W+'deliver/Unit-04-Ravi-v1.mp4'
enc=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720','-r','30','-i','-',
 '-i',W+'work/audio/u4-v1.wav','-map','0:v','-map','1:a',*ENC.VIDEO,'-threads','2',*ENC.AUDIO,*ENC.MUX,out]
pe=sp.Popen(enc,stdin=sp.PIPE); tot=0
for f,g0,g1,kind,reps,a in runs:
    i0=g0-a; n=g1-g0+1
    cmd=['ffmpeg','-v','error','-threads','2','-i',f,'-vf','select=between(n\\,%d\\,%d)'%(i0,i0+n-1),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p','-']
    raw=sp.run(cmd,stdout=sp.PIPE,check=True).stdout
    assert len(raw)==n*FS,(f,g0,g1,len(raw)/FS)
    pe.stdin.write(raw*reps if kind=='hold' else raw); tot+=n*(reps if kind=='hold' else 1)
pe.stdin.close(); assert pe.wait()==0; assert tot==1928
json.dump(dict(frames=1928,runs=[[os.path.relpath(f,P),g0,g1,k,r] for f,g0,g1,k,r,_ in runs]),open(W+'logs/assemble.json','w'),indent=1)
print('assembled 1928 ->',out,round(os.path.getsize(out)/1e6,1),'MB, runs',len(runs))
