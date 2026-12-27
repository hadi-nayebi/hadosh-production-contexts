#!/usr/bin/env python3
"""KIT-PREFLIGHT-CHUNK-ALLOW probe: chunk_scope calls in live build_unit.main
are exactly the chunk_scope entries in MAIN_ATTRIBUTE_CALLS, each defined in
kit/chunk_scope.py; removing them or inventing a call refuses by name.
Read-only: mutants are in-memory source text / monkeypatched set copies."""
import ast, os, sys
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import preflight_build as P

fails = []
def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' :: ' + str(detail)) if detail else ''))
    if not ok:
        fails.append(name)

build_src = open(os.path.join(PROJ, 'kit/build_unit.py')).read()
scope_src = open(os.path.join(PROJ, 'kit/chunk_scope.py')).read()

# enumerate every chunk_scope.* call in live build_unit.py (claim enumeration)
calls = sorted({'chunk_scope.' + n.func.attr
                for n in ast.walk(ast.parse(build_src))
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and isinstance(n.func.value, ast.Name)
                and n.func.value.id == 'chunk_scope'})
allowed = sorted(x for x in P.MAIN_ATTRIBUTE_CALLS if x.startswith('chunk_scope.'))
print('live chunk_scope calls:', calls)
print('allowed chunk_scope entries:', allowed)
check('allowed == live calls (both ways)', allowed == calls, (allowed, calls))

defined = {n.name for n in ast.parse(scope_src).body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
for c in calls:
    check('%s defined in chunk_scope.py' % c, c.split('.')[1] in defined)

layers, probs = P.layer_enumeration()
print('layers:', layers)
print('layer_enumeration problems:', probs)
check('no chunk_scope problem on live build_unit.py',
      not [p for p in probs if 'chunk_scope' in p], probs)
check('layer_enumeration clean on live files', probs == [], probs)

# known-bad 1: entries removed (the pre-fix state) -> each call named
saved = P.MAIN_ATTRIBUTE_CALLS
try:
    P.MAIN_ATTRIBUTE_CALLS = saved - set(calls)
    _, probs2 = P.layer_enumeration()
finally:
    P.MAIN_ATTRIBUTE_CALLS = saved
named = [c for c in calls if any(c + '()' in p for p in probs2)]
print('removal-mutant problems:', [p for p in probs2 if 'chunk_scope' in p])
check('removing entries refuses every call by name', named == calls, named)

# known-bad 2: unknown chunk_scope call in main() still refuses
mut = build_src.replace('chunk_scope.parse_range', 'chunk_scope.bogus_xyz', 1)
assert mut != build_src
_, probs3 = P.layer_enumeration(build_src=mut)
print('unknown-call problems:', [p for p in probs3 if 'bogus_xyz' in p])
check('unknown chunk_scope.bogus_xyz refuses by name',
      any('chunk_scope.bogus_xyz()' in p for p in probs3), probs3)

# known-bad 3: unknown non-chunk attribute dispatch still refuses
mut2 = build_src.replace('chunk_scope.scope_spec', 'layers.L8_new', 1)
assert mut2 != build_src
_, probs4 = P.layer_enumeration(build_src=mut2)
check('unknown layers.L8_new refuses by name',
      any('layers.L8_new()' in p for p in probs4), probs4)

print('ALL PASS' if not fails else 'FAILURES: %r' % fails)
sys.exit(1 if fails else 0)
