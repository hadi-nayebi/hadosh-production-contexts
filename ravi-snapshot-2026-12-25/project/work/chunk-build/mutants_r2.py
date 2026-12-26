import sys,subprocess,shutil,os
T=sys.argv[1];p=os.path.join(T,'kit','chunk_scope.py');orig=open(p).read()
M=[('no-descendants',"    todo = list(out)\n","    todo = []\n"),
('no-leader-rig',"        for n in sorted(leader_names(lid)):","        for n in [lid]:"),
('material-owner-ignored',"else M if kind == 'MATERIAL' else {}","else {}"),
('no-material-closure',"    M = unbuilt_materials(skip_ent, kept_ent, lay_objs, U)","    M = {}"),
('nan-passes',"    if bad.any():\n        f, j","    if False:\n        f, j"),
('label-hardcoded',"    label = label or dump_label(spec_dir, dump_dir)","    label = label or 'v6'"),
('no-disk-verify',"    verify_scoped(out_dir)                         # proof","    pass  # verify_scoped(out_dir)                         # proof"),
('no-walk',"    if left:\n        raise ScopeError('kept rows","    if False:\n        raise ScopeError('kept rows"),
('no-recheck',"        if o in spans and any(r0 <= b and r1 >= a for r0, r1 in spans[o]):","        if False:"),
('no-emptied-drop',"                dropped.append(dict(path=p, object=None, why='every member of %s unbuilt' % emptied)); continue","                pass"),
('not-eval-kept',"        out['spans'].pop(k, None)","        pass"),
('arrowhead-missing',"        for n in sorted(arrow_names(aid) | {t % aid for t in MAP_OWNERS}):","        for n in sorted({t % aid for t in MAP_OWNERS}):"),
]
for name,a,b in M:
    assert orig.count(a)==1,(name)
    open(p,'w').write(orig.replace(a,b))
    r=subprocess.run([sys.executable,os.path.join(T,'kit','test_chunk_scope.py')],capture_output=True,text=True,timeout=300)
    fails=[l.split(' --')[0] for l in r.stdout.splitlines() if l.startswith('FAIL') or 'Traceback' in l]
    print('KILLED' if r.returncode else 'SURVIVED', name, fails[:3] or r.stderr[-200:])
open(p,'w').write(orig)
