import ast, os, tempfile
KS = os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/kit-staging')
src = open(os.path.join(KS, 'test_staging.py')).read(); tree = ast.parse(src)
keep = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ('direct_calls7', 'scan_entry7')]
ns = {'_ast': ast, 'os': os, 'DIRECT7': {'check_arrow', 'check_arrows', 'check_world_sizing'},
      'ALLOW7': {'arrow_seat.py', 'world_sizing.py', 'arrow_pair.py', 'test_staging.py', 'catalogue_allow.py'},
      'HERE': KS, 'SKIPDIR7': {'__pycache__', '.git', 'node_modules'}}
exec(compile(ast.Module(body=keep, type_ignores=[]), 'extracted', 'exec'), ns)
dc, scan = ns['direct_calls7'], ns['scan_entry7']

# rev-8 shapes (bad list) + own fold shapes; ALL planted as modules through scan_entry7
BAD = {
 # rev-8 predecessor shapes
 'r8_assign': 'import arrow_seat as S\nf=S.check_arrow\nf(r)\n',
 'r8_getattr_lit': "import arrow_seat as S\ngetattr(S,'check_arrow')(r)\n",
 'r8_getattr_cat': "import arrow_seat as S\ngetattr(S,'check_'+'arrow')(r)\n",
 'r8_getattr_pct': "import arrow_seat as S\ngetattr(S,'check_%s'%'arrow')(r)\n",
 'r8_getattr_fstr': 'import arrow_seat as S\ngetattr(S,f\'check_{"arrow"}\')(r)\n',
 'r8_dict': "import arrow_seat as S\nd={'f':S.check_arrow}\nd['f'](r)\n",
 'r8_fromas': 'from arrow_seat import check_arrow as ca\nca(r)\n',
 'r8_star': 'from arrow_seat import *\ncheck_arrow(r)\n',
 'r8_star_world': 'from world_sizing import *\ncheck_world_sizing(r)\n',
 'r8_relative': 'from .arrow_seat import check_arrows\ncheck_arrows(a,b)\n',
 'r8_vars_sub': "import arrow_seat as S\nvars(S)['check_arrow'](r)\n",
 'r8_dict_sub_cat': "import arrow_seat as S\nS.__dict__['check_'+'arrow'](r)\n",
 'r8_partial': 'import functools, arrow_seat as S\nfunctools.partial(S.check_arrow)(r)\n',
 'r8_dunder_import': "__import__('arrow_seat').check_arrow(r)\n",
 # own fold shapes
 'own_literal': "import world_sizing as W\ngetattr(W,'check_world_sizing')(r)\n",
 'own_concat3': "import arrow_seat as S\ngetattr(S,'check'+'_'+'arrows')(a,b)\n",
 'own_implicit': "import arrow_seat as S\ngetattr(S,'check_' 'arrow')(r)\n",
 'own_pct_tuple': "import arrow_seat as S\ngetattr(S,'check_%s%s'%('arr','ow'))(r)\n",
 'own_pct_whole': "import arrow_seat as S\ngetattr(S,'%s'%'check_arrow')(r)\n",
 'own_fstr_lead': 'import arrow_seat as S\ngetattr(S,f\'{"check"}_arrow\')(r)\n',
 'own_fstr_two': 'import arrow_seat as S\ngetattr(S,f\'check_{"ar"}{"row"}\')(r)\n',
 'own_fstr_bang_s': 'import arrow_seat as S\ngetattr(S,f\'{"check_arrow"!s}\')(r)\n',
 'own_fstr_spec': 'import arrow_seat as S\ngetattr(S,f\'check_{"arrow":s}\')(r)\n',
 'own_split_check': "import arrow_seat as S\ngetattr(S,'che'+'ck_arrow')(r)\n",
 'own_sub_split': "import arrow_seat as S\nS.__dict__['che'+'ck_ar'+'row'](r)\n",
 'own_star': 'from world_sizing import *\ndef g(r): return check_world_sizing(r)\n',
 'own_unparseable': 'def f(:\n  check_arrow(x)\n',
 'own_attrgetter_from': "from operator import attrgetter\nimport arrow_seat as S\nattrgetter('check_arrow')(S)(r)\n",
 'own_getattribute': "import arrow_seat as S\nS.__getattribute__('check_'+'arrow')(r)\n",
}
GOOD = {
 'ok_entry': 'import arrow_pair as P\ndef g(s,a,w): return P.check_unit_arrows(s,a,w)\n',
 'ok_comment': '# check_arrow check_world_sizing\nx=1\n',
 'ok_docstring': '"""check_arrow"""\nx=1\n',
 'ok_getattr_other': "import arrow_seat as S\ngetattr(S,'expected_head')(r)\n",
 'ok_string_alone': "x='check_arrow'\n",
 'ok_dict_key': "d={'check_arrow':1}\n",
 'ok_dynamic': "import arrow_seat as S\ndef g(n,r): return getattr(S,n)(r)\n",
 'ok_dynamic_fstr': 'import arrow_seat as S\ndef g(x,r): return getattr(S,f\'check_{x}\')(r)\n',
}
# flags only (beyond Ravi 17:15 boundary / not claimed)
FLAG = {
 'flag_dict_get': "import arrow_seat as S\nS.__dict__.get('check_arrow')(r)\n",
 'flag_obj_getattr': "import arrow_seat as S\nobject.__getattribute__(S,'check_arrow')(r)\n",
 'flag_fstr_nested_spec': 'import arrow_seat as S\ngetattr(S,f\'check_{"arrow":>{5}}\')(r)\n',
}
with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, 'kit'))
    for group in (BAD, GOOD, FLAG):
        for fn, s in group.items():
            open(os.path.join(d, 'kit', fn + '.py'), 'w').write(s)
    v = scan(d)
    misses = [fn for fn in BAD if not any(fn + '.py' in x for x in v)]
    falsepos = [fn for fn in GOOD if any(fn + '.py' in x for x in v)]
    print('PLANTED bad %d, missed %s' % (len(BAD), misses or 'none'))
    print('PLANTED good %d, false positives %s' % (len(GOOD), falsepos or 'none'))
    for fn in FLAG:
        print('FLAG %-24s %s' % (fn, 'flagged' if any(fn + '.py' in x for x in v) else 'clean (recorded limit)'))
# direct cross-check on the two rev-8 holes
for what, s in [('pct', BAD['r8_getattr_pct']), ('fstr', BAD['r8_getattr_fstr'])]:
    print('DIRECT rev8-%s -> %s' % (what, dc(s)))
proj = os.path.abspath(os.path.join(KS, '..', '..'))
print('LIVE scan ->', scan(proj) or 'clean')
print('VERDICT-PROBE', 'PASS' if not misses and not falsepos else 'FAIL')
