import json,sys,numpy as np
sys.path.insert(0,'unit3-build'); import check_screen_floors as C
cases={'u3v6':('unit3-build/dump','v6',{'Leader | galleon':[203,204,205,206,207,2460,2461,2462,2463,2464,2465],'Arrowhead.006':[1897,1899,1900,1901,1902,1903,1905],'Leader thread | carrack':[2541,2543,2544,2545,2546,2547,2550],'Arrowhead.012':[2548,2550,2551,2552,2553,2554,2556],'Leader thread | houseboat':[2561,2563,2564,2565,2566,2567],'Arrowhead.013':[2558,2560,2561,2562,2563,2564],'B035 | Copper line':[2570,2572,2573,2574,2575,2576,2580]}),
 'u2gen':('unit2-build/dump','gen',{'Order | leader':[1580,1583,1584,1585,1586,1587,1588,1590,2444,2446,2447,2448,2449,2450,2451,2453]})}
for lab,(dd,pre,objs) in cases.items():
    t=json.load(open(f'work/rev-screen-floors/table-{lab}.json'))
    rows={r['object']:r for r in t['elements']}
    d=C.load_dump(dd,pre,list(objs))
    inv,fu=C._camera(d); W,H=map(float,d['res']); f0=d['frames'][0]
    for name,frs in objs.items():
        r=rows[name]; j=d['pos'][name]; m=d['mw'][:,j]; pres=d['pres'][:,j]; a=d['col'][:,j,3]
        out=C.measure_element(r,m,pres,a,inv,fu,W,H,t['line_samples'])
        # find run of frac<1 containing frames
        print(f'== {lab} {name}')
        for f in frs:
            i=f-f0
            v=out['length'][i] if r['kind']=='head' else out['width'][i]
            ex=(f' base={out["base"][i]:.2f}' if r['kind']=='head' else '')
            sc=np.linalg.norm(m[i,:,:3],axis=0)
            print(f'  f{f} pres={pres[i]} a={a[i]:.3f} frac={out["frac"][i]:.3f} drawn={out["drawn"][i]} ex={out["exempt"][i]} judged={out["judged"][i]} val={v:.3f}{ex} scale={np.round(sc,4)}')
        # extent of non-full-size run around first failing frame
        fr=out['frac']; dr=out['drawn']
        i=frs[len(frs)//2]-f0; s=i; e=i
        while s>0 and dr[s-1] and fr[s-1]<0.999: s-=1
        while e<len(fr)-1 and dr[e+1] and fr[e+1]<0.999: e+=1
        print(f'  ramp run around: f{s+f0}-f{e+f0} ({e-s+1} frames), drawn span frames {int(dr.sum())}')
