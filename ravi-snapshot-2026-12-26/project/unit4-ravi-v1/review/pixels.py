import subprocess, numpy as np, json, os
H=os.path.expanduser('~/workspace/projects/section-zero-blender/')
W,Hh=1280,720; FS=W*Hh*3
def frames(path,wanted):
    wanted=set(wanted); out={}; means={}
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',H+path,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    i=0
    while True:
        buf=p.stdout.read(FS)
        if len(buf)<FS:break
        i+=1
        if i in wanted:
            a=np.frombuffer(buf,np.uint8).reshape(Hh,W,3).copy(); out[i]=a; means[i]=float(a.mean())
    p.wait(); return out,means
def diff(a,b):
    d=np.abs(a.astype(np.int16)-b.astype(np.int16))
    return dict(mean=float(d.mean()),px_gt30=int((d.max(2)>30).sum()),max=int(d.max()))
def lum(rgb):
    c=np.array(rgb,float)/255; c=np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
    return float(c@[0.2126,0.7152,0.0722])
def contrast(a,b):
    x,y=lum(a),lum(b); return (max(x,y)+0.05)/(min(x,y)+0.05)
res={}
u4w=[1,2,3,16,17,100,546,547,548,561,562,687,688,689,690,700,701,702,1062,1063,1067,1069,1075,1356,1357,1408,1409,1436,1437,1462,1463,1767,1768]+list(range(1895,1929))
u4,m4=frames('unit4-ravi-v1/deliver/Unit-04-Ravi-v1.mp4',u4w)
res['u4_means']={str(k):round(v,3) for k,v in m4.items()}
res['u4_steps']={str(f):diff(u4[f],u4[f-1]) for f in u4w if f-1 in u4}
# glow: diff mask peak vs rest, colours of changed pixels; adjacent background sampled from rest frame at same pixels
for f in (1063,1067,1069,1075):
    d=np.abs(u4[f].astype(int)-u4[1062].astype(int)).max(2)
    ys,xs=np.where(d>30)
    res[f'glow_{f}']=dict(changed_px=int((d>30).sum()),bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None,
      peak_rgb=np.median(u4[f][d>80],axis=0).tolist() if (d>80).any() else None,
      rest_rgb=np.median(u4[1062][d>80],axis=0).tolist() if (d>80).any() else None)
# manual shaft/background samples (from strip: shafts x~600-640,y~330-470; bg either side)
samples={}
for f in (1062,1067):
    samples[str(f)]={}
    for y in (340,380,420,455):
        row=u4[f][y,560:700].astype(int)
        # brightest pixel in shaft zone and median of dark bg pixels in row
        j=int(np.argmax(row.sum(1))); samples[str(f)][str(y)]=dict(bright_x=560+j,bright_rgb=row[j].tolist(),
          bg_left=u4[f][y,540].tolist(),bg_right=u4[f][y,720].tolist(),
          contrast_left=contrast(row[j],u4[f][y,540]),contrast_right=contrast(row[j],u4[f][y,720]))
res['glow_samples']=samples
# tag grow first frame diff regions
for a,b in [(546,547),(547,548),(561,562)]:
    d=np.abs(u4[b].astype(int)-u4[a].astype(int)).max(2); ys,xs=np.where(d>30)
    res[f'tag_{a}_{b}']=dict(diff=diff(u4[b],u4[a]),bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None)
# neighbours
u3,_=frames('unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4',[4083,4084])
u5,_=frames('unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4',[1,2])
res['join_3_4']=dict(step=diff(u4[1],u3[4084]),u3_last_step=diff(u3[4084],u3[4083]),u4_first_step=diff(u4[2],u4[1]))
res['join_4_5']=dict(step=diff(u5[1],u4[1928]),u4_last_step=diff(u4[1928],u4[1927]),u5_first_step=diff(u5[2],u5[1]))
# Cut16: unit4 local f = film index 8249+f (1-based film frame 8249+f); unit5 local1 film10158
c16w=list(range(8249+1870,8249+1909))+[10158,10159]
c16,mc=frames('cut16-build/out/Direction-Units-01-06-Cut-16.mp4',c16w)
res['c16_u4_means']={str(f-8249):round(mc[f],3) for f in c16w if f<10158}
res['c16_join_4_5']=diff(c16[10158],c16[8249+1908])
res['u5first_vs_c16']=diff(u5[1],c16[10158])
res['u4last_vs_c16last']=diff(u4[1928],c16[8249+1908])
# best match of v1 last / last few against cut16 local 1870-1908
for vf in (1920,1924,1928):
    cand=sorted((diff(u4[vf],c16[8249+lf])['mean'],lf) for lf in range(1870,1909))
    res[f'v1_{vf}_best_c16']=cand[:5]
for lf in range(1900,1909):
    cand=sorted((diff(u4[vf],c16[8249+lf])['mean'],vf) for vf in range(1895,1929))
    res[f'c16_{lf}_best_v1']=cand[:3]
# origin dot: bright blob near centre in last frames (search centre 500-780 x 250-500)
def dot(a):
    crop=a[200:550,450:850].astype(int); s=crop.sum(2)
    ys,xs=np.where(s>600)
    return dict(px_gt600=int((s>600).sum()),max=int(s.max()),centroid=[float(xs.mean()+450),float(ys.mean()+200)] if len(xs) else None)
res['dot_v1_last']=dot(u4[1928]); res['dot_c16_last']=dot(c16[8249+1908]); res['dot_u5_first']=dot(u5[1])
json.dump(res,open(H+'unit4-ravi-v1/review/pixels.json','w'),indent=1)
print(json.dumps(res,indent=1)[:12000])
