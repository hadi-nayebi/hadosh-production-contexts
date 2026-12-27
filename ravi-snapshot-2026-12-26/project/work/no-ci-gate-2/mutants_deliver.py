"""Mutants of draft/film_gate.py's round-2 delivery binding; each must be killed by selftest_draft's
test_delivery_binding (run on a temp copy of draft/, live files never touched)."""
import os, shutil, subprocess, sys, tempfile
SRC = os.path.expanduser('~/workspace/projects/section-zero-blender/draft')
M = [
 ('out_sha256 compare removed', "    if sha256(mp4) != rep['out_sha256']:", "    if False:"),
 ('missing out_sha256 accepted', "    if not _is_sha(rep.get('out_sha256')):\n        return", "    if False:\n        return"),
 ('relative joined part accepted', "        if not (isinstance(p, str) and os.path.isabs(p)):", "        if not isinstance(p, str):"),
 ('no-report part admitted without locked match', "            elif got in locked:", "            elif True:"),
 ('part changed after assembly accepted', "            if got != ps:", "            if False:"),
 ('canonical check ignored at deliver', "        elif n in REQUIRED and canonical_problem(n, c.get('cmd'), unit, chunk):", "        elif False:"),
 ('canonical check ignored at record', "    why = canonical_problem(name, cmd, unit, chunk)\n    if why:", "    why = None\n    if why:"),
 ('blend binding optional', "    if not _is_sha(blend_sha):\n        return", "    if False:\n        return"),
 ('names unchecked at deliver', "    if not (safe_name(unit) and safe_name(chunk)):\n        return", "    if False:\n        return"),
 ('compare script dir unchecked', "os.path.dirname(script) == want_dir and ", ""),
 ('symlinked script accepted', "    if os.path.islink(p) or not os.path.isfile(p):", "    if not os.path.isfile(p):"),
 ('unit report needs no per-chunk binding', "        if not isinstance(shas, dict):", "        if False:"),
]
killed = 0
for name, a, b in M:
    d = tempfile.mkdtemp(prefix='mut-'); dd = os.path.join(d, 'draft'); shutil.copytree(SRC, dd, ignore=shutil.ignore_patterns('u*', '__pycache__', 'bench-res', 'chunkmap-work'))
    f = os.path.join(dd, 'film_gate.py'); s = open(f).read()
    assert s.count(a) == 1, name
    open(f, 'w').write(s.replace(a, b))
    r = subprocess.run([sys.executable, '-c', 'import selftest_draft as S,tempfile\nS.test_delivery_binding(tempfile.mkdtemp())\nimport sys;sys.exit(1 if [x for x in S.RES if not x[1]] else 0)'], cwd=dd, capture_output=True, text=True, timeout=300)
    k = r.returncode != 0; killed += k
    print('%s %s' % ('KILLED ' if k else 'SURVIVED', name))
    shutil.rmtree(d, ignore_errors=True)
print('mutants killed %d/%d' % (killed, len(M)))
sys.exit(0 if killed == len(M) else 1)
