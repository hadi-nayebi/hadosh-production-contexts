#!/usr/bin/env python3
"""REV-SYS-DRAFT-FILM-GATE independent probes (reviewer's own, not the builder's selftest).
Copies draft/film_gate.py + draft/render_chunk.sh into temp project trees with fake kit/ci.py and a
fake Blender, runs them, and records exit code / whether Blender started / whether prep ran."""
import os, shutil, subprocess, sys, tempfile, json, importlib.util

REAL = os.path.expanduser('~/workspace/projects/section-zero-blender')
results = []

FAKES = {
    # name: (ci.py source, expected admit)
    'ok': ("print('CI GATE OK: film checks PASS, fresh')\n", True),
    'report_only_fail': ("print('CI REPORT (does not block): 3 report-tier check(s) not PASS: a, b, c - file a job')\n"
                         "print('CI GATE OK: film checks PASS, fresh')\n", True),
    'film_fail': ("print('CI GATE REFUSED: film check not PASS: arrow-logic FAIL')\nraise SystemExit(1)\n", False),
    'crash': ("import nonexistent_zz\n", False),
    'exit0_silent': ("pass\n", False),
    'exit0_garbled': ("print('ci gate ok: lowercase')\nprint('XCI GATE OK: prefixed')\n", False),
    'exit0_refused_only': ("print('CI GATE REFUSED: x')\n", False),
    'exit1_with_ok_line': ("print('CI GATE OK: lies')\nraise SystemExit(1)\n", False),
    'ok_on_stderr_exit0': ("import sys; sys.stderr.write('CI GATE OK: on stderr\\n')\n", None),  # informative
    'both_lines_exit0': ("print('CI GATE REFUSED: film FAIL')\nprint('CI GATE OK: also')\n", None),  # informative
    'signal': ("import os,signal; os.kill(os.getpid(), signal.SIGKILL)\n", False),
    'hang': ("import time; time.sleep(30)\n", False),
    'missing': (None, False),
}

FAKE_BLENDER = "#!/bin/bash\necho BLENDER_STARTED >> \"$(dirname \"$0\")/blender.ran\"\nexit 0\n"


def tree(ci_src):
    root = tempfile.mkdtemp(prefix='revdg-')
    ws = os.path.join(root, 'ws')
    P = os.path.join(ws, 'projects', 'sz')
    os.makedirs(os.path.join(P, 'draft'))
    os.makedirs(os.path.join(P, 'kit'))
    os.makedirs(os.path.join(P, 'render-slot'))
    os.makedirs(os.path.join(ws, 'tools', 'blender-4.3.2'))
    shutil.copy(os.path.join(REAL, 'draft', 'film_gate.py'), os.path.join(P, 'draft'))
    shutil.copy(os.path.join(REAL, 'draft', 'render_chunk.sh'), os.path.join(P, 'draft'))
    # fake draft_core: defaults, blender-args, prep (records), check
    open(os.path.join(P, 'draft', 'draft_core.py'), 'w').write(
        "import sys,os\nDEFAULT_STEP=3\nDRAFT_OVERRIDES={'percent':40}\n"
        "def _samples(x): return 1\n"
        "if __name__=='__main__':\n"
        "  c=sys.argv[1]\n"
        "  if c=='blender-args': print('-s 1 -e 4 -a')\n"
        "  elif c=='prep': open(os.path.join(os.path.dirname(__file__),'prep.ran'),'a').write('x')\n")
    open(os.path.join(P, 'draft', 'draft_preset.py'), 'w').write('')
    open(os.path.join(P, 'x.blend'), 'w').write('')
    b = os.path.join(ws, 'tools', 'blender-4.3.2', 'blender')
    open(b, 'w').write(FAKE_BLENDER); os.chmod(b, 0o755)
    if ci_src is not None:
        open(os.path.join(P, 'kit', 'ci.py'), 'w').write(ci_src)
    return root, P, b


for name, (src, want) in FAKES.items():
    root, P, b = tree(src)
    if name == 'hang':
        # shrink the gate timeout in the copy only, to prove TimeoutExpired refuses
        fg = os.path.join(P, 'draft', 'film_gate.py')
        s = open(fg).read().replace('TIMEOUT_S = 600', 'TIMEOUT_S = 3')
        open(fg, 'w').write(s)
    r = subprocess.run(['bash', os.path.join(P, 'draft', 'render_chunk.sh'), 'u3', 'c01', 'x.blend', '12'],
                       capture_output=True, text=True, timeout=60)
    blender = os.path.exists(os.path.join(os.path.dirname(b), 'blender.ran'))
    prep = os.path.exists(os.path.join(P, 'draft', 'prep.ran'))
    log = open(os.path.join(P, 'draft', 'film-gate-log.jsonl')).read().strip().splitlines() if os.path.exists(os.path.join(P, 'draft', 'film-gate-log.jsonl')) else []
    admitted = blender and r.returncode == 0
    verdict = 'n/a' if want is None else ('PASS' if (admitted == want and (want or (r.returncode == 4 and not prep and not blender))) else 'FAIL')
    results.append({'case': name, 'rc': r.returncode, 'blender': blender, 'prep': prep, 'expect_admit': want,
                    'verdict': verdict, 'log_last': (json.loads(log[-1])['reason'][:90] if log else None),
                    'report_printed': 'CI REPORT (does not block)' in r.stdout})
    shutil.rmtree(root)

# held slot: gate must not run
root, P, b = tree(FAKES['ok'][0])
import fcntl
lk = open(os.path.join(P, 'render-slot', 'blender.lock'), 'w'); fcntl.flock(lk, fcntl.LOCK_EX)
r = subprocess.run(['bash', os.path.join(P, 'draft', 'render_chunk.sh'), 'u3', 'c01', 'x.blend', '12'], capture_output=True, text=True, timeout=60)
results.append({'case': 'slot_held', 'rc': r.returncode, 'gate_ran': os.path.exists(os.path.join(P, 'draft', 'film-gate-log.jsonl')),
                'verdict': 'PASS' if r.returncode == 3 and not os.path.exists(os.path.join(P, 'draft', 'film-gate-log.jsonl')) else 'FAIL'})
lk.close(); shutil.rmtree(root)

for x in results:
    print(json.dumps(x))
bad = [x['case'] for x in results if x.get('verdict') == 'FAIL']
print('PROBES FAIL:' if bad else 'PROBES ALL PASS', bad)
