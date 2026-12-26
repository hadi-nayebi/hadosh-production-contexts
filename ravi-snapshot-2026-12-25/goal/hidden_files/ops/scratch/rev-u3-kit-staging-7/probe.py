import ast, copy, os, sys
KS = os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/kit-staging')
sys.path.insert(0, KS)
import arrow_seat as S, arrow_pair as PR, world_sizing as W

SD, L, TR = 0.02, 1.0, 0.5
HL, HB = S.expected_head(SD, L, None)
def triple(ov=None, rk=1.0, world_dims=None, seat_k=1.0, spans=None, life=(10,15)):
    spec={'id':'Head | x','shaft_d':SD,'length':L,'overlap':copy.deepcopy(ov),'surface_z':TR,'clearance':0.0,'head':'standard','sizing':'world'}
    seat={'id':'Head | x','shaft_d':SD,'length':L,'overlap':copy.deepcopy(ov),'head_len':HL*rk*seat_k,'head_base_d':HB*rk*seat_k,'surface_z':TR,'axis_z':TR+HB*rk*seat_k/2}
    rest=world_dims or [HB*rk,HB*rk,HL*rk]
    world={'name':'Head | x','sizing':'world','life':life,'fcurves':[],'dims':{f:list(rest) for f in range(life[0],life[1]+1)},'shaft_d':SD,'length':L,'overlap':copy.deepcopy(ov)}
    if spans: world['size_spans']=spans; world['fcurves']=['scale']
    return spec,seat,world

def show(label, r): print('%-58s %s' % (label, 'PASS []' if r==[] else 'REFUSED: '+r[0][:110]))

sp,se,wo = triple(); show('A1 honest none', PR.check_arrow_pair(sp,se,wo))
sp,se,wo = triple(world_dims=[HL,HB,HB]); show('A2 world dims axis-permuted [hl,hb,hb]', PR.check_arrow_pair(sp,se,wo))
sp,se,wo = triple(seat_k=1.019, world_dims=[HB*0.981,HB*0.981,HL*0.981])
show('A3 tolerance stack seat x1.019 vs world x0.981 (diff %.1f%%)' % (100*(1.019/0.981-1)), PR.check_arrow_pair(sp,se,wo))
sp,se,wo = triple(world_dims=[HB*1.019,HB*0.981,HL]); show('A4 elliptical base +1.9%/-1.9%', PR.check_arrow_pair(sp,se,wo))
sp,se,wo = triple(world_dims=[HB*0.5]*2+[HL*0.5]); wo['size_spans']='bogus'
show('A5 malformed size_spans + world x0.5', PR.check_arrow_pair(sp,se,wo))
sp,se,wo = triple(); wo['dims'][12]=[HB,HB,HL*0.5]
show('A6 one settled frame length x0.5', PR.check_arrow_pair(sp,se,wo))
sp,se,wo = triple(); wo['fcurves']=['delta_scale']
show('A7 delta_scale animated, no span, dims constant', PR.check_arrow_pair(sp,se,wo))
sp,se,wo = triple(); wo['fcurves']=['rotation_euler']; wo['dims']={f:([HB,HB,HL] if f<13 else [HL,HB,HB]) for f in range(10,16)}
show('A8 rotation swaps bbox axes mid-life', PR.check_arrow_pair(sp,se,wo))
# settled_dims alone on shapes head_tie would see if world check were bypassed
print('A9 settled_dims malformed-span record:', W.settled_dims({'name':'x','life':(1,2),'dims':{1:[1,1,1],2:[1,1,1]},'size_spans':'bogus'}))
print('A10 settled_dims bool frame key:', W.settled_dims({'name':'x','life':(1,1),'dims':{True:[1,1,1]}}))

# --- scanner: extract direct_calls7/scan_entry7 from test_staging.py and exec them as-is
src = open(os.path.join(KS,'test_staging.py')).read()
tree = ast.parse(src)
keep = [n for n in tree.body if isinstance(n,(ast.FunctionDef,)) and n.name in ('direct_calls7','scan_entry7')]
ns = {'_ast': ast, 'os': os, 'DIRECT7': {'check_arrow','check_arrows','check_world_sizing'},
      'ALLOW7': {'arrow_seat.py','world_sizing.py','arrow_pair.py','test_staging.py','catalogue_allow.py'},
      'HERE': KS, 'SKIPDIR7': {'__pycache__','.git','node_modules'}}
exec(compile(ast.Module(body=keep, type_ignores=[]), 'extracted', 'exec'), ns)
dc, scan = ns['direct_calls7'], ns['scan_entry7']
cases = [
 ('import arrow_seat as S\nS.check_arrow(r)\n','attr call (builder known-bad)'),
 ('from arrow_seat import check_arrow as ca\nca(r)\n','from-import as alias'),
 ('import arrow_seat as S\nf = S.check_arrow\nf(r)\n','assignment alias f=S.check_arrow'),
 ("import arrow_seat as S\ngetattr(S, 'check_arrow')(r)\n",'getattr literal'),
 ("import arrow_seat as S\ngetattr(S, 'check_' + 'arrow')(r)\n",'getattr concatenated (prefilter too)'),
 ("import arrow_seat as S\nd = {'f': S.check_arrow}\nd['f'](r)\n",'dict dispatch'),
 ('import arrow_pair as P\nP._S.check_arrow(r)\n','re-export via arrow_pair._S'),
 ('from arrow_pair import _S\n_S.check_arrow(r)\n','from arrow_pair import _S'),
 ('import importlib\nm = importlib.import_module("arrow_seat")\nm.check_arrow(r)\n','importlib attr call'),
 ('from arrow_seat import *\ncheck_arrow(r)\n','star import bare call'),
]
for s,what in cases:
    print('B  %-46s scanner %s' % (what, dc(s) or 'MISSES'))
# planted gate module using assignment alias, scanned as a tree
import tempfile
with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d,'kit'))
    open(os.path.join(d,'kit','gate_alias.py'),'w').write('import arrow_seat as S\nf = S.check_arrow\ndef gate(r):\n    return f(r)\n')
    open(os.path.join(d,'kit','gate_getattr.py'),'w').write("import arrow_seat as S\ndef gate(r):\n    return getattr(S, 'check_' + 'arrow')(r)\n")
    print('B  planted alias/getattr gate modules scan ->', scan(d) or 'MISSES BOTH')
