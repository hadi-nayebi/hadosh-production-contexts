"""SYS-DRAFT-FILM-GATE mutants: re-break the gate 7 ways in a temp copy of draft/; selftest_draft's
test_py311 + test_film_gate must FAIL on every one (and PASS on the unmutated copy)."""
import os, shutil, subprocess, sys, tempfile
REAL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MUT = [
 ('none', None, None, None),
 ('gate line removed', 'render_chunk.sh', 'python3 "$P/draft/film_gate.py" draft "$UNIT" "$CHUNK" || { echo "DRAFT $UNIT $CHUNK REFUSED: film gate (see draft/film-gate-log.jsonl)"; exit 4; }\n', ''),
 ('gate result ignored (|| true)', 'render_chunk.sh', 'python3 "$P/draft/film_gate.py" draft "$UNIT" "$CHUNK" ||', 'python3 "$P/draft/film_gate.py" draft "$UNIT" "$CHUNK" || true ||'),
 ('admit on rc 0 without OK line', 'film_gate.py', "    if okline is None:\n        return False,", "    if False:\n        return False,"),
 ('admit regardless of rc', 'film_gate.py', "    if rc != 0:\n", "    if False:\n"),
 ('env bypass added', 'film_gate.py', "    entry, unit, chunk = argv\n", "    entry, unit, chunk = argv\n    if os.environ.get('SZ_SKIP_GATE'):\n        return 0\n"),
 ('chunk_stills gate dropped', 'chunk_stills.py', "    return still, '%s && mkdir -p %s && %s' % (\n        ' '.join(shlex.quote(a) for a in gate),", "    return still, 'mkdir -p %s && %s' % ("),
 ('report-only refuses', 'film_gate.py', "    return True, okline, report", "    return (not report), okline, report"),
]
runner = ("import sys; sys.argv=['x']; sys.path.insert(0, %r); import selftest_draft as S, tempfile, shutil; t=tempfile.mkdtemp();"
          "S.test_py311(); S.test_film_gate(t); shutil.rmtree(t, True); bad=[r for r in S.RES if not r[1]]; print('NFAIL', len(bad)); sys.exit(1 if bad else 0)")
out = []
for name, f, old, new in MUT:
    t = tempfile.mkdtemp(prefix='dgm-')
    for d in os.listdir(REAL):
        if d not in ('draft', 'work'):
            os.symlink(os.path.join(REAL, d), os.path.join(t, d))
    shutil.copytree(os.path.join(REAL, 'draft'), os.path.join(t, 'draft'), ignore=shutil.ignore_patterns('u[0-9]*', '__pycache__', 'bench-res', 'chunkmap-work', '*.log', 'film-gate-log.jsonl'))
    if f:
        p = os.path.join(t, 'draft', f); s = open(p).read(); assert s.count(old) == 1, (name, f); open(p, 'w').write(s.replace(old, new))
    r = subprocess.run([sys.executable, '-c', runner % os.path.join(t, 'draft')], capture_output=True, text=True, cwd=t, timeout=600)
    killed = r.returncode != 0
    line = [l for l in r.stdout.splitlines() if l.startswith('NFAIL')]
    fails = [l for l in r.stdout.splitlines() if l.startswith('FAIL')][:2]
    out.append((name, 'expected PASS' if not f else 'KILLED' if killed else 'SURVIVED', line, fails, r.stderr[-200:] if not line else ''))
    shutil.rmtree(t, True)
for o in out: print(o)
ok = out[0][1] == 'expected PASS' and out[0][2] == ['NFAIL 0'] and all(o[1] == 'KILLED' for o in out[1:])
print('MUTANTS', 'ALL KILLED' if ok else 'PROBLEM', '%d/%d' % (sum(o[1] == 'KILLED' for o in out[1:]), len(out) - 1)); sys.exit(0 if ok else 1)
