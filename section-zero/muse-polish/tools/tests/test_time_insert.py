#!/usr/bin/env python3
"""Round-trip test for tools/time_insert.py on a copy of a split film's JSON files (no assets needed).
usage: test_time_insert.py ROOT.json [WORKDIR]
For a grid of (T, N): insert N at T (--force, --extend-audio for beds), then remove it; every file must come back
byte for byte, and the joined film after the insert must keep its beat ids and grow by exactly N."""
import json, pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; TOOL = HERE.parent / 'time_insert.py'
sys.path.insert(0, str(HERE.parent.parent / 'system/capture')); import scene_include as si
root = pathlib.Path(sys.argv[1]).resolve()
work = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp(prefix='ti-test-', dir=str(pathlib.Path.home() / 'workspace')))
files = [root] + [pathlib.Path(p) for p in si.fragment_files(str(root))[1:]] if hasattr(si, 'fragment_files') else [root]
def copy():
    if work.exists(): shutil.rmtree(work)
    for f in files:
        dst = work / f.relative_to(root.parent); dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, dst)
    return work / root.name
def run(r, T, N, extra=()):
    p = subprocess.run([sys.executable, str(TOOL), str(r), '--at', str(T), '--delta', str(N), '--force', *extra], capture_output=True, text=True)
    if p.returncode not in (0,): raise SystemExit(f'tool failed T={T} N={N}: {p.stdout[-400:]} {p.stderr[-400:]}')
    return json.loads(p.stdout)
cases = [(171.9, 1.6), (50.0, 0.5), (85.0, 1.6), (128.7, 3.529739), (200.0, 2.0), (239.0, 0.25), (10.0, 1.0)]
ok = True
before = {f: f.read_bytes() for f in files}
J0 = si.load(str(root))
for T, N in cases:
    r = copy()
    rep = work.parent / (work.name + '-ins.json')
    ins = run(r, T, N, ['--extend-audio', '^score-', '--report', str(rep)])
    J1 = si.load(str(r))
    ids_ok = [b['id'] for b in J1['beats']] == [b['id'] for b in J0['beats']]
    dur_ok = abs(J1['duration'] - (J0['duration'] + N)) < 1e-9 if J0['duration'] > T else True
    run(r, T, -N, ['--extend-audio', '^score-', '--undo', str(rep)]); rep.unlink()
    same = all((work / f.relative_to(root.parent)).read_bytes() == before[f] for f in files)
    print(f'T={T:<7} N={N:<9} files={len(ins["files_changed"]):>2} flags={len(ins["flags"]):>2} beat-ids-kept={ids_ok} duration+N={dur_ok} round-trip-byte-identical={same}')
    ok &= same and ids_ok and dur_ok
shutil.rmtree(work, ignore_errors=True)
print('PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
