import sys, numpy as np
sys.path.insert(0,'../../unit3-build'); sys.argv=['x']
import importlib.util
spec=importlib.util.spec_from_file_location('T','../../unit3-build/test_screen_floors.py')
# reuse only helper defs: exec the head of the test file up to the K1 section
src=open('../../unit3-build/test_screen_floors.py').read().split('# ---------------------------------------------------------------- K1 / K2 --')[0]
g={'__file__':'../../unit3-build/test_screen_floors.py'}; exec(src,g)
C=g['C']; mat=g['mat']; R_X=g['R_X']; D=g['D']; pxw=g['px_to_world']
res=[]
def chk(name, expect_ok, scales, kind='head', rest_px=(20,16), rng=None):
    F=len(scales)
    if kind=='head': row=g['head_row']('H',pxw(rest_px[0],D),pxw(rest_px[1],D)/2); R=R_X
    else: row=g['rod_row']('H',2.0,pxw(rest_px,D)/2); R=np.eye(3)
    m=np.stack([mat(R,(0,0,-D),s=max(s,1e-6)) for s in scales])
    pres=np.array([1 if s>0 else 0 for s in scales],np.uint8)
    t=C.finish_table([row],g['SRC'],8)
    ok,pb,st=C.check_screen_floors(t,g['make_dump']({'H':(m,pres,np.ones(F))},F),frame_range=rng)
    s=st.get('H',{})
    good = ok==expect_ok
    res.append(good)
    print(('OK  ' if good else 'BAD ')+name, '| pass' if ok else '| fail', 'exempt',s.get('frames_exempt_transit'),'below',s.get('frames_below'),s.get('spans_below','')[:2] if s else pb[:1])
def ramp(a,b,n): return list(np.linspace(a,b,n))
z=[0]*5
# P1 fast entrance 10 f, head 20x16 at rest: tiny dot frames exempt -> PASS
chk('P1 10-f grow dot->full, rest 20x16', True, z+ramp(.03,1,10)+[1]*40)
# P2 slow grow 90 f (3 s) linear: under floor (14/20=0.7) until ~f63 -> frames 31..63 judged and fail
chk('P2 slow 90-f grow still under floor after 1 s', False, z+ramp(.03,1,90)+[1]*20)
# P3 parked small head (45%) 60 f after a fast grow
chk('P3 grow to 45% then parked 60 f', False, z+ramp(.03,.45,8)+[.45]*60+ramp(.45,1,8)+[1]*10)
# P4 1.4 px line at rest
chk('P4 1.4 px line at rest', False, z+[1]*40, kind='line', rest_px=1.4)
# P5 2.1 px line with 8-f grow (false alarm probe)
chk('P5 2.1 px line, 8-f grow', True, z+ramp(.03,1,8)+[1]*40, kind='line', rest_px=2.1)
# P6 creeping grow with a held frame every 25 frames (exploit try): held small frames judged -> FAIL
seq=z[:]; s=.03
for k in range(6):
    seq+=ramp(s,s+.1,25); s+=.1; seq.append(seq[-1])
chk('P6 creep 25 f moving / 1 f held, still small', False, seq+[1]*0)
# P7 pulse at rest: full -> 40% -> full over 50 f (not entrance/exit) -> judged, fails
chk('P7 mid-shot shrink-and-back pulse to 40%', False, z+[1]*10+ramp(1,.4,25)+ramp(.4,1,25)+[1]*10)
# P8 slow exit 90 f: last 30 exempt, earlier small frames judged -> FAIL
chk('P8 slow 90-f shrink', False, z+[1]*10+ramp(1,.03,90)+z)
# P9 fast exit 12 f -> PASS
chk('P9 fast 12-f shrink', True, z+[1]*30+ramp(1,.03,12)+z)
# P10 grow crossing chunk start: grow f6..f15, chunk starts at f10 -> exempt (PASS)
chk('P10 fast grow across chunk start (range 10-60)', True, z+ramp(.03,1,10)+[1]*45, rng=(10,60))
# P11 31-f linear grow on a head whose floor crossing is at frame 31 (0.7*31~22) -> passes since frame 31 is at 1.0
chk('P11 31-f grow: frame 31 judged (at full) passes', True, z+ramp(.03,1,31)+[1]*10)
# P12 31-f grow that is still tiny at frame 31 (ease-in, stays small then jumps)
e=list(np.concatenate([np.linspace(.03,.2,31),[1]])); chk('P12 31-f ease-in, f31 still 20%', False, z+e+[1]*10)
# P13 bounce entrance: grow 10 f to 115%, back to 100% over 6 f (one ramp) -> PASS
chk('P13 grow with overshoot bounce', True, z+ramp(.03,1.15,10)+ramp(1.15,1,6)+[1]*30)
print('ALL OK' if all(res) else 'SOME BAD', sum(res),'/',len(res))
print('--- extra')
chk('P14 50-f pulse to 40% no held frame (mid-shot)', False, z+[1]*10+ramp(1,.4,25)+ramp(.4,1,26)[1:]+[1]*10)
chk('P15 28-f pulse to 40% no held (fast emphasis, exempt as transit)', True, z+[1]*10+ramp(1,.4,14)+ramp(.4,1,15)[1:]+[1]*10)
chk('P16 dot held 2 f then fast grow', False, z+[.03,.03]+ramp(.03,1,10)+[1]*20)
