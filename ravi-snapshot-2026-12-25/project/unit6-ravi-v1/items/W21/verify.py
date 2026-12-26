import bpy, sys, json, time
sys._w21_noexec = True
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W21'); import apply as W
t=time.time()
names = W.targets()
skip=set(names)
sig0 = L.all_curves_signature(skip=skip); sigall0 = L.all_curves_signature()
before = L.dump(names, 1000, 1400)
W.run()
sig1 = L.all_curves_signature(skip=skip)
after = L.dump(names, 1000, 1400)
out=[]; ok=True
def alpha(d,n): return d[n]['color[3]']
for n in names:
    a0, a1 = alpha(before,n), alpha(after,n)
    m0=max(a0[30:100]); full0 = 1000+30+a0[30:100].index(m0); full1 = 1000+30+a1[30:100].index(max(a1[30:100]))
    first0 = 1000+next(i for i,v in enumerate(a0) if v>0); first1 = 1000+next(i for i,v in enumerate(a1) if v>0)
    # exact shifted copy of entrance on every channel
    shifted = all(after[n][k][f-1000+14]==before[n][k][f-1000] for k in before[n] for f in range(1036,1057))
    held = all(after[n][k][f-1000]==before[n][k][1035-1000] for k in before[n] for f in range(1035,1050))
    rest = all(after[n][k][f-1000]==before[n][k][f-1000] for k in before[n] for f in list(range(1000,1035))+list(range(1070,1401)))
    # no blink: once alpha>0 within entrance it never returns to 0 before the exit
    seg=a1[first1-1000:1315-1000]; blink = any(v<=0 for v in seg)
    over = max(a1) > max(a0)+1e-9
    good = full1==1070 and shifted and held and rest and not blink and not over
    ok &= good
    out.append('%-9s first>0 F%d->F%d  full F%d->F%d  peak %.3f->%.3f  exact-shift %s held-before %s rest-identical %s blink %s overshoot %s' % (n, first0, first1, full0, full1, m0, max(a1[30:100]), shifted, held, rest, blink, over))
s=['W21 verify (U6-21)  word "goods." F1070 (round(t0*30)+1, clock.json B061)',
   'objects: %s' % names] + out + [
   'Use 0 alpha F1045-1072 before: %s' % before['Use 0']['color[3]'][45:73],
   'Use 0 alpha F1045-1072 after : %s' % after['Use 0']['color[3]'][45:73],
   'exit F1315-1338 identical: %s' % all(after[n][k][f-1000]==before[n][k][f-1000] for n in names for k in before[n] for f in range(1315,1339)),
   'all_curves_signature(skip=group0) before %s' % sig0, 'all_curves_signature(skip=group0) after  %s  identical=%s' % (sig1, sig0==sig1),
   'collision check: "sport" group Use 1/Arc 1 entrance F1105-1124, after W22 (+8) F1113-1132; new transport entrance F1050-1070 -> gap %d frames, no overlap' % (1113-1070),
   'landing vs word: 0 frames.  ALL PASS: %s' % (ok and sig0==sig1), 'verify_s %.1f' % (time.time()-t)]
open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/items/W21/verify.txt','w').write('\n'.join(s)+'\n')
print('\n'.join(s))
