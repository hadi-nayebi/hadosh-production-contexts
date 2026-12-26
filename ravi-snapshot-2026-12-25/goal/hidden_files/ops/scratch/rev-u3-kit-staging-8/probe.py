import ast, os, sys, tempfile
KS=os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/kit-staging')
# 1) predecessor probe as-is (A head-tie + B scanner shapes + planted)
print('=== predecessor probe.py as-is ===')
exec(compile(open(os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops/scratch/rev-u3-kit-staging-7/probe.py')).read(),'pred','exec'),{'__name__':'__main__'})
print('=== own probe ===')
src=open(os.path.join(KS,'test_staging.py')).read(); tree=ast.parse(src)
keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('direct_calls7','scan_entry7')]
ns={'_ast':ast,'os':os,'DIRECT7':{'check_arrow','check_arrows','check_world_sizing'},
 'ALLOW7':{'arrow_seat.py','world_sizing.py','arrow_pair.py','test_staging.py','catalogue_allow.py'},
 'HERE':KS,'SKIPDIR7':{'__pycache__','.git','node_modules'}}
exec(compile(ast.Module(body=keep,type_ignores=[]),'extracted','exec'),ns)
dc,scan=ns['direct_calls7'],ns['scan_entry7']
bad=[
 ('assignment alias','import arrow_seat as S\nf=S.check_arrow\nf(r)\n'),
 ('getattr literal',"import arrow_seat as S\ngetattr(S,'check_arrow')(r)\n"),
 ('getattr concat',"import arrow_seat as S\ngetattr(S,'check_'+'arrow')(r)\n"),
 ('getattr %-format',"import arrow_seat as S\ngetattr(S,'check_%s'%'arrow')(r)\n"),
 ('getattr f-string const part',"import arrow_seat as S\ngetattr(S,f'check_{\"arrow\"}')(r)\n"),
 ('dict dispatch',"import arrow_seat as S\nd={'f':S.check_arrow}\nd['f'](r)\n"),
 ('from-import as','from arrow_seat import check_arrow as ca\nca(r)\n'),
 ('star defining','from arrow_seat import *\ncheck_arrow(r)\n'),
 ('star world','from world_sizing import *\ncheck_world_sizing(r)\n'),
 ('relative from-import','from .arrow_seat import check_arrows\ncheck_arrows(a,b)\n'),
 ('vars subscript',"import arrow_seat as S\nvars(S)['check_arrow'](r)\n"),
 ('__dict__ subscript concat',"import arrow_seat as S\nS.__dict__['check_'+'arrow'](r)\n"),
 ('partial alias','import functools, arrow_seat as S\nfunctools.partial(S.check_arrow)(r)\n'),
 ('__import__ attr',"__import__('arrow_seat').check_arrow(r)\n"),
 # beyond named shapes -> flags only
 ('FLAG __dict__.get literal',"import arrow_seat as S\nS.__dict__.get('check_arrow')(r)\n"),
 ('FLAG object.__getattribute__', "import arrow_seat as S\nobject.__getattribute__(S,'check_arrow')(r)\n"),
]
for what,s in bad: print('BAD  %-34s direct=%s'%(what,dc(s) or 'MISSES'))
good=[
 ('entry point','import arrow_pair as P\nP.check_unit_arrows(s,a,w)\n'),
 ('comment','# check_arrow check_world_sizing\nx=1\n'),
 ('docstring','"""check_arrow"""\nx=1\n'),
 ('getattr other',"import arrow_seat as S\ngetattr(S,'expected_head')(r)\n"),
 ('string literal alone',"x='check_arrow'\n"),
 ('dict key alone',"d={'check_arrow':1}\n"),
]
for what,s in good: print('GOOD %-34s direct=%s'%(what,dc(s) or 'clean'))
# planted tree: scan_entry7 incl prefilter
with tempfile.TemporaryDirectory() as d:
 os.makedirs(os.path.join(d,'kit'))
 files={
  'gate_assign.py':'import arrow_seat as S\nf=S.check_arrow\ndef g(r): return f(r)\n',
  'gate_getattr_cat.py':"import arrow_seat as S\ndef g(r): return getattr(S,'check_'+'arrow')(r)\n",
  'gate_getattr_pct.py':"import arrow_seat as S\ndef g(r): return getattr(S,'check_%s'%'arrow')(r)\n",
  'gate_getattr_fstr.py':'import arrow_seat as S\ndef g(r): return getattr(S,f\'check_{"arrow"}\')(r)\n',
  'gate_dict.py':"import arrow_seat as S\nd={'f':S.check_world_sizing}\n",
  'gate_fromas.py':'from world_sizing import check_world_sizing as cw\ndef g(r): return cw(r)\n',
  'gate_star.py':'from arrow_seat import *\ndef g(r): return check_arrows(a,b)\n',
  'clean_entry.py':'import arrow_pair as P\n# check_arrow mentioned\ndef g(s,a,w): return P.check_unit_arrows(s,a,w)\n',
  'clean_other.py':"import arrow_seat as S\ndef g(r): return getattr(S,'expected_head')(r)\n",
 }
 for fn,s in files.items(): open(os.path.join(d,'kit',fn),'w').write(s)
 v=scan(d); print('PLANTED scan ->',v)
 for fn in files: print('PLANTED %-24s %s'%(fn,'FLAGGED' if any(fn in x for x in v) else 'clean'))
# live scan
proj=os.path.abspath(os.path.join(KS,'..','..'))
print('LIVE scan ->',scan(proj) or 'clean')
