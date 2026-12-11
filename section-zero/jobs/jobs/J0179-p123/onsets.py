import json,numpy as np
A=json.load(open('align.json')); hop=0.005
START={'B036':240.3,'B037':248.14,'B038':254.44,'B039':263.27,'B040':268.03}
NODE=2.1333
def onset(b,word,k=0):
    c=A[b]; ws=[w for w in c['words'] if w[0].lower().strip('.,?').startswith(word)]
    w,s,e=ws[k]; env=np.array(c['env'])
    i0=max(0,int((s-0.15)/hop)); i1=int((s+0.10)/hop); ie=int((min(e,s+0.3))/hop)
    v=i0+int(np.argmin(env[i0:i1])); pk=env[v:ie].max(); lo=env[v]
    j=v+int(np.argmax(env[v:ie]>lo+0.3*(pk-lo)))
    return j*hop, s
P=[('speedboat','B037','speedboat',0,'b36-chip-speedboat'),('houseboat','B037','houseboat',0,'b36-chip-houseboat'),
   ('speedboat','B038','speedboat',0,'b36-chip-speedboat'),('mark','B038','mark',0,'b38-mark'),('axis','B038','axis',0,'b36-speed-label')]
rows=[]
for lab,b,w,k,node in P:
    o,s=onset(b,w,k); film=START[b]+o; nodet=film-NODE
    rows.append(dict(word=lab,beat=b,node=node,whisper_start_film=round(START[b]+s,3),onset_film=round(film,3),onset_node=round(nodet,3),peak_node=round(nodet-0.02,3),at_node=round(nodet-0.02-0.15,3)))
    print(rows[-1])
json.dump(rows,open('pulse_rows.json','w'),indent=1)
