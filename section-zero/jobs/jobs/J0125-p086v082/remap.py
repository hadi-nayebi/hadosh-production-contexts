import json
MB=[(0,0),(1.18,1.2),(1.46,1.52),(1.72,1.84),(2.16,2.6),(2.64,3.08),(3.38,3.9),(3.62,4.24),(3.82,4.54),(4.4,5.36),(4.8,5.76),(5.328,6.353)]
MD=[(0,0),(0.3,0.22),(1.16,0.88),(1.56,1.3),(2.08,1.76),(2.56,2.28),(3.1,2.84),(3.7,3.4),(4.12,3.82),(4.36,4.04),(4.68,4.38),(5.142,4.849)]
def f(M,x):
    if x<=M[0][0]: return x
    for (a,b),(c,d) in zip(M,M[1:]):
        if x<=c: return b+(d-b)*(x-a)/(c-a)
    return M[-1][1]+(x-M[-1][0])
F=json.load(open('frag.preremap.json')); n=0
def walk(o):
    global n
    if isinstance(o,list):
        if len(o)==2 and isinstance(o[0],str) and isinstance(o[1],(int,float)) and o[0][2:] in('B082b','B082d') and o[0][:2] in ('f-','v-'):
            o[1]=round(f(MB if o[0].endswith('b') else MD,o[1]),3); n+=1; return
        for v in o: walk(v)
    elif isinstance(o,dict):
        for k,v in o.items():
            if k!='cues': walk(v)
walk(F)
open('wt2/system/scenes/section-zero/b082a-082d.json','w').write(json.dumps(F,ensure_ascii=False,indent=1)+'\n'); print('remapped',n)

# ---- global scene-time remap for absolute keys (space camera/points), old cue layout -> new
OLD={'A':557.455,'B':565.265,'C':571.193,'D':575.924}; NEW={'A':557.555,'B':565.465,'C':572.518,'D':577.349}
def g(t):
    if t<OLD['B']: return t+(NEW['A']-OLD['A'])
    if t<OLD['C']: return NEW['B']+f(MB,t-OLD['B'])
    if t<OLD['D']: return NEW['C']+(t-OLD['C'])
    return NEW['D']+f(MD,t-OLD['D'])
m=0
def walk2(o):
    global m
    if isinstance(o,list):
        if o and isinstance(o[0],(int,float)) and 540<o[0]<600 and len(o)>=2 and not all(isinstance(x,(int,float)) for x in o):
            o[0]=round(g(o[0]),4); m+=1
        for v in o: walk2(v)
    elif isinstance(o,dict):
        for v in o.values(): walk2(v)
walk2(F['spaces'])
F['cues']['b082-in']=round(554.8217+0.1,4)
F['cues']['b082-out']=round(582.798-2.133333,4)
open('wt2/system/scenes/section-zero/b082a-082d.json','w').write(json.dumps(F,ensure_ascii=False,indent=1)+'\n'); print('abs keys remapped',m,F['cues'])
