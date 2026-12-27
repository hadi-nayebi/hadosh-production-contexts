"""Practical rule (kit selftest_labels: role pairs dE >= 15 under deut/prot/trit):
 - identity: each new axis colour differs from every reserved role colour by dE76 >= 20 in normal vision
   (so it is never 'the same colour' as SIZE/time/SPEED/honey/grey);
 - co-visible: the colours on screen together in Unit 7 B066-B068.1 (three new axes + focus honey + context grey)
   differ pairwise by dE >= 15 in normal AND simulated deut/prot/trit vision;
 - pill: PAPER lettering on the pill >= 4.5:1; pill vs dark space reported (SIZE teal = 2.18:1 accepted in Unit 5)."""
import sys, itertools, math, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from axis_colours import dE, lab, sim, style, M
BG_MED, BG_BRIGHT='#071A24','#0F2330'
RES=dict(size_teal=style.TEAL,time_navy=style.INK,speed_violet=style.SPEED,focus_honey=style.FOCUS,context_grey=style.CONTEXT)
def dEn(a,b): return math.dist(lab(sim(a,'norm')),lab(sim(b,'norm')))
def check(cs, names=('FLOOR AREA','AGE','MATERIAL')):
    out=[]
    for n,c in zip(names,cs):
        k=min(RES,key=lambda r:dEn(c,RES[r]))
        out.append(dict(axis=n,colour=c,paper_on_pill=round(style.contrast(style.PAPER,c),2),
            pill_vs_space=round(style.contrast(c,BG_MED),2),identity_dE=round(dEn(c,RES[k]),1),nearest_reserved=k))
    cov=dict(zip(names,cs)); cov.update(focus_honey=style.FOCUS,context_grey=style.CONTEXT)
    worst=min(((min(math.dist(lab(sim(cov[a],k)),lab(sim(cov[b],k))) for k in M),a,b) for a,b in itertools.combinations(cov,2)))
    ok=all(r['paper_on_pill']>=4.5 and r['identity_dE']>=20 for r in out) and worst[0]>=15
    return out,(round(worst[0],1),worst[1],worst[2]),ok
if __name__=='__main__':
    for s in sys.argv[1:]:
        r,w,ok=check(s.split(','))
        print(s,'PASS' if ok else 'FAIL','worst co-visible',w); [print('  ',x) for x in r]
