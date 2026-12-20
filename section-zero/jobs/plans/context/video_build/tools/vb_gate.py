#!/usr/bin/env python3
"""vb_gate.py at plans/context/video_build/tools/ -- THIN WRAPPER (M1, job-timing trial 2026-12-20).

This path used to hold a stale copy of the beat gate: no beat slicing (vb_slice), no
validate_baseline beside it, and its own capture.lock. Run from here it captured the whole
film (Chromium OOM, 2 kills) and bypassed the machine-wide capture lock. There is ONE gate:

    ~/workspace/section-zero/video_build/vb_gate.py   (override: env VB_GATE_CANONICAL)

This wrapper replaces itself with the canonical gate (os.execv, same argv, same exit code),
so old references keep working and always run the current gate with its lock and slicing.
If the canonical gate is missing it REFUSES (exit 2) -- it never falls back to old code.

  vb_gate.py <BEAT_ID> [--tree ...] [--evidence ...] [--no-capture]   -> canonical gate
  vb_gate.py --selftest-wrapper                                         -> planted test both ways
"""
import os, sys, subprocess, tempfile

CANON = os.environ.get('VB_GATE_CANONICAL') or os.path.expanduser('~/workspace/section-zero/video_build/vb_gate.py')


def target():
    p = os.path.realpath(CANON)
    if p == os.path.realpath(__file__):
        return None, f'VB_GATE_CANONICAL points at this wrapper ({p}) - refusing to loop'
    if not os.path.isfile(p):
        return None, f'canonical gate not found at {p} - refusing (this wrapper never runs old gate code)'
    return p, ''


def selftest():
    ok = True
    d = tempfile.mkdtemp(prefix='vbgw_')
    stub = os.path.join(d, 'vb_gate.py')
    open(stub, 'w').write('import sys\nprint("CANON", " ".join(sys.argv[1:]))\nsys.exit(7)\n')
    env = dict(os.environ, VB_GATE_CANONICAL=stub)
    r = subprocess.run([sys.executable, os.path.abspath(__file__), 'B055', '--no-capture'], env=env, capture_output=True, text=True)
    c1 = r.returncode == 7 and r.stdout.strip() == 'CANON B055 --no-capture'
    print(f"{'ok' if c1 else 'FAIL'}: delegates argv + exit code to canonical gate (rc={r.returncode} out={r.stdout.strip()!r})"); ok &= c1
    env = dict(os.environ, VB_GATE_CANONICAL=os.path.join(d, 'missing.py'))
    r = subprocess.run([sys.executable, os.path.abspath(__file__), 'B055'], env=env, capture_output=True, text=True)
    c2 = r.returncode == 2 and 'refusing' in r.stderr and 'G1' not in r.stdout
    print(f"{'ok' if c2 else 'FAIL'}: canonical missing -> refuses exit 2, runs no gate code (rc={r.returncode})"); ok &= c2
    env = dict(os.environ, VB_GATE_CANONICAL=os.path.abspath(__file__))
    r = subprocess.run([sys.executable, os.path.abspath(__file__), 'B055'], env=env, capture_output=True, text=True, timeout=30)
    c3 = r.returncode == 2 and 'loop' in r.stderr
    print(f"{'ok' if c3 else 'FAIL'}: canonical pointing at wrapper -> refuses, no exec loop (rc={r.returncode})"); ok &= c3
    real, why = target() if not os.environ.get('VB_GATE_CANONICAL') else (None, 'env override set')
    if real:
        src = open(real).read()
        c4 = 'vb_slice' in src and 'validate_baseline' in src and 'capture.lock' in src
        print(f"{'ok' if c4 else 'FAIL'}: real canonical gate has beat slicing + baseline + machine-wide lock ({real})"); ok &= c4
    print('SELFTEST', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest-wrapper']:
        sys.exit(selftest())
    p, why = target()
    if not p:
        print('vb_gate wrapper: ' + why, file=sys.stderr); sys.exit(2)
    os.execv(sys.executable, [sys.executable, p] + sys.argv[1:])
