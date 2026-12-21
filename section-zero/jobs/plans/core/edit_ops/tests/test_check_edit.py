#!/usr/bin/env python3
"""Planted tests for edit_ops/check_edit.mjs (adopted from Codex PR #74).

Cases, each on a copy of the current live system tree (JSON + compiler only,
no assets; the checker fetches no media):
  live       the known origin-dot-lifted descending opacity keys in the root
             picture tree are caught on current live (keys_check.py scans
             layers only and misses this). When that row lands, update this
             case to assert the finding is gone.
  baseline   the same run with --baseline of the live problems exits 0 with
             no new problems.
  signal     deleting signal words-bounce from unit-01 is caught as a
             missing signal (new vs baseline).
  object     pointing one node at an undeclared object_id is reported as
             "missing object ...", with a parseable summary (not a crash).

Usage: test_check_edit.py [--system DIR] [--work DIR]
  --system  an exported system/ dir; default: extract the live head from the
            local mirror (refs/remotes/origin/muse/section-zero-polish).
  --work    scratch dir for copies (never /tmp).
Exit 0 = all PASS.
"""
import argparse, json, os, shutil, subprocess, sys

OPS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(OPS, 'check_edit.mjs')
MIRROR = os.path.expanduser('~/workspace/section-zero/repo')
LIVE_REF = 'refs/remotes/origin/muse/section-zero-polish'
SYSTEM_REL = 'section-zero/muse-polish/system'


def extract_live(work):
    dst = os.path.join(work, 'live')
    shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
    head = subprocess.run(['git', '-C', MIRROR, 'rev-parse', LIVE_REF],
                          capture_output=True, text=True, check=True).stdout.strip()
    a = subprocess.run(['git', '-C', MIRROR, 'archive', head, SYSTEM_REL],
                       capture_output=True, check=True)
    subprocess.run(['tar', '-x', '-C', dst, '--exclude', SYSTEM_REL + '/scenes/assets'],
                   input=a.stdout, check=True)
    return os.path.join(dst, SYSTEM_REL), head


def run_check(system, baseline=None):
    cmd = ['node', CHECK, '--system', system, 'U01', 'U02', 'U03', 'U04']
    if baseline:
        cmd[4:4] = ['--baseline', baseline]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    try:
        summary = json.loads(r.stdout)
    except json.JSONDecodeError:
        summary = None
    return r.returncode, summary, r.stderr


def copy_system(system, work, name):
    dst = os.path.join(work, name)
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(system, dst, ignore=shutil.ignore_patterns('assets'))
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--system')
    ap.add_argument('--work', default=os.path.expanduser(
        '~/workspace/scratch/u1u4lock/editops-check-edit-tests'))
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    if a.system:
        system, head = os.path.abspath(a.system), '(given)'
    else:
        system, head = extract_live(a.work)
    print(f'system {system} live {head[:11]}')
    results = []

    def case(name, ok, why):
        results.append(ok)
        print(f'{"PASS" if ok else "FAIL"} {name}: {why}')

    rc, s, err = run_check(system)
    origin = [p for p in (s or {}).get('problems', [])
              if 'origin-dot-lifted' in p and 'descending' in p]
    case('live', rc == 1 and bool(origin) and bool(s.get('spaces')) and bool(s.get('objects')),
         f'rc={rc} origin-dot-lifted caught: {origin}; spaces/objects digests present')

    baseline = os.path.join(a.work, 'baseline.json')
    json.dump((s or {}).get('problems', []), open(baseline, 'w'))
    rc, s2, _ = run_check(system, baseline)
    case('baseline', rc == 0 and s2 and s2['newProblems'] == [] and s2['baselineKnown'] >= 1,
         f'rc={rc} new={s2 and s2["newProblems"]} known={s2 and s2["baselineKnown"]}')

    plant = copy_system(system, a.work, 'plant-signal')
    u1 = os.path.join(plant, 'scenes', 'section-zero', 'unit-01.json')
    doc = json.load(open(u1)); del doc['signals']['words-bounce']
    json.dump(doc, open(u1, 'w'))
    rc, s3, _ = run_check(plant, baseline)
    hit = [p for p in (s3 or {}).get('newProblems', []) if 'missing signal words-bounce' in p]
    case('signal', rc == 1 and bool(hit), f'rc={rc} new missing-signal findings: {hit[:2]}')

    plant = copy_system(system, a.work, 'plant-object')
    changed = None
    for dirpath, _, files in os.walk(os.path.join(plant, 'scenes')):
        for f in files:
            if not f.endswith('.json'):
                continue
            p = os.path.join(dirpath, f)
            text = open(p).read()
            if '"object_id"' in text:
                import re
                text2, n = re.subn(r'("object_id"\s*:\s*")[^"]+"',
                                   r'\g<1>planted-missing-object"', text, count=1)
                if n:
                    open(p, 'w').write(text2); changed = p; break
        if changed:
            break
    rc, s4, err4 = run_check(plant, baseline)
    hit = [p for p in (s4 or {}).get('newProblems', [])
           if 'missing object planted-missing-object' in p]
    case('object', rc == 1 and s4 is not None and bool(hit),
         f'rc={rc} reported (not crash): {hit}; planted in {changed and os.path.basename(changed)}')

    print(f'{sum(results)}/{len(results)} PASS')
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
