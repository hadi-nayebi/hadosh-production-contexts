import json, copy, sys, os
sys.path.insert(0, 'unit2-build'); import check_dump as C
iv0 = json.load(open('unit2-build/dump/dump-FIX1.json'))
h = json.load(open('unit2-build/dump/fix1.json')); ne = h['not_evaluated']
def run(name, mut, expect_fail=True):
    iv = copy.deepcopy(iv0); mut(iv)
    f = C.clear_copy_fails(ne, 297, iv)
    ok = bool(f) == expect_fail
    print('%-4s %-55s fails=%d %s' % ('OK' if ok else 'MISS', name, len(f), (f[:1] if f else '')))
    return ok
def fac(iv): return [x for x in iv['scene']['compositor_nodes']['anim']['fcurves'] if x['path']==C.FAC_PATH][0]
r = []
r.append(run('control: live reference', lambda iv: None, expect_fail=False))
r.append(run('driver on Fac (overrides fcurve)', lambda iv: iv['scene']['compositor_nodes']['anim'].__setitem__('drivers',[{'path':C.FAC_PATH,'idx':0,'type':'SCRIPTED','expr':'0.5','vars':[]}])))
r.append(run('NLA strip on compositor tree', lambda iv: iv['scene']['compositor_nodes']['anim'].__setitem__('nla',[['t',[['s','Other',1,2748]]]])))
r.append(run('Fac held 0.5 at frame 1 (v_first)', lambda iv: fac(iv).update(v_first=0.5)))
r.append(run('Fac held 0.5 at end (v_last)', lambda iv: fac(iv).update(v_last=0.5)))
r.append(run('Fac vmin negative (overshoot)', lambda iv: fac(iv).update(vmin=-0.2)))
r.append(run('Fac fcurve with modifier', lambda iv: fac(iv).update(mods=['NOISE'])))
r.append(run('scene camera/compositor off -> irrelevant(pass ok)', lambda iv: iv['scene'].update(compositor=False), expect_fail=False))
print('MISSES', r.count(False), 'of', len(r))
