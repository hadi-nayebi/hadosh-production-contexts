#!/usr/bin/env python3
"""Mutant catalogue for KIT-BUILD-NO-CI-GATE film_gate.py (temp copies only; live files never edited).
Each mutant must make test_film_gate fail (assert_all_fail shape: any survivor is named and fails the run)."""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(os.path.dirname(HERE))
DRAFT = os.path.join(PROJECT, 'draft')
FILES = ('selftest_draft.py', 'film_gate.py', 'draft_core.py', 'draft_preset.py', 'assemble_draft.py',
         'chunk_stills.py', 'render_chunk.sh', 'CHUNKS.json')

MUTANTS = [
    ('required loop removed', "    for n in REQUIRED:\n        if n not in checks:", "    for n in ():\n        if n not in checks:"),
    ('older-draft binding ignored', "c.get('blend_sha256') != bind[0] or c.get('manifest_sha256') != bind[1]", "False"),
    ('non-required FAIL ignored', "        elif c.get('verdict') != 'PASS':", "        elif c.get('verdict') != 'PASS' and n in REQUIRED:"),
    ('joined with nothing judged admits', "        if not judged:\n            bad.append", "        if False:\n            bad.append"),
    ('draft entry refuses again (old CI gate)', "        return 0\n    if len(argv) >= 5", "        return REFUSED if 'information only' in info else 0\n    if len(argv) >= 5"),
    ('record writes PASS for a failing check', "verdict = 'PASS' if rc == 0 else 'FAIL'", "verdict = 'PASS'"),
    ('report blend mismatch ignored', "if blend_sha is not None and blend_sha != bind[0]:", "if False:"),
    ('deliver copies before judging', "    if bad:\n        log(dict(rec, verdict='REFUSED'", "    shutil.copyfile(src, dest)\n    if bad:\n        log(dict(rec, verdict='REFUSED'"),
]


def tree():
    t = tempfile.mkdtemp(prefix='nocigate-mut-')
    proj = os.path.join(t, 'proj'); d = os.path.join(proj, 'draft'); os.makedirs(d)
    for f in FILES:
        shutil.copy(os.path.join(DRAFT, f), os.path.join(d, f))
    for x in ('kit', 'unit2-build'):
        os.symlink(os.path.join(PROJECT, x), os.path.join(proj, x))
    return t, d


def run(d):
    code = ("import sys, tempfile; sys.path.insert(0, %r); import selftest_draft as S; t = tempfile.mkdtemp();"
            "S.test_film_gate(t); bad=[r for r in S.RES if not r[1]]; print('FAILS', len(bad)); sys.exit(1 if bad else 0)" % d)
    return subprocess.run([sys.executable, '-c', code], cwd=d, capture_output=True, text=True, timeout=600)


if __name__ == '__main__':
    t, d = tree()
    r = run(d)
    base_ok = r.returncode == 0
    print('%s baseline (unmutated copy) passes test_film_gate' % ('PASS' if base_ok else 'FAIL'), r.stdout[-200:] if not base_ok else '')
    survivors = []
    src0 = open(os.path.join(d, 'film_gate.py')).read()
    for name, old, new in MUTANTS:
        if src0.count(old) != 1:
            print('FAIL mutant %r: anchor not found exactly once' % name); survivors.append(name); continue
        open(os.path.join(d, 'film_gate.py'), 'w').write(src0.replace(old, new))
        r = run(d)
        killed = r.returncode != 0
        print('%s mutant killed: %s (%s)' % ('PASS' if killed else 'FAIL', name, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-120:]))
        if not killed:
            survivors.append(name)
    open(os.path.join(d, 'film_gate.py'), 'w').write(src0)
    shutil.rmtree(t, ignore_errors=True)
    ok = base_ok and not survivors
    print('MUTANTS %s %d/%d killed%s' % ('PASS' if ok else 'FAIL', len(MUTANTS) - len(survivors), len(MUTANTS),
                                        ('; survivors: ' + ', '.join(survivors)) if survivors else ''))
    sys.exit(0 if ok else 1)
