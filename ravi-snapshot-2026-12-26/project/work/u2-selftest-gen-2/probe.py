"""U2-SELFTEST-GEN-2 proof: declared-but-missing/wrong-shape pencil ref / dash spec / dash
proof on copies of the ACTUAL Unit 1 spec must FAIL the run with case slots present (total
stays 23), never PASS with fewer cases. Live U1 23/23, U2 (undeclared) 17/17 unchanged."""
import json, os, shutil, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import selftest_checks as ST

OUT = []
def record(name, o, want_verdict, want_total):
    ok = o['verdict'] == want_verdict and o['total'] == want_total
    OUT.append(dict(case=name, verdict=o['verdict'], passed=o['passed'], total=o['total'],
                    failed=o['failed'], features=o['features'], ok=ok))
    print('%-38s %s %d/%d failed=%s %s' % (name, o['verdict'], o['passed'], o['total'],
                                           o['failed'], 'OK' if ok else '*** MISMATCH'))
    return ok

def broken_copy(name, mutate):
    dst = os.path.join(ROOT, 'work/u2-selftest-gen-2', 'spec-' + name)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(os.path.join(ROOT, 'unit1-build/spec'), dst)
    mutate(dst)
    try:
        return ST.run(dst)
    finally:
        shutil.rmtree(dst, ignore_errors=True)

def edit(dst, fname, fn):
    p = os.path.join(dst, fname)
    d = json.load(open(p)); fn(d); json.dump(d, open(p, 'w'))

def set_pencil_ref(v):
    return lambda dst: edit(dst, 'anim.json', lambda an: [
        r['asserts'].__setitem__('ref', v) for r in an.get('rigs') or []
        if (r.get('asserts') or {}).get('ref')])

def set_dash(field, v):
    return lambda dst: edit(dst, 'assets.json', lambda a: [
        e.__setitem__(field, v) for e in a.get('procedural') or [] if e.get('spec')])

all_ok = True
all_ok &= record('live U1', ST.run(os.path.join(ROOT, 'unit1-build/spec')), 'PASS', 23)
all_ok &= record('live U2 (undeclared, no case)', ST.run(os.path.join(ROOT, 'unit2-build/spec')), 'PASS', 17)
# pencil asserts.ref: missing file / wrong-shape file / wrong-shape value
all_ok &= record('pencil ref -> missing file',
                 broken_copy('pencil-missing', set_pencil_ref('unit1-build/proof/DOES-NOT-EXIST.json')), 'FAIL', 23)
all_ok &= record('pencil ref -> wrong-shape file',
                 broken_copy('pencil-shape', set_pencil_ref('unit1-build/spec/render.json')), 'FAIL', 23)
all_ok &= record('pencil ref -> non-string',
                 broken_copy('pencil-type', set_pencil_ref(123)), 'FAIL', 23)
# dash spec: missing file / wrong-shape file (kit still declares ink_dash)
all_ok &= record('dash spec -> missing file',
                 broken_copy('dash-missing', set_dash('spec', 'unit1-fix2/spec/DOES-NOT-EXIST.json')), 'FAIL', 23)
all_ok &= record('dash spec -> wrong-shape file',
                 broken_copy('dash-shape', set_dash('spec', 'unit1-build/spec/render.json')), 'FAIL', 23)
# dash proof: missing / wrong-shape (already fail-closed; pinned here)
all_ok &= record('dash proof -> missing file',
                 broken_copy('proof-missing', set_dash('proof', 'unit1-build/proof/DOES-NOT-EXIST.json')), 'FAIL', 23)
all_ok &= record('dash proof -> wrong-shape file',
                 broken_copy('proof-shape', set_dash('proof', 'unit1-build/spec/render.json')), 'FAIL', 23)

json.dump(OUT, open(os.path.join(ROOT, 'work/u2-selftest-gen-2/probe.json'), 'w'), indent=1, default=str)
print('PROBE', 'ALL PASS' if all_ok else 'FAILURES PRESENT')
sys.exit(0 if all_ok else 1)
