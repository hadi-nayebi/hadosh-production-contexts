"""Code-structure scanners (report tier) -- plain Python. Split from kit/test_staging.py (SYS-GATE-FILM-ONLY-2).

Reference values from unit3-build/FIX-PATTERNS.md; known-bads are the v6
values quoted there (FRAME-AUDIT rows 5/6/7a/7b, X2-X3). Each check must
PASS its reference and FAIL every known-bad; then the known-bad catalogue
(ops/known_bad_shapes.assert_all_fail) probes each check's input.

Run: python3 kit/test_staging_imports.py (CI check staging-imports, tier report). K7 single-entry-point AST scan
(no gate/builder calls arrow_seat/world_sizing checks directly) and K7 staging-import scan. Since
KIT-RETIRE-NONIMPORTABLE the staging copies are *.py.retired, so the import scan is a backstop, not the fix.
"""
import copy
import math
import os
import sys
import ast as _ast

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))

import arrow_seat as S        # noqa: E402
import leader_rig as L        # noqa: E402
import world_sizing as W      # noqa: E402
from known_bad_shapes import assert_all_fail  # noqa: E402

FAILS = []
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILS.append(what)


def raises(fn, what):
    N[0] += 1
    try:
        fn()
    except ValueError:
        return
    except Exception as e:  # unnamed crash is a failure
        FAILS.append('%s: crashed %s' % (what, type(e).__name__))
        return
    FAILS.append('%s: did not refuse' % what)



# K7 single entry point (strengthened U3-KIT-STAGING-8/-9, REV-U3-KIT-STAGING-7/-8 holes): no gate/builder
# module uses the module checks directly, through any plain alias shape. AST scan of every .py
# under the project; allowed: the kit/ defining modules, arrow_pair, kit tests/probes/
# catalogue data. Historical probes and retired/ copies under unit3-build/kit-staging/ are
# archive, not live gate code (KIT-MERGE-STAGING-2): exempt from this scan, and the
# staging-import scan below proves no live file imports from there. Flagged outside those: ANY Attribute/Name reference to a module check (call,
# assignment alias f = S.check_arrow, dict dispatch {'f': S.check_arrow}, re-export P._S.check_arrow),
# from-imports of one (incl. as-alias and star import from a defining module), and getattr /
# __getattribute__ / subscript with a constant-folded string naming one ('check_arrow',
# 'check_' + 'arrow', implicit concat, 'check_%s' % 'arrow', f'check_{"arrow"}'). Entry-point call
# and comment/docstring mentions pass. Boundary (Ravi 17:15): dynamically computed names beyond
# constant folding and deliberate obfuscation are out of scope -- this guards against accidental
# direct calls in our own gate code. scan_entry7 parses EVERY .py file (no byte prefilter: the
# REV-U3-KIT-STAGING-8 %-format gate module evaded the old split-name prefilter, and any prefilter
# narrower than the detector is a hole by construction). A file that cannot be parsed but names a
# check (check/arrow/sizing bytes) fails closed.
DIRECT7 = {'check_arrow', 'check_arrows', 'check_world_sizing'}
ALLOW7 = {'arrow_seat.py', 'world_sizing.py', 'arrow_pair.py', 'test_arrow_logic.py', 'test_staging_imports.py',
          'catalogue_allow.py'}   # SYS-GATE-FILM-ONLY-2 split: arrow logic tests call the checks; this file plants them
PROJ7 = os.path.dirname(HERE)   # kit/ is the one home (KIT-MERGE-STAGING-2)
STAGE_REL7 = os.path.join('unit3-build', 'kit-staging')   # archive only: probes + retired/
SKIPDIR7 = {'__pycache__', '.git', 'node_modules'}


def direct_calls7(src):
    """[(lineno, name)] of references to the module checks in source text; raises SyntaxError."""
    def const_str(node):
        """Constant-folded string value of an expression, or None if not a plain constant."""
        if isinstance(node, _ast.Constant) and isinstance(node.value, str):
            return node.value
        if isinstance(node, _ast.BinOp) and isinstance(node.op, _ast.Add):
            a, b = const_str(node.left), const_str(node.right)
            return a + b if a is not None and b is not None else None
        if isinstance(node, _ast.BinOp) and isinstance(node.op, _ast.Mod):
            fmt = const_str(node.left)
            vals = node.right.elts if isinstance(node.right, _ast.Tuple) else [node.right]
            vals = [const_str(v) for v in vals]
            if fmt is None or any(v is None for v in vals):
                return None
            try:
                return fmt % tuple(vals)
            except (TypeError, ValueError):
                return None
        if isinstance(node, _ast.JoinedStr):   # f-string of constant parts only
            parts = [const_str(v) for v in node.values]
            return ''.join(parts) if all(p is not None for p in parts) else None
        if isinstance(node, _ast.FormattedValue):   # {<constant>} inside an f-string
            inner = const_str(node.value)
            if inner is None:
                return None
            if node.conversion == 114:      # !r
                inner = repr(inner)
            elif node.conversion == 97:     # !a
                inner = ascii(inner)
            elif node.conversion not in (-1, 115):   # none / !s
                return None
            if node.format_spec is not None:
                spec = const_str(node.format_spec)
                if spec is None:
                    return None
                try:
                    inner = format(inner, spec)
                except (TypeError, ValueError):
                    return None
            return inner
        return None

    out = []
    for n in _ast.walk(_ast.parse(src)):
        if isinstance(n, _ast.Attribute) and n.attr in DIRECT7:
            out.append((n.lineno, n.attr))
        elif isinstance(n, _ast.Name) and n.id in DIRECT7:
            out.append((n.lineno, n.id))
        elif isinstance(n, _ast.ImportFrom):
            hit = [a.name for a in n.names if a.name in DIRECT7]
            leaf = (n.module or '').rsplit('.', 1)[-1]
            if any(a.name == '*' for a in n.names) and leaf in ('arrow_seat', 'world_sizing'):
                hit.append('* from ' + leaf)
            if hit:
                out.append((n.lineno, 'import ' + ','.join(hit)))
        elif isinstance(n, _ast.Call):
            fn = n.func.id if isinstance(n.func, _ast.Name) else getattr(n.func, 'attr', None)
            arg = None
            if fn == 'getattr':
                arg = n.args[1] if len(n.args) >= 2 else next(
                    (k.value for k in n.keywords if k.arg == 'name'), None)
            elif fn in ('__getattribute__', 'attrgetter') and n.args:
                arg = n.args[0]
            if arg is not None:
                nm = const_str(arg)
                if nm in DIRECT7:
                    out.append((n.lineno, 'getattr ' + nm))
        elif isinstance(n, _ast.Subscript):
            nm = const_str(n.slice)
            if nm in DIRECT7:
                out.append((n.lineno, 'subscript ' + nm))
    return sorted(set(out))


def scan_entry7(root):
    # No prefilter: every .py file is parsed, so the scan is a superset of direct_calls7 by
    # construction (a byte prefilter missed 'check_%s' % 'arrow', REV-U3-KIT-STAGING-8).
    viol = []
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in SKIPDIR7]
        for f in fs:
            if not f.endswith('.py'):
                continue
            path = os.path.join(d, f)
            if os.path.dirname(path) == HERE and (f in ALLOW7 or f.startswith('probe_')):
                continue
            _rel7 = os.path.relpath(path, root)
            if _rel7.startswith(STAGE_REL7 + os.sep) and \
                    (f.startswith('probe_') or os.path.dirname(_rel7) ==
                     os.path.join(STAGE_REL7, 'retired')):
                continue   # historical probe / retired copy: archive, never imported (scan below)
            try:
                b = open(path, 'rb').read()
            except OSError:
                continue
            try:
                hits = direct_calls7(b)   # bytes: ast honours the coding cookie
            except (SyntaxError, ValueError):
                hits = ([(0, 'unparseable file naming a module check')]
                        if any(t in b for t in (b'check', b'arrow', b'sizing')) else [])
            viol += ['%s:%d %s' % (os.path.relpath(path, root), ln, nm) for ln, nm in hits]
    return viol

_v7 = scan_entry7(PROJ7)
ok(not _v7, 'K7 single entry point: no module outside kit/ uses check_arrow/check_arrows/'
   'check_world_sizing directly, in any alias shape (use arrow_pair.check_unit_arrows): %s' % _v7[:5])
# known-bads for the scanner itself (it must not pass vacuously): every alias shape in the
# claim_proof enumeration, planted as source text
for _src, _what in (('import world_sizing as W\nW.check_world_sizing(r)\n', 'attribute call'),
                    ('from arrow_seat import check_arrow\n', 'from-import'),
                    ('from arrow_seat import check_arrow as ca\nca(r)\n', 'from-import as alias'),
                    ('import arrow_seat\nx = arrow_seat.check_arrows(a, b)\n', 'check_arrows call'),
                    ('def f(r):\n    return check_arrow(r)\n', 'bare-name call'),
                    ('import arrow_seat as S\nf = S.check_arrow\nf(r)\n', 'assignment alias'),
                    ("import arrow_seat as S\ngetattr(S, 'check_arrow')(r)\n", 'getattr literal'),
                    ("import arrow_seat as S\ngetattr(S, 'check_' + 'arrow')(r)\n", 'getattr concatenated'),
                    ("import arrow_seat as S\ngetattr(S, 'check_' 'arrow')(r)\n", 'getattr implicit concat'),
                    ("import arrow_seat as S\ngetattr(S, 'check_%s' % 'arrow')(r)\n", 'getattr %-format'),
                    ("import arrow_seat as S\nd = {'f': S.check_arrow}\nd['f'](r)\n", 'dict dispatch'),
                    ("import arrow_seat as S\nS.__dict__['check_' + 'arrow'](r)\n", 'subscript concatenated'),
                    ('import arrow_pair as P\nP._S.check_arrow(r)\n', 're-export via arrow_pair._S'),
                    ('from arrow_pair import _S\n_S.check_arrow(r)\n', 'from arrow_pair import _S'),
                    ('import importlib\nm = importlib.import_module("arrow_seat")\nm.check_arrow(r)\n',
                     'importlib attribute call'),
                    ('from arrow_seat import *\ncheck_arrow(r)\n', 'star import bare call'),
                    ('from world_sizing import *\n', 'star import from defining module'),
                    ("import arrow_seat as S\nS.__getattribute__('check_' + 'arrow')(r)\n",
                     '__getattribute__ concatenated'),
                    ("import operator, arrow_seat as S\noperator.attrgetter('check_arrow')(S)(r)\n",
                     'attrgetter literal'),
                    ("import arrow_seat as S\ngetattr(object=S, name='check_arrow')(r)\n",
                     'getattr keyword name'),
                    ("import arrow_seat as S\ngetattr(S, f'check_{\"arrow\"}')(r)\n",
                     'getattr f-string constant part'),
                    ("import arrow_seat as S\ngetattr(S, f'{\"check\"}_arrow')(r)\n",
                     'getattr f-string leading constant'),
                    ("import arrow_seat as S\ngetattr(S, f'check_{\"ar\"}{\"row\"}')(r)\n",
                     'getattr f-string two constant parts'),
                    ("import arrow_seat as S\ngetattr(S, f'{\"check_arrow\"!s}')(r)\n",
                     'getattr f-string !s conversion'),
                    ("import arrow_seat as S\ngetattr(S, f'check_{\"arrow\":s}')(r)\n",
                     'getattr f-string constant format_spec'),
                    ("import arrow_seat as S\ngetattr(S, 'che' + 'ck_arrow')(r)\n",
                     'getattr split inside check'),
                    ("import arrow_seat as S\nS.__dict__['che' + 'ck_ar' + 'row'](r)\n",
                     'subscript split inside check and arrow')):
    ok(direct_calls7(_src) != [], 'K7 scanner catches %s' % _what)
ok(direct_calls7('import arrow_pair as P\nP.check_unit_arrows(s, a, w)\n# check_arrow in a comment\n'
                 '"""check_world_sizing in a docstring"""\n') == [],
   'K7 scanner: entry-point call, comment and docstring mentions are not violations')
ok(direct_calls7("import arrow_seat as S\ngetattr(S, 'expected_head')(r)\n") == [],
   'K7 scanner: getattr of a non-check name is not a violation')
_tmp7 = os.path.join('/tmp', 'k7scan')
os.makedirs(os.path.join(_tmp7, 'kit'), exist_ok=True)
# Every claimed fold shape planted as a gate MODULE through scan_entry7 (not direct_calls7 source
# text alone: the prefilter was part of the scanner, REV-U3-KIT-STAGING-8), plus alias shapes.
_PLANT7 = {
    'gate_x.py': 'import world_sizing as W\nW.check_world_sizing(r)\n',
    'gate_alias.py': 'import arrow_seat as S\nf = S.check_arrow\ndef gate(r):\n    return f(r)\n',
    'gate_getattr_literal.py':
        "import arrow_seat as S\ndef gate(r):\n    return getattr(S, 'check_arrow')(r)\n",
    'gate_getattr_concat.py':
        "import arrow_seat as S\ndef gate(r):\n    return getattr(S, 'check_' + 'arrow')(r)\n",
    'gate_getattr_implicit.py':
        "import arrow_seat as S\ndef gate(r):\n    return getattr(S, 'check_' 'arrow')(r)\n",
    'gate_getattr_pct.py':
        "import arrow_seat as S\ndef gate(r):\n    return getattr(S, 'check_%s' % 'arrow')(r)\n",
    'gate_getattr_fstr.py':
        "import arrow_seat as S\ndef gate(r):\n    return getattr(S, f'check_{\"arrow\"}')(r)\n",
    'gate_getattr_split.py':
        "import arrow_seat as S\ndef gate(r):\n    return getattr(S, 'che' + 'ck_arrow')(r)\n",
    'gate_subscript_split.py':
        "import arrow_seat as S\ndef gate(r):\n    return S.__dict__['che' + 'ck_ar' + 'row'](r)\n",
    'gate_star.py': 'from arrow_seat import *\ndef gate(r):\n    return check_arrow(r)\n',
    'broken.py': 'def f(:\n  check_arrow(x)\n',
}
for _fn7, _src7 in _PLANT7.items():
    open(os.path.join(_tmp7, 'kit', _fn7), 'w').write(_src7)
# controls planted the same way: entry-point call, comment mention, getattr of another name
for _fn7, _src7 in {
        'gate_ok_entry.py': 'import arrow_pair as P\ndef gate(s, a, w):\n'
                            '    return P.check_unit_arrows(s, a, w)\n',
        'gate_ok_comment.py': '# check_arrow mentioned in a comment\ndef gate(r):\n    return r\n',
        'gate_ok_getattr.py': "import arrow_seat as S\ndef gate(r):\n"
                              "    return getattr(S, 'expected_head')(r)\n"}.items():
    open(os.path.join(_tmp7, 'kit', _fn7), 'w').write(_src7)
_v7b = scan_entry7(_tmp7)
ok(all(any(_fn7 in x for x in _v7b) for _fn7 in _PLANT7)
   and not any('gate_ok_' in x for x in _v7b),
   'K7 scan of planted gate modules (direct, alias, every getattr fold shape, subscript split, '
   'star, unparseable) -> all named, controls clean: %s' % _v7b)

# K7 staging-import scan (KIT-MERGE-STAGING-2, REV-KIT-MERGE-STAGING hole): the merge is only
# real if consumers run the kit/ copies. No live project .py may import or path-insert
# unit3-build/kit-staging (the retired copies + historical probes live there as archive).
# Detector: import/from-import naming it, sys.path += / slice-assign naming it, or a
# path/import call (sys.path insert/append/extend, import_module, spec_from_file_location,
# __import__, open, join/Path/expanduser/abspath, incl. through a function alias
# ins = sys.path.insert) whose constant-folded argument names it. The fold covers plain
# spellings: string variables (incl. tuple/list/starred assignment, +=, walrus), 'kit-' +
# 'staging' concatenation, Path('unit3-build') / 'kit-staging', 'unit3-build/{}'.format(...),
# 'unit3-build/%s' % ..., f-strings, list/tuple arguments (extend([...])). Documentation
# strings/comments naming it are not imports. Boundary as the entry-point scan above:
# dynamically computed names beyond constant folding and deliberate obfuscation are out of
# scope -- this guards against accidental staging imports in our own code.
def staging_imports7(src):
    tree = _ast.parse(src)
    WATCH7 = ('insert', 'append', 'extend', 'import_module', 'spec_from_file_location',
              '__import__', 'open', 'join', 'Path')
    env = {}        # name -> set of constant strings it may hold (flow-insensitive union)
    fn_env = {}     # name -> set of watched function names it may alias
    path_alias = set()   # names aliasing sys.path

    def fold(node):
        """Constant-folded string of an expression, partial when only some parts are known
        (a known part naming kit-staging is enough at a use site), else None."""
        if isinstance(node, _ast.Constant):
            if isinstance(node.value, str):
                return node.value
            if isinstance(node.value, bytes):
                return node.value.decode('utf-8', 'ignore')
            return None
        if isinstance(node, _ast.Name):
            vals = env.get(node.id)
            return '\n'.join(sorted(vals)) if vals else None
        if isinstance(node, _ast.BinOp) and isinstance(node.op, (_ast.Add, _ast.Div)):
            a, b = fold(node.left), fold(node.right)
            sep = '' if isinstance(node.op, _ast.Add) else '/'
            parts = [x for x in (a, b) if x]
            return sep.join(parts) if parts else None
        if isinstance(node, _ast.BinOp) and isinstance(node.op, _ast.Mod):
            fmt = fold(node.left)
            if isinstance(node.right, _ast.Tuple):
                vals = [fold(v) for v in node.right.elts]
            elif isinstance(node.right, _ast.Dict):
                vals = None
                if fmt is not None and all(isinstance(k, _ast.Constant) for k in node.right.keys):
                    d = {k.value: fold(v) for k, v in zip(node.right.keys, node.right.values)}
                    if all(v is not None for v in d.values()):
                        try:
                            return fmt % d
                        except (TypeError, ValueError, KeyError):
                            pass
                    vals = list(d.values())
            else:
                vals = [fold(node.right)]
            if fmt is not None and vals is not None and all(v is not None for v in vals):
                try:
                    return fmt % tuple(vals)
                except (TypeError, ValueError):
                    pass
            parts = [x for x in [fmt] + (vals or []) if x]
            return '\n'.join(parts) if parts else None
        if isinstance(node, _ast.JoinedStr):
            parts = [fold(v) for v in node.values]
            parts = [x for x in parts if x]
            return ''.join(parts) if parts else None
        if isinstance(node, _ast.FormattedValue):
            return fold(node.value)
        if isinstance(node, (_ast.List, _ast.Tuple, _ast.Set)):
            parts = [fold(v) for v in node.elts]
            parts = [x for x in parts if x]
            return '\n'.join(parts) if parts else None
        if isinstance(node, _ast.Dict):
            parts = [fold(v) for v in node.values]
            parts = [x for x in parts if x]
            return '\n'.join(parts) if parts else None
        if isinstance(node, _ast.IfExp):
            parts = [fold(node.body), fold(node.orelse)]
            parts = [x for x in parts if x]
            return '\n'.join(parts) if parts else None
        if isinstance(node, _ast.BoolOp):
            parts = [fold(v) for v in node.values]
            parts = [x for x in parts if x]
            return '\n'.join(parts) if parts else None
        if isinstance(node, (_ast.NamedExpr, _ast.Starred)):
            return fold(node.value)
        if isinstance(node, _ast.Subscript):
            if isinstance(node.value, (_ast.List, _ast.Tuple)) and \
                    isinstance(node.slice, _ast.Constant) and \
                    isinstance(node.slice.value, int) and \
                    -len(node.value.elts) <= node.slice.value < len(node.value.elts):
                return fold(node.value.elts[node.slice.value])
            return fold(node.value)
        if isinstance(node, _ast.Call):
            fn = node.func.id if isinstance(node.func, _ast.Name) else getattr(node.func, 'attr', None)
            if fn in ('format', 'format_map') and isinstance(node.func, _ast.Attribute):
                tmpl = fold(node.func.value)
                args = [fold(a) for a in node.args]
                kwargs = {k.arg: fold(k.value) for k in node.keywords if k.arg}
                if tmpl is not None and all(a is not None for a in args) and \
                        all(v is not None for v in kwargs.values()):
                    try:
                        return tmpl.format(*args, **kwargs) if fn == 'format' else \
                            tmpl.format_map(kwargs or ({} if not node.args else {}))
                    except (IndexError, KeyError, ValueError):
                        pass
                parts = [x for x in [tmpl] + args + list(kwargs.values()) if x]
                return '\n'.join(parts) if parts else None
            if fn in ('join', 'Path'):
                return '/'.join(fold(a) or '' for a in node.args) if node.args else None
            if fn in ('expanduser', 'abspath', 'normpath', 'realpath', 'dirname',
                      'str', 'fspath') and node.args:
                return fold(node.args[0])
        return None

    def bind(target, value):
        """Record what a plain assignment may bind; True if any env grew."""
        changed = False
        if isinstance(target, _ast.Starred):
            return bind(target.value, value)
        if isinstance(target, (_ast.Tuple, _ast.List)):
            if isinstance(value, (_ast.Tuple, _ast.List)):
                star = [i for i, t in enumerate(target.elts) if isinstance(t, _ast.Starred)]
                if not star and len(target.elts) == len(value.elts):
                    for t, v in zip(target.elts, value.elts):
                        changed |= bind(t, v)
                    return changed
                if len(star) == 1:
                    i = star[0]
                    tail = len(target.elts) - i - 1
                    for t, v in zip(target.elts[:i], value.elts[:i]):
                        changed |= bind(t, v)
                    for t, v in zip(target.elts[i + 1:], value.elts[len(value.elts) - tail:]
                                    if tail else []):
                        changed |= bind(t, v)
                    rest = value.elts[i:len(value.elts) - tail if tail else len(value.elts)]
                    changed |= bind(target.elts[i].value,
                                    _ast.List(elts=list(rest), ctx=_ast.Load()))
                    return changed
            for t in target.elts:   # P, Q = PAIR: conservative, each may hold the whole
                changed |= bind(t, value)
            return changed
        if not isinstance(target, _ast.Name):
            return False
        vals = set()
        v = fold(value)
        if v:
            vals.add(v)
        if isinstance(value, (_ast.List, _ast.Tuple, _ast.Set)):
            vals |= {fold(e) for e in value.elts} - {None}
        elif isinstance(value, _ast.Dict):
            vals |= {fold(e) for e in value.values} - {None}
        slot = env.setdefault(target.id, set())
        for val in vals:
            if val not in slot and len(val) <= 1000 and len(slot) < 32:
                slot.add(val)
                changed = True
        canon = set()
        if isinstance(value, _ast.Attribute) and value.attr in WATCH7:
            canon.add(value.attr)
        elif isinstance(value, _ast.Name):
            if value.id in WATCH7:   # op = open, P = Path, j = join
                canon.add(value.id)
            canon |= fn_env.get(value.id, set())
        elif isinstance(value, _ast.Call) and isinstance(value.func, _ast.Name) and \
                value.func.id == 'getattr' and len(value.args) >= 2:
            nm = fold(value.args[1])
            if nm in WATCH7:
                canon.add(nm)
        fslot = fn_env.setdefault(target.id, set())
        if not canon <= fslot:
            fslot |= canon
            changed = True
        if (isinstance(value, _ast.Attribute) and value.attr == 'path') or \
                (isinstance(value, _ast.Name) and value.id in path_alias):
            if target.id not in path_alias:
                path_alias.add(target.id)
                changed = True
        return changed

    nodes = list(_ast.walk(tree))

    def bind_passes():
        for _ in range(6):   # alias chains / use-before-assign; union env only grows
            changed = False
            for n in nodes:
                if isinstance(n, _ast.Assign):
                    for t in n.targets:
                        changed |= bind(t, n.value)
                elif isinstance(n, _ast.AnnAssign) and n.value is not None:
                    changed |= bind(n.target, n.value)
                elif isinstance(n, _ast.NamedExpr):
                    changed |= bind(n.target, n.value)
            if not changed:
                break

    bind_passes()
    for n in sorted((x for x in nodes if isinstance(x, _ast.AugAssign)),
                    key=lambda x: x.lineno):
        if isinstance(n.target, _ast.Name) and n.target.id not in path_alias:
            added = fold(n.value)
            if added:
                slot = env.setdefault(n.target.id, set())
                for old in list(slot) or ['']:
                    if len(old + added) <= 1000 and len(slot) < 32:
                        slot.add(old + added)
    bind_passes()

    def names_staging(v):
        return bool(v) and ('kit-staging' in v or 'kit_staging' in v)

    def is_path_target(t):
        return (isinstance(t, _ast.Attribute) and t.attr == 'path') or \
            (isinstance(t, _ast.Name) and t.id in path_alias)

    out = []
    for n in nodes:
        if isinstance(n, _ast.Import):
            if any('kit-staging' in a.name or 'kit_staging' in a.name for a in n.names):
                out.append((n.lineno, 'import kit-staging'))
        elif isinstance(n, _ast.ImportFrom):
            if 'kit-staging' in (n.module or '') or 'kit_staging' in (n.module or ''):
                out.append((n.lineno, 'from-import kit-staging'))
        elif isinstance(n, _ast.AugAssign) and is_path_target(n.target):
            if names_staging(fold(n.value)):
                out.append((n.lineno, 'path += kit-staging'))
        elif isinstance(n, _ast.Assign) and any(
                isinstance(t, _ast.Subscript) and is_path_target(t.value) for t in n.targets):
            if names_staging(fold(n.value)):
                out.append((n.lineno, 'path slice-assign kit-staging'))
        elif isinstance(n, _ast.Call):
            if isinstance(n.func, _ast.Name):
                canon = {n.func.id} | fn_env.get(n.func.id, set())
            elif isinstance(n.func, _ast.Attribute):
                canon = {n.func.attr}
            elif isinstance(n.func, _ast.Call) and isinstance(n.func.func, _ast.Name) and \
                    n.func.func.id in ('getattr', '__getattribute__') and \
                    len(n.func.args) >= 2:
                nm = fold(n.func.args[1])
                canon = {nm} if nm else set()
            else:
                canon = set()
            hit = canon & set(WATCH7)
            if hit:
                for a in list(n.args) + [k.value for k in n.keywords]:
                    if names_staging(fold(a)):
                        out.append((n.lineno, sorted(hit)[0] + ' kit-staging'))
                        break
    return sorted(set(out))

def scan_staging7(root):
    viol = []
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in SKIPDIR7]
        for f in fs:
            if not f.endswith('.py'):
                continue
            path = os.path.join(d, f)
            rel = os.path.relpath(path, root)
            if rel.startswith(STAGE_REL7 + os.sep):
                continue   # archive itself (probes + retired/); live importers are outside it
            if rel == os.path.join('kit', 'test_staging_imports.py'):
                continue   # this detector and its planted known-bad strings
            try:
                b = open(path, 'rb').read()
            except OSError:
                continue
            try:
                hits = staging_imports7(b)
            except (SyntaxError, ValueError):
                hits = ([(0, 'unparseable file naming kit-staging')] if b'kit-staging' in b else [])
            viol += ['%s:%d %s' % (rel, ln, nm) for ln, nm in hits]
    return viol


for _src, _what in (
        ("import sys\nsys.path.insert(0, 'unit3-build/kit-staging')\nfrom leader_rig import X\n",
         'path-insert literal (the dump_u3_extras shape)'),
        ("import os\nSTAGING = os.path.join(ROOT, 'unit3-build', 'kit-staging')\n",
         'join components (the consumers.py shape)'),
        ("import sys\nP = 'unit3-build/kit-staging'\nsys.path.insert(0, P)\n",
         'path-insert through a variable'),
        ("import sys\nsys.path.append('unit3-build/kit-' + 'staging')\n",
         'concatenated staging name'),
        ("import importlib\nm = importlib.import_module('kit_staging.leader_rig')\n",
         'import_module staging'),
        ("import importlib.util as u\ns = u.spec_from_file_location('x', 'unit3-build/kit-staging/leader_rig.py')\n",
         'spec_from_file_location staging'),
        ("from kit_staging import leader_rig\n", 'from-import staging')):
    ok(staging_imports7(_src) != [], 'K7 staging-import scanner catches %s' % _what)
# REV-KIT-MERGE-STAGING-2 plain spellings (round 3): each shape the reviewer probe missed,
# plus its near variants, planted as source text
for _src, _what in (
        ("import sys\nsys.path += ['unit3-build/kit-staging']\n", 'sys.path += [staging]'),
        ("import sys\nsys.path += ('unit3-build/kit-staging',)\n", 'sys.path += (staging,)'),
        ("import sys\nP = 'unit3-build/kit-staging'\nsys.path += [P]\n", 'sys.path += [variable]'),
        ("import sys\npath = sys.path\npath += ['unit3-build/kit-staging']\n",
         'path alias += [staging]'),
        ("import sys\nsys.path[:0] = ['unit3-build/kit-staging']\n", 'sys.path slice-assign'),
        ("import sys\nfrom pathlib import Path\n"
         "sys.path.insert(0, str(Path('unit3-build') / 'kit-staging'))\n",
         'Path division inserted'),
        ("import sys\nfrom pathlib import Path\nB = Path('unit3-build')\n"
         "sys.path.insert(0, str(B / 'kit-staging'))\n", 'Path division through a variable'),
        ("import sys\nfrom pathlib import Path\nP = Path('unit3-build') / 'kit-staging'\n"
         "sys.path.append(str(P))\n", 'Path division assigned then appended'),
        ("import sys\nsys.path.insert(0, 'unit3-build/{}'.format('kit-staging'))\n",
         'str.format positional'),
        ("import sys\nsys.path.insert(0, 'unit3-build/{d}'.format(d='kit-staging'))\n",
         'str.format named'),
        ("import sys\nD = 'kit-staging'\nsys.path.insert(0, 'unit3-build/{}'.format(D))\n",
         'str.format variable argument'),
        ("import sys\nT = 'unit3-build/{}'\nsys.path.insert(0, T.format('kit-staging'))\n",
         'str.format variable template'),
        ("import sys\nsys.path.insert(0, 'unit3-build/%s' % 'kit-staging')\n",
         '% formatting single'),
        ("import sys\nsys.path.insert(0, '%s/%s' % ('unit3-build', 'kit-staging'))\n",
         '% formatting tuple'),
        ("import sys\nsys.path.insert(0, 'unit3-build/%(d)s' % {'d': 'kit-staging'})\n",
         '% formatting dict'),
        ("import sys\nP, Q = 'unit3-build/kit-staging', 'x'\nsys.path.insert(0, P)\n",
         'tuple assignment'),
        ("import sys\nQ, P = 'x', 'unit3-build/kit-staging'\nsys.path.insert(0, P)\n",
         'tuple assignment second slot'),
        ("import sys\n[P, Q] = ['unit3-build/kit-staging', 'x']\nsys.path.insert(0, P)\n",
         'list assignment'),
        ("import sys\nP, *rest = 'unit3-build/kit-staging', 'x'\nsys.path.insert(0, P)\n",
         'starred assignment'),
        ("import sys\nins = sys.path.insert\nins(0, 'unit3-build/kit-staging')\n",
         'aliased sys.path.insert'),
        ("import sys\napp = sys.path.append\napp('unit3-build/kit-staging')\n",
         'aliased sys.path.append'),
        ("import sys\nins = sys.path.insert\nins2 = ins\nins2(0, 'unit3-build/kit-staging')\n",
         'alias chain'),
        ("import sys\nins, app = sys.path.insert, sys.path.append\n"
         "app('unit3-build/kit-staging')\n", 'tuple-assigned function aliases'),
        ("import importlib\nim = importlib.import_module\nim('kit_staging.leader_rig')\n",
         'aliased import_module'),
        ("op = open\nop('unit3-build/kit-staging/leader_rig.py')\n", 'aliased open'),
        ("from pathlib import Path\nP = Path\nx = P('unit3-build/kit-staging')\n",
         'aliased Path'),
        ("from os.path import join\nj = join\nx = j('unit3-build', 'kit-staging')\n",
         'aliased join'),
        ("import sys\nsys.path.extend(['unit3-build/kit-staging'])\n", 'extend list argument'),
        ("import sys\nsys.path.extend(('unit3-build/kit-staging',))\n", 'extend tuple argument'),
        ("import sys\nDIRS = ['unit3-build/kit-staging']\nsys.path.extend(DIRS)\n",
         'extend variable list'),
        ("import sys\nP = 'unit3-build/'\nP += 'kit-staging'\nsys.path.insert(0, P)\n",
         'string += then insert'),
        ("import sys\nsys.path.insert(0, (P := 'unit3-build/kit-staging'))\n", 'walrus insert'),
        ("import sys\nDIRS = ['unit3-build/kit-staging']\nsys.path.insert(0, DIRS[0])\n",
         'subscript of variable list'),
        ("import sys\nD = {'p': 'unit3-build/kit-staging'}\nsys.path.insert(0, D['p'])\n",
         'dict value insert')):
    ok(staging_imports7(_src) != [], 'K7 staging-import scanner catches %s' % _what)
ok(staging_imports7('"""merged from unit3-build/kit-staging/ (history)"""\n'
                    'NOTE = "kit-staging/arrow_seat.py was the staged copy"\n'
                    '# kit-staging mentioned in a comment\n') == [],
   'K7 staging-import scanner: documentation mentions are not imports')
ok(staging_imports7('NOTE = "merged from {}/kit-staging/ (history)".format("unit3-build")\n'
                    'NOTE2 = "merged from %s/kit-staging/" % "unit3-build"\n') == [],
   'K7 staging-import scanner: documentation built by format/% is not an import')
ok(staging_imports7("import sys\nsys.path += ['kit']\nsys.path.extend(['kit'])\n"
                    "ins = sys.path.insert\nins(0, 'kit')\n"
                    "P, Q = 'kit', 'x'\nsys.path.insert(0, P)\n"
                    "sys.path.insert(0, '{}'.format('kit'))\n"
                    "sys.path.insert(0, '%s' % 'kit')\n") == [],
   'K7 staging-import scanner: kit/ spellings of every new shape are clean')
ok(staging_imports7("import sys, os\nsys.path.insert(0, os.path.expanduser('~/x/kit'))\n"
                    "from leader_rig import ANNOTATION_NAME\n") == [],
   'K7 staging-import scanner: kit/ import is clean')
_PLANT_STAGING7 = {
    'gate_staging.py':
        "import sys\nsys.path.insert(0, 'unit3-build/kit-staging')\nfrom leader_rig import X\n",
    'gate_staging_aug.py': "import sys\nsys.path += ['unit3-build/kit-staging']\n",
    'gate_staging_pathdiv.py':
        "import sys\nfrom pathlib import Path\n"
        "sys.path.insert(0, str(Path('unit3-build') / 'kit-staging'))\n",
    'gate_staging_format.py':
        "import sys\nsys.path.insert(0, 'unit3-build/{}'.format('kit-staging'))\n",
    'gate_staging_pct.py':
        "import sys\nsys.path.insert(0, 'unit3-build/%s' % 'kit-staging')\n",
    'gate_staging_tuple.py':
        "import sys\nP, Q = 'unit3-build/kit-staging', 'x'\nsys.path.insert(0, P)\n",
    'gate_staging_alias.py':
        "import sys\nins = sys.path.insert\nins(0, 'unit3-build/kit-staging')\n",
    'gate_staging_extend.py': "import sys\nsys.path.extend(['unit3-build/kit-staging'])\n",
}
for _fn7, _src7 in _PLANT_STAGING7.items():
    open(os.path.join(_tmp7, 'kit', _fn7), 'w').write(_src7)
open(os.path.join(_tmp7, 'kit', 'gate_ok_doc.py'), 'w').write(
    'NOTE = "merged from unit3-build/kit-staging/"\n')
open(os.path.join(_tmp7, 'kit', 'gate_ok_kitpath.py'), 'w').write(
    "import sys\nsys.path += ['kit']\nins = sys.path.insert\nins(0, 'kit')\n")
_vs7 = scan_staging7(_tmp7)
ok(all(any(_fn7 in x for x in _vs7) for _fn7 in _PLANT_STAGING7)
   and not any('gate_ok_' in x for x in _vs7),
   'K7 staging-import scan of planted modules (every plain spelling) -> importers named, '
   'documentation/kit controls clean: %s' % _vs7)
_vs7live = scan_staging7(PROJ7)
ok(not _vs7live, 'K7 no live project .py imports/path-inserts unit3-build/kit-staging: %s' % _vs7live[:5])
_stage_root7 = sorted(f for f in os.listdir(os.path.join(PROJ7, STAGE_REL7)) if f.endswith('.py'))
ok(all(f.startswith('probe_') for f in _stage_root7),
   'K7 kit-staging root holds only historical probes (gate copies retired): %s' % _stage_root7)



if __name__ == '__main__':
    if FAILS:
        print('FAIL %d of %d' % (len(FAILS), N[0]))
        for f in FAILS:
            print('  -', f)
        sys.exit(1)
    print('ALL PASS %d checks' % N[0])
