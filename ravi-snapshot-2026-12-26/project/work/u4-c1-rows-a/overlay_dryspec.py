"""Rule 11 dry run: copy unit4-build/spec to work/u4-c1-rows-a/dryspec, overlay spec-rows-A-fill.json with
check_rows_a.apply (same applier the proof uses), write it, then the caller runs kit/dryrun_build.py on the copy.
Never touches unit4-build/spec/."""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rows_a_lib as L, check_rows_a as C

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dryspec')
if os.path.exists(D):
    shutil.rmtree(D)
shutil.copytree(L.SPEC, D, ignore=shutil.ignore_patterns('__pycache__'))
s = C.apply(C.load_spec(), C.load_fill())
for k, fn in (('look', 'look.json'), ('anim', 'anim.json'), ('hide', 'u4-hide-render.json'), ('layout', 'layout.json')):
    json.dump(s[k], open(os.path.join(D, fn), 'w'))
print('OVERLAY written', os.path.relpath(D, L.PROJ))
