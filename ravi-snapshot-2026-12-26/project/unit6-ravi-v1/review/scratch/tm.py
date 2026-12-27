import numpy as np, json
exec(open('fm.py').read().split('res={}')[0])
items={'U6-11':(454,476,461),'U6-20':(980,1004,988),'U6-25':(1240,1262,1247),'U6-32':(1538,1560,1545),'U6-38':(2015,2039,2023),'U6-41':(2246,2298,2286),'U6-21':(1034,1071,1070),'U6-22':(1102,1134,1132)}
out={}
for k,(a,b,w) in items.items():
    fr=range(a,b+1)
    D=np.stack([np.abs(V(mp(f))-C(f)) for f in fr]).max(0)
    m=D>15
    vm=[float(V(mp(f))[m].mean()) for f in fr]; cm=[float(C(f)[m].mean()) for f in fr]
    pv=a+int(np.argmax(vm)); pc=a+int(np.argmax(cm))
    out[k]={'word':w,'v1_peak_orig':pv,'c16_peak':pc,'mask_px':int(m.sum()),'v1_rest':round(vm[0],1),'v1_peak':round(max(vm),1),'v1_end':round(vm[-1],1),'c16_peak_val':round(max(cm),1)}
    print(k,out[k])
json.dump(out,open('timing_pixels.json','w'),indent=1)
