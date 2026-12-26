import sys, copy; sys.path.insert(0,'.')
from check_text_overlap import check_text_overlap as C
N=4
def el(name,kind,card,pres,box,opn): return dict(name=name,kind=kind,card=card,pres=pres,box=box,open=opn)
B=[0,0,100,20]
def T(elems,**kw):
    t=dict(res=[1280,720],frame_start=1,frame_end=N,drawn_epsilon=0.05,track_tol=0.02,overlap_tol_px=1.0,element_count=len(elems),elements=elems); t.update(kw); return t
card=lambda n,o=1.0: el(n,'card',None,[1]*N,[B]*N,[o]*N)
base=[card('cA'),card('cB'),el('a','text','cA',[1]*N,[B]*N,[1]*N),el('b','text','cB',[1]*N,[[200,0,300,20]]*N,[1]*N)]
res={}
res['base ok']=C(T(copy.deepcopy(base)))[0]
x=copy.deepcopy(base); x[3]['box']=[B]*N; res['full overlap fails']=not C(T(x))[0]
res['overlap with tol 10000 (declares away rule 2) refused']=not C(T(x,overlap_tol_px=10000))[0]
x=copy.deepcopy(base); x[3]['box']=[B]*N; x[3]['open']=[0.05]*N; x[1]['open']=[0.05]*N; res['ghost at eps passes']=C(T(x))[0]
x=copy.deepcopy(base); x[3]['box']=[B]*N; x[3]['open']=[0.5]*N; x[1]['open']=[0.5]*N; res['half crossfade same slot fails']=not C(T(x))[0]
x=copy.deepcopy(base); x[2]['open']=[1]*N; x[0]['open']=[0.97]*N; res['text 1.0 card 0.97 (lead .03) fails']=not C(T(x))[0]
x=copy.deepcopy(base); x[2]['open']=[float('nan')]*N; res['NaN open refused']=not C(T(x))[0]
x=copy.deepcopy(base); x[0]['pres']=[0]*N; x[0]['box']=[None]*N; res['card absent text drawn fails']=not C(T(x))[0]
x=copy.deepcopy(base); x[2]['open']=[1.5]*N; x[0]['open']=[1.5]*N; res['open 1.5 (overshoot) accepted']=C(T(x))[0]
x=copy.deepcopy(base); x[2]['kind']='Text'; res['kind Text refused']=not C(T(x))[0]
x=copy.deepcopy(base); x[2]['box'][1]=[0,0,float('inf'),20]; res['inf box refused']=not C(T(x))[0]
x=copy.deepcopy(base); x[3]['box']=[[99.5,0,200,20]]*N; res['0.5px edge touch passes (tol 1)']=C(T(x))[0]
x=copy.deepcopy(base); x[3]['box']=[[98,0,200,20]]*N; res['2px overlap fails']=not C(T(x))[0]
for k,v in res.items(): print(('PASS ' if v else 'HOLE ')+k)
