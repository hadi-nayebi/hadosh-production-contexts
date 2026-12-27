import numpy as np
exec(open('fm.py').read().split('res={}')[0])
items={'U6-11':(450,480,461),'U6-20':(976,1008,988),'U6-25':(1236,1266,1247),'U6-32':(1534,1564,1545),'U6-38':(2011,2043,2023),'U6-41':(2240,2300,2286)}
for k,(a,b,w) in items.items():
    fr=range(a,b+1)
    D=np.stack([np.abs(V(mp(f))-C(f)) for f in fr]).max(0); m=D>15
    vm=np.array([float(V(mp(f))[m].mean()) for f in fr]); base=vm[0]; pk=vm.max()
    rel=(vm-base)/(pk-base+1e-9)
    s=' '.join(f"{f}:{r:.2f}" for f,r in zip(fr,rel) if r>0.05)
    print(k,'word',w,'|',s)
