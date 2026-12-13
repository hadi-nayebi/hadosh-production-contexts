#!/usr/bin/env python3
"""ORDER GATE (ORDER-GATE-1732, Hadi 2026-12-13 17:31): "if compartmentalization is bad, adding everything
on top of it makes it more confusing — think about the order of operations".

While the JSON-COMPARTMENTS row (plans/jobs/ctx/JSON-COMPARTMENTS*.md) is not `status: done`, NO write under
system/scenes/ (*.json, not assets/) may be queued or pushed (staging or live) unless the writing job id starts with JSONC or
JSON-COMPARTMENTS (the migration itself). Everything else that touches scene JSON waits
(`waiting_for: JSON-COMPARTMENTS`). PDFs, context, assets and player code (system/compiler/) are not gated.

  order_gate.check(job_id, rels)  -> raises SystemExit('REFUSED order gate: ...') when refused
  order_gate.py <JOB-ID> <rel> [...]   CLI: exit 0 allowed, 7 refused
  order_gate.py --test               planted test (fake id refused, JSONC-TEST allowed, non-scene allowed)
Env ORDER_GATE_ROWS overrides the row dir (tests only).
"""
import os, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.environ.get('ORDER_GATE_ROWS') or os.path.join(HERE, '..', 'jobs', 'ctx')
PRE = 'section-zero/muse-polish/'
ALLOW = ('JSONC', 'JSON-COMPARTMENTS')


def gate_status(rows=None):
    rows = rows or ROWS
    fs = [f for f in glob.glob(os.path.join(rows, 'JSON-COMPARTMENTS*.md'))]
    if not fs:
        return 'missing'
    sts = []
    for f in fs:
        m = re.search(r'^status:\s*"?([\w-]+)', open(f, encoding='utf-8', errors='replace').read(), re.M)
        sts.append(m.group(1) if m else 'unknown')
    return 'done' if sts and all(s == 'done' for s in sts) else ','.join(sorted(set(sts)))


def is_scene(rel):
    rel = rel.lstrip('/')
    if rel.startswith(PRE): rel = rel[len(PRE):]
    return rel.startswith('system/scenes/') and rel.endswith('.json') and '/assets/' not in rel   # assets are not gated


def check(job_id, rels, rows=None):
    scene = [r for r in rels if is_scene(r)]
    if not scene:
        return 'allowed: no scene JSON'
    st = gate_status(rows)
    if st == 'done':
        return 'allowed: JSON-COMPARTMENTS done'
    if str(job_id or '').upper().startswith(ALLOW):
        return f'allowed: migration job {job_id} (gate {st})'
    raise SystemExit(f'REFUSED order gate (ORDER-GATE-1732): JSON-COMPARTMENTS row is "{st}", not done; '
                     f'job {job_id!r} may not write scene JSON {scene[:3]}. Park the row with '
                     f'waiting_for: JSON-COMPARTMENTS (Hadi 17:31: no building on a bad structure). '
                     f'Only JSONC*/JSON-COMPARTMENTS* jobs write scenes until the gate row is done.')


def _test():
    import tempfile
    d = tempfile.mkdtemp()
    open(os.path.join(d, 'JSON-COMPARTMENTS.md'), 'w').write('---\nid: JSON-COMPARTMENTS\nstatus: claimed\n---\n')
    out, ok = [], True
    for job, rels, want in (('FAKE-1234', ['system/scenes/section-zero/unit-05.json'], 'refused'),
                            ('JSONC-TEST', ['system/scenes/section-zero/unit-05.json'], 'allowed'),
                            ('FAKE-1234', ['system/compiler/v2/live.js'], 'allowed'),
                            ('FAKE-1234', ['system/scenes/assets/unit-04/x.png'], 'allowed')):
        try: r = check(job, rels, d); got = 'allowed'
        except SystemExit as e: r = str(e); got = 'refused'
        ok &= got == want; out.append(f'{job} {rels[0]} -> {got} (want {want}) :: {r[:110]}')
    open(os.path.join(d, 'JSON-COMPARTMENTS.md'), 'w').write('---\nstatus: done\n---\n')
    try: r = check('FAKE-1234', ['system/scenes/x.json'], d); got = 'allowed'
    except SystemExit: got = 'refused'
    ok &= got == 'allowed'; out.append(f'gate done: FAKE-1234 scene -> {got} (want allowed)')
    print('\n'.join(out)); print('PASS' if ok else 'FAIL'); return 0 if ok else 1


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): print(__doc__); sys.exit(0)
    if a[0] == '--test': sys.exit(_test())
    try: print(check(a[0], a[1:])); sys.exit(0)
    except SystemExit as e:
        if isinstance(e.code, str): print(e.code, file=sys.stderr); sys.exit(7)
        raise
