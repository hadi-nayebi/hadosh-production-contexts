import copy, itertools, json, os, sys
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT,'unit2-build'))
import check_set_link as C
spec=json.load(open(C.SPEC))
DRAWS=C.COLLECTION_DRAWS  # collection contents are set design facts, not under test

def builder(base, movers):
    """Independent L1_sets model: returns (crash_reason|None, sign, tray).
    Mirrors build_unit.py:109-121: .items(), cname resolution, root=
    members[0], 'Instance | '+root, place_like(layout[root]), rest lookup
    by root name inside the instanced collection."""
    sign,tray=DRAWS[base]['sign'],DRAWS[base]['tray']
    try: items=movers.items()
    except AttributeError: return ('rigid_movers.items()',sign,tray)
    for g,v in items:
        try: cname=v.get('collection') or v['how'].split("'")[1]
        except Exception as e: return ('resolve %s'%type(e).__name__,sign,tray)
        try: root=v['members'][0]
        except Exception as e: return ('members[0] %s'%type(e).__name__,sign,tray)
        if not isinstance(cname,str) or cname not in DRAWS: return ('unknown collection %r'%cname,sign,tray)
        # instance_rigid(sc, lib, cname, 'Instance | ' + root)
        try: _='Instance | '+root
        except TypeError: return ('root not str: %r'%root,sign,tray)
        # place_like(emp, layout['objects'][root]); rest=[o.name==root][0]
        # root must be a real object name in that collection/layout; the
        # only roots this spec family uses are long 'X | Y' style names.
        # A 1-char root (members as string) or empty root cannot be one.
        if len(root)<3: return ('root %r not an object name'%root,sign,tray)
        sign+=DRAWS[cname]['sign']; tray+=DRAWS[cname]['tray']
    return (None,sign,tray)

def check_passes(base,movers):
    m=copy.deepcopy(spec); m['library']['collection']=base
    m['groups']['rigid_movers']=copy.deepcopy(movers)
    return C.problems(m)==[]

sign={'collection':'Back bench sign','members':['B007 | On the back bench']}
tray={'collection':'Ceramic tray','members':['Ceramic tray | root']}
variants={
 'ok':lambda e:copy.deepcopy(e),
 'members-string':lambda e:dict(e,members=e['members'][0]),
 'members-[int]':lambda e:dict(e,members=[123]),
 'members-[None]':lambda e:dict(e,members=[None]),
 'members-[list]':lambda e:dict(e,members=[['root']]),
 'members-[dict]':lambda e:dict(e,members=[{}]),
 'members-[bool]':lambda e:dict(e,members=[True]),
 'members-[empty-str]':lambda e:dict(e,members=['']),
 'members-dict':lambda e:dict(e,members={'0':e['members'][0]}),
 'members-None':lambda e:dict(e,members=None),
 'collection-int':lambda e:dict(e,collection=123),
 'collection-list':lambda e:dict(e,collection=[e['collection']]),
 'how-int':lambda e:{'how':123,'members':e['members']},
 'how-list':lambda e:{'how':["'Back bench sign'"],'members':e['members']},
 'extra-fields':lambda e:dict(e,zzz=1),
}
mismatch=[]; total=0
for base in ('Workshop set','Workshop environment'):
  for (sn,sv),(tn,tv) in itertools.product(variants.items(),repeat=2):
    movers={'a':sv(sign),'b':tv(tray)}; total+=1
    crash,s,t=builder(base,movers)
    builder_ok=(crash is None and s==1 and t==1)
    cp=check_passes(base,movers)
    if cp!=builder_ok:
        mismatch.append((base,sn,tn,'check PASS' if cp else 'check FAIL',
                         'builder crash: '+crash if crash else 'builder draws %d/%d'%(s,t)))
  # single / zero movers and whole-set shapes
  for name,movers in [('none',{}),('sign',{'a':sign}),('tray',{'b':tray}),
      ('whole',{'w':{'collection':'Workshop set','members':['Workshop | root']}}),
      ('env-mv',{'w':{'collection':'Workshop environment','members':['Workshop | root']}})]:
    total+=1; crash,s,t=builder(base,movers)
    builder_ok=(crash is None and s==1 and t==1); cp=check_passes(base,movers)
    if cp!=builder_ok:
        mismatch.append((base,name,'','check PASS' if cp else 'check FAIL',
                         'builder crash: '+crash if crash else 'builder draws %d/%d'%(s,t)))
print('shapes',total,'mismatches',len(mismatch))
for m in mismatch: print(m)
