#!/usr/bin/env python3
"""Planted tests for plans/core/edit_ops: one fresh copy of the live tree per case, the op run as a CLI on the copy,
then the proofs (imported from migration_acceptance via editlib):
  files touched = owning unit file only (add_unit: + root + the new unit file)
  python twin + player: every resolved time unchanged, or shifted by exactly the added duration after the edit point,
      or local to the edited beats/scenes; nothing removed
  structure gate: no rule worse than the unedited copy, S1/S2 = 0
  keys_check: no new descending/stale key
Refuse cases pass when the op exits 2, writes nothing and names the expected cause.
An apply case with `blocked_by` (legacy picture still drawn via source-clock timing.src) reports BLOCKED with the
reason when a proof fails for that reason; never a faked PASS.

Usage: run_tests.py [--cases <file>] [--only a,b] [--rebuild]   (cases: plans/context/edit_ops_cases.json)"""
import argparse, json, os, re, shutil, subprocess, sys, time
OPS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, OPS)
import editlib as E
import keys_check


def extract(c, dst):
    cfg = E.MA.load_cfg(); repo = os.path.expanduser(cfg['mirror'])
    shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
    a = subprocess.run(['git', '-C', repo, 'archive', c['source_commit']] + c['extract_paths'], capture_output=True, check=True)
    subprocess.run(['tar', '-x', '-C', dst, '--exclude', c['source_scenes'] + '/assets'], input=a.stdout, check=True)
    return os.path.join(dst, c['source_scenes'])


def files_expected(T, spec):
    out = set()
    for s in spec:
        if s == '@root':
            out.add(T.cfg['root'])
        elif s.startswith('@unit:'):
            out.add(T.unit_rel(s[6:]))
        elif s.startswith('@beat:'):
            out.add(os.path.relpath(T.find_beat(s[6:]), T.scenes))
    return out


def run_case(name, c, base, work, cfg):
    t0 = time.time(); L = {'case': name, 'op': c['op']}
    cs = E.MA.copy_tree(base, os.path.join(work, name))
    T = E.Tree(cs)
    exp_files = files_expected(E.Tree(base), c.get('files', [])) if c['expect'] == 'apply' else set()
    r = subprocess.run([sys.executable, os.path.join(OPS, c['op'] + '.py'), '--tree', cs] + c['args'],
                       capture_output=True, text=True, env=dict(os.environ))
    L['exit'] = r.returncode; L['out'] = (r.stdout + r.stderr)[-1500:]
    fd = E.file_diff(base, cs); L['files'] = [f['file'] for f in fd]
    if c['expect'] == 'refuse':
        ok = r.returncode == 2 and not fd and c.get('refuse_has', '') in r.stdout
        L['status'] = 'PASS' if ok else 'FAIL'
        L['why'] = 'refused, nothing written' if ok else f'exit {r.returncode}, files {L["files"]}'
        L['s'] = round(time.time() - t0, 1); return L
    fails, blocked = [], []
    if r.returncode not in (0, 3):
        fails.append(f'op exit {r.returncode}')
    if set(L['files']) != exp_files:
        fails.append(f'files {sorted(L["files"])} != {sorted(exp_files)}')
    if r.returncode == 3:
        blocked.append('op flagged hand step / fixture: ' + '; '.join(l for l in r.stdout.splitlines() if l.startswith('NOTE FLAG')))
    if not fails:
        info = {'edited_beats': c.get('edited', []), 'edited_scenes': [e for e in c.get('edited', []) if not e.startswith('B')],
                'new': {k: ('after', v) for k, v in c.get('new', {}).items()}, 'd': 0.0, 'point_beat': None}
        if c.get('point'):
            info.update(point_beat=c['point'][0], point_local=c['point'][1], d=float(c['point'][2]))
        try:
            tp = E.timing_proof(base, cs, info, os.path.join(work, '_res'))
            R = tp.pop('player_after')
            L['timing'] = tp
            for tw in ('python', 'player'):
                if tp[tw]['other_n'] or tp[tw]['removed_n']:
                    fails.append(f'{tw}: {tp[tw]["other_n"]} unexpected / {tp[tw]["removed_n"]} removed leaves, e.g. {tp[tw]["other"][:2] or tp[tw]["removed"][:2]}')
            for n in c.get('new', {}):
                seq = next((e for e in R['seq'] if e.get('id') == n or e.get('beat') == n), None)
                if seq is not None and not seq.get('src'):
                    blocked.append(f'legacy picture blank in {n} (seq src null)')
        except E.Refuse as e:
            fails.append(str(e))
        g = E.gate(cs, base); L['gate'] = {'worse': g['worse'], 'S1': g['S1'], 'S2': g['S2']}
        if not g['pass']:
            (blocked if c.get('blocked_by') and set(g['worse']) <= {'S5'} and not g['S1'] and not g['S2'] else fails).append(f'gate worse {g["worse"]}')
        kc = keys_check.check(cs, os.path.join(work, '_kc'), base)
        if kc:
            fails.append(f'keys_check {len(kc)} new: {kc[:2]}')
    if fails:
        L['status'], L['why'] = 'FAIL', fails
    elif blocked and c.get('blocked_by'):
        L['status'], L['why'] = 'BLOCKED by ' + c['blocked_by'], blocked
    elif blocked:
        L['status'], L['why'] = 'FAIL', blocked
    else:
        L['status'], L['why'] = 'PASS', 'one file, shift by calculation, gate no-regress, keys ascending'
    L['s'] = round(time.time() - t0, 1)
    return L


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cases', default=os.path.join(E.MA.PLANS, 'context', 'edit_ops_cases.json'))
    ap.add_argument('--only'); ap.add_argument('--rebuild', action='store_true')
    a = ap.parse_args()
    C = json.load(open(a.cases)); work = os.path.expanduser(C['work']); os.makedirs(work, exist_ok=True)
    os.environ['TMPDIR'] = os.path.join(work, 'tmp'); os.makedirs(os.environ['TMPDIR'], exist_ok=True)
    src = os.path.join(work, '_src'); scenes = os.path.join(src, C['source_scenes'])
    if a.rebuild or not os.path.isdir(scenes):
        scenes = extract(C, src)
    base = E.MA.copy_tree(scenes, os.path.join(work, 'base'))
    only = set(a.only.split(',')) if a.only else None; logs = []
    for name, c in C['cases'].items():
        if only and name not in only:
            continue
        if c['op'] == 'keys_check_planted':
            rc = keys_check.selftest(a.cases)
            L = {'case': name, 'op': 'keys_check', 'status': 'PASS' if rc == 0 else 'FAIL',
                 'why': 'fixtures: base 0 findings, planted swap finds ' + c['finding_has']}
        else:
            L = run_case(name, c, base, work, E.MA.load_cfg())
        logs.append(L)
        print(f'{L["status"]:<12} {name:<30} {L.get("why")}'[:400], flush=True)
    json.dump(logs, open(os.path.expanduser(C['report_json']), 'w'), indent=1, default=str)
    return 0 if all(L['status'] != 'FAIL' for L in logs) else 1


if __name__ == '__main__':
    sys.exit(main())
