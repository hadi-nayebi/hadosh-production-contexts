import json, copy, sys
sys.path.insert(0, 'unit2-build'); import check_dump as C
iv0 = json.load(open('unit2-build/dump/dump-FIX1.json'))
ne = json.load(open('unit2-build/dump/fix1.json'))['not_evaluated']
def fac(iv): return [x for x in iv['scene']['compositor_nodes']['anim']['fcurves'] if x['path']==C.FAC_PATH][0]
def fc(path, iv0=0.0, iv1=0.0, ivs=None):
    return {'path':path,'idx':0,'nkeys':2,'span':[1,2748],'interp':['CONSTANT'],'max_consec_frame_keys':1,'mods':[],
            'intervals':ivs or [[600,601]],'vmin':0.0,'vmax':1.0,'v_first':iv0,'v_last':iv1}
r=[]
def run(name, mut, expect_fail=True):
    iv = copy.deepcopy(iv0); mut(iv)
    f = C.clear_copy_fails(ne, 297, iv); ok = bool(f)==expect_fail; r.append(ok)
    print('%-4s %-66s fails=%d %s' % ('OK' if ok else 'MISS', name, len(f), (f[:1] if f else '')))
run('control live reference', lambda iv: None, False)
# scene-level animation the dump records (scene.anim): toggles that change the picture outside Fac intervals
run('scene anim keys view_layers["ViewLayer"].use off mid-film', lambda iv: iv['scene'].__setitem__('anim', {'action':'A','fcurves':[fc('view_layers["ViewLayer"].use',1.0,1.0,[[600,601],[700,701]])]}))
run('scene anim keys view_layers["Under the prints"].use', lambda iv: iv['scene'].__setitem__('anim', {'action':'A','fcurves':[fc('view_layers["Under the prints"].use',0.0,0.0)]}))
run('scene anim keys use_nodes (compositor) ', lambda iv: iv['scene'].__setitem__('anim', {'action':'A','fcurves':[fc('use_nodes',1.0,1.0)]}))
run('scene driver on node_tree.nodes["Mix"] Fac via scene', lambda iv: iv['scene'].__setitem__('anim', {'drivers':[{'path':'node_tree.nodes["Mix"].inputs[0].default_value','idx':0,'type':'SCRIPTED','expr':'0.5','vars':[]}]}))
run('scene NLA', lambda iv: iv['scene'].__setitem__('anim', {'nla':[['t',[['s','X',1,2748]]]]}))
# Fac fcurve shape edge cases
run('Fac vmax 0 (no fade) but intervals present', lambda iv: fac(iv).update(vmax=0.0))
run('Fac idx 1 path dup with idx (same path) ', lambda iv: iv['scene']['compositor_nodes']['anim']['fcurves'].append(dict(fac(iv), idx=1)))
run('Fac v_first = -0.0 (zero ok)', lambda iv: fac(iv).update(v_first=-0.0), False)
run('Fac v_first bool True', lambda iv: fac(iv).update(v_first=True))
run('Fac vmin NaN', lambda iv: fac(iv).update(vmin=float('nan')))
run('Fac v_last NaN', lambda iv: fac(iv).update(v_last=float('nan')))
run('Fac mods muted-list empty string', lambda iv: fac(iv).update(mods=['']))
run('compositor drivers empty list (no driver)', lambda iv: iv['scene']['compositor_nodes']['anim'].__setitem__('drivers', []), False)
run('compositor anim action from library', lambda iv: iv['scene']['compositor_nodes']['anim'].__setitem__('action_lib', 'lib/x.blend'), False)
run('view layer names reversed order', lambda iv: iv['scene'].__setitem__('view_layers', [['Under the prints',True],['ViewLayer',True]]))
run('compositor types w/ dup RLayers (dedup: invisible, unproven #1)', lambda iv: None, False)
print('MISSES', r.count(False), 'of', len(r))
