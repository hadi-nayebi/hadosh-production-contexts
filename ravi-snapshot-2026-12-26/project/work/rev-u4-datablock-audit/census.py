import csv, json, collections, importlib.util, os
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
spec=importlib.util.spec_from_file_location("audit",os.path.join(PROJ,"work/u4-datablock-audit/audit.py"))
A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
rows=list(csv.DictReader(open(os.path.join(PROJ,"work/u4-datablock-audit/datablocks.csv"))))
num=lambda s: None if s in ('','None') else float(s)
print('rows',len(rows),'families',dict(sorted(collections.Counter(r['family'] for r in rows).items())))
print('verdicts',dict(collections.Counter(r['verdict'] for r in rows)))
print('users0',sum(num(r['users'])==0 for r in rows),'lib_nonlocal',sum(r['lib'] not in ('local','') for r in rows),
 'packed',sum(r['packed']=='True' for r in rows),'users_none',sum(num(r['users']) is None for r in rows),
 'users_one',sum(num(r['users'])==1 for r in rows),'users_max',max(num(r['users']) for r in rows if num(r['users']) is not None))
une=[r for r in rows if num(r['users']) is not None and num(r['refs']) is not None and num(r['users'])!=num(r['refs'])]
print('users_ne_refs',len(une),dict(collections.Counter(r['family'] for r in une)))
shared=[r for r in rows if '+' in r['shared_families']]
print('shared_rows',len(shared),'shared_names',len({r['name'] for r in shared}))
print('dup_family_name',len(rows)-len({(r['family'],r['name']) for r in rows}))
print('users_none_families',dict(collections.Counter(r['family'] for r in rows if num(r['users']) is None)))
d=json.load(open(os.path.join(PROJ,"unit4-build/dump/dump-v3.json")))
kinds=collections.Counter(o['data'].get('kind') for o in d['objects'] if 'name' in o['data'])
print('data_kinds',dict(kinds),'count_outside',sum(n for k,n in kinds.items() if k not in A.FAMILIES))
print('csv_families_outside_claimed',sum(1 for r in rows if r['family'] not in A.FAMILIES))
base=dict(family="MESH",name="Plant",users=1,lib="local",packed=None,refs=1,drawn_refs=1,duplicate=False)
plants=[("Mesh mixed case",dict(family="Mesh")),("MESH trailing space",dict(family="MESH ")),
 ("NODEGROUP joined",dict(family="NODEGROUP")),("ARMATURE",dict(family="ARMATURE")),
 ("users 0.0",dict(users=0.0)),("users -0.0",dict(users=-0.0)),
 ("mesh users None",dict(users=None)),("mesh lib None",dict(lib=None)),
 ("lib LOCAL caps",dict(lib="LOCAL")),("lib empty",dict(lib="")),
 ("packed int 1",dict(packed=1)),("name space",dict(name=" ")),
 ("refs fractional",dict(refs=1.5)),("drawn>refs",dict(drawn_refs=9,refs=1)),
 ("duplicate string",dict(duplicate="yes")),("users huge",dict(users=10**9)),
 ("family list",dict(family=["MESH"])),("lib list",dict(lib=["local"]))]
for label,over in plants:
    rec=dict(base,**over); print('plant',label,'class',A.classify(rec),'verdict',A.judge(rec))
