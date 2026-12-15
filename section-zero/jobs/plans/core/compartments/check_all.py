#!/usr/bin/env python3
"""check_all — run the generic compartments core over every unit file of one video (iterate-to-zero).

Usage:
  python3 plans/core/compartments/check_all.py --config <video config.json> [--summary]
  python3 plans/core/compartments/check_all.py --config <video config.json> --selftest
  --allow-missing U1,U2   exit 0 instead of 3 only when every missing unit file is in this named list and no file is legacy
Paths in the config are relative to the config's "base" (default: the directory holding the config).

Config (per video; the ONLY video-specific input):
  {"video": "<name>", "base": "<dir>", "root": "<root file or null>", "standards": "<standards json>",
   "take_root": "<dir that take paths are relative to, or null>",
   "units": [{"id": "unit-01", "file": "<unit file>"}, ...],          # story order
   "samples": [{"file": "<unit file>", "expect_checks": {"C02": 6}}]}  # selftest on real data

Output: one finding per line on stdout, JSON {"unit","beat","element","check","value","expected"}.
  --summary adds one final JSON line {"summary": {...}} on stderr (counts per check, per unit, missing).
Exit codes:
  0  every unit file present, compartments/3, 0 findings
  1  findings (any count > 0)
  2  usage / config / unreadable JSON
  3  0 findings in the files present, but some unit files are missing or not yet compartments/3
     (migration pending; listed in the summary)
"""
import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compartments_core as core  # noqa: E402


def load_config(path):
    cfg = json.load(open(path))
    base = cfg.get('base') or '.'
    base = base if os.path.isabs(base) else os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(path)), base))

    def P(p):
        return None if not p else (p if os.path.isabs(p) else os.path.join(base, p))
    return cfg, P


LAST = {'missing': [], 'legacy': []}


def run(cfg, P, summary=False):
    stds = core.load_standards(P(cfg.get('standards')))
    take_root = P(cfg.get('take_root'))
    docs, missing, legacy = {}, [], []
    for u in cfg.get('units', []):
        p = P(u.get('file'))
        if not p or not os.path.exists(p):
            missing.append(u['id'])
            continue
        d = json.load(open(p))
        if d.get('schema') != core.SCHEMA:
            legacy.append(u['id'])
            continue
        docs[u['id']] = d
    ids = {uid: core.ids_of(d) for uid, d in docs.items()}
    findings, prev = [], None
    order = [u['id'] for u in cfg.get('units', [])]
    for uid in order:
        if uid not in docs:
            prev = None
            continue
        d = docs[uid]
        foreign = set().union(*[v for k, v in ids.items() if k != uid]) if len(ids) > 1 else set()
        findings += core.check_unit(d, stds, take_root, foreign, prev)
        prev = ((d.get('unit') or {}).get('visual') or {}).get('carry_out')
    if cfg.get('root') and os.path.exists(P(cfg['root'])):
        r = json.load(open(P(cfg['root'])))
        if r.get('schema') == core.SCHEMA:
            findings += core.check_root(r, docs)
        else:
            legacy.append('root')
    for f in findings:
        print(json.dumps(f, ensure_ascii=False))
    if summary:
        s = {'video': cfg.get('video'), 'findings': len(findings),
             'by_check': dict(collections.Counter(f['check'] for f in findings)),
             'by_unit': dict(collections.Counter(str(f['unit']) for f in findings)),
             'checked_units': sorted(docs), 'missing_units': missing, 'not_compartments3': legacy}
        print(json.dumps({'summary': s}), file=sys.stderr)
    LAST['missing'], LAST['legacy'] = list(missing), list(legacy)
    if findings:
        return 1
    return 3 if (missing or legacy) else 0


def selftest(cfg, P):
    rc = subprocess.call([sys.executable, os.path.join(HERE, 'compartments_core.py'), '--selftest'])
    ok = rc == 0
    stds = core.load_standards(P(cfg.get('standards')))
    for s in cfg.get('samples', []):
        d = json.load(open(P(s['file'])))
        f = core.check_unit(d, stds, P(cfg.get('take_root')))
        got = dict(collections.Counter(x['check'] for x in f))
        exp = s.get('expect_checks', {})
        match = got == exp
        print(f'{"PASSED " if match else "FAILED "} real sample {s["file"]}: findings by check {got} '
              f'(expected {exp})')
        for x in f:
            print('   ', json.dumps(x))
        ok &= match
    print('OK' if ok else 'FAIL')
    return 0 if ok else 1


def main(argv):
    if '--config' not in argv:
        print(__doc__)
        return 2
    try:
        cfg, P = load_config(argv[argv.index('--config') + 1])
        if '--selftest' in argv:
            return selftest(cfg, P)
        rc = run(cfg, P, '--summary' in argv)
        if rc == 3 and '--allow-missing' in argv:      # n-1654: only the NAMED unit ids may be missing; a legacy file never passes
            allowed = set(argv[argv.index('--allow-missing') + 1].split(','))
            extra = [u for u in LAST['missing'] if u not in allowed]
            if LAST['legacy'] or extra:
                print(f'check_all: missing beyond --allow-missing {extra} · not compartments/3 {LAST["legacy"]}', file=sys.stderr)
                return 3
            return 0
        return rc
    except (OSError, ValueError, KeyError) as e:
        print(f'check_all: {type(e).__name__}: {e}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
