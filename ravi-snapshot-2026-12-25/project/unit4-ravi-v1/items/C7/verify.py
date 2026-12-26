"""C7 code verify: peaks on words, no stale glow, lift start/end, exits untouched values."""
import bpy
def act(kind,name):
    idb=bpy.data.objects[name] if kind=='o' else bpy.data.materials[name].node_tree
    return idb.animation_data.action
def fc(kind,name,path,idx=0):
    return act(kind,name).fcurves.find(path,index=idx)
fails=[]
def check(label,cond,detail=''):
    print(('PASS' if cond else 'FAIL'),label,detail)
    if not cond: fails.append(label)
# peak = first frame at plateau value; before rise-start value = hidden/base
for name,word,rise in [('B045 | SIZE',1374,1366),('B045 | size',1374,1357),
                       ('B045 | HISTORY',1426,1418),('B045 | history',1426,1409),
                       ('B045 | SPEED',1480,1472),('B045 | speed',1480,1463)]:
    c=fc('o',name,'scale',0)
    check(name+' peak', abs(c.evaluate(word)-1)<1e-6 and c.evaluate(word-1)<0.999,
          f"v(word-1)={c.evaluate(word-1):.4f} v(word)={c.evaluate(word):.4f}")
    check(name+' hidden before rise', c.evaluate(rise-1)<1e-4 and c.evaluate(1300)<1e-4,
          f"v({rise-1})={c.evaluate(rise-1):.6f}")
for name,word,rise in [('Speed grid | size',1374,1363),('Speed grid | history',1426,1415),('Speed grid | speed',1480,1469)]:
    # channel with largest swing
    cs=[fc('m',name,'nodes["Glow"].inputs[0].default_value',i) for i in range(3)]
    c=max(cs,key=lambda c: abs(c.evaluate(word)-c.evaluate(rise-1)))
    base,peak=c.evaluate(rise-1),c.evaluate(word)
    check(name+' glow peak', abs(c.evaluate(word-1)-peak)>0.01*abs(peak-base),
          f"base={base:.4f} v(word-1)={c.evaluate(word-1):.4f} peak={peak:.4f}")
    check(name+' base before rise (no stale)', abs(c.evaluate(rise-5)-base)<1e-6 and abs(c.evaluate(1300)-base)<1e-6)
# exits / plateau ends unchanged (key frames present)
for name,frames in [('B045 | SIZE',[1390,1397,1746,1753]),('B045 | size',[1386,1399]),
                    ('B045 | HISTORY',[1443,1450,1752,1759]),('B045 | history',[1437,1450]),
                    ('B045 | SPEED',[1505,1512,1758,1765]),('B045 | speed',[1502,1515])]:
    ks=[round(k.co.x,3) for k in fc('o',name,'scale',0).keyframe_points]
    check(name+' exit keys untouched', all(f in ks for f in frames), str(ks))
# lift
y,z=fc('o','B044 | Home','location',1),fc('o','B044 | Home','location',2)
x=fc('o','B044 | Home','location',0)
check('lift still at history pos F1453', abs(y.evaluate(1453)+0.92886)<1e-4 and abs(z.evaluate(1453)-0.62666)<1e-4,
      f"y={y.evaluate(1453):.5f} z={z.evaluate(1453):.5f}")
check('lift starts F1454', abs(y.evaluate(1454)+0.92886)<1e-4)
check('lift end F1478 values', abs(y.evaluate(1478)+1.65986)<1e-4 and abs(z.evaluate(1478)-0.84966)<1e-4,
      f"y={y.evaluate(1478):.5f} z={z.evaluate(1478):.5f}")
check('lift monotonic-ish no overshoot', min(y.evaluate(f) for f in range(1454,1479))>=-1.65987 and
      max(z.evaluate(f) for f in range(1454,1479))<=0.84967 and
      max(y.evaluate(f) for f in range(1454,1479))<=-0.92885)
check('size move untouched', abs(x.evaluate(1337)+0.86842)<1e-4 and abs(x.evaluate(1363)+0.36242)<1e-4)
check('Home exit keys untouched', all(f in [round(k.co.x,3) for k in y.keyframe_points] for f in [1490,1512]),
      str([round(k.co.x,2) for k in y.keyframe_points]))
print('FAILS',len(fails))
