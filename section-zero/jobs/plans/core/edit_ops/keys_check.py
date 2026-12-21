#!/usr/bin/env python3
"""keys_check (adopted from codex-verify/anchored_key_order.py, Codex/verifier 2026-12-21): after player resolution
(player.js resolveIncludes + resolveSequence), every keyframe list in unit/scene/beat layers must be non-decreasing
in time. Catches stale anchored keys after a beat reorder/move (B043/B044 swap: the B044 join pulse sampled opacity 0
instead of 0.18). Also reports stale keys: object keyframes ({"at": ...}) whose time did not resolve to a number.

Usage: keys_check.py --tree <scenes_dir> [--base <scenes_dir>]   resolve with the player and scan (--base: new only)
       keys_check.py --resolved <player_resolved.json>           scan an already-resolved spec
       keys_check.py --selftest [--cases <file>]                  planted test from the per-video case file
Exit 1 on any (new) finding. Video-agnostic: fixture paths come from plans/context/edit_ops_cases.json."""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editlib as E


def scan(R):
    """R = resolved spec with `_layers` (player full spec) or `layers` (editlib.player summary)."""
    bad = []
    def keys(v, path):
        if isinstance(v, dict):
            for k, x in v.items():
                keys(x, path + '/' + k)
        elif isinstance(v, list):
            if len(v) > 1 and all(isinstance(e, list) and e and isinstance(e[0], (int, float)) for e in v):
                for i in range(1, len(v)):
                    if v[i][0] < v[i - 1][0] - 1e-9:
                        bad.append(('descending', path, i, v[i - 1][0], v[i][0]))
            elif v and all(isinstance(e, dict) and 'at' in e for e in v):
                prev = None
                for i, e in enumerate(v):
                    t = e['at']
                    if not isinstance(t, (int, float)) or isinstance(t, bool):
                        bad.append(('stale', path, i, None, repr(t)[:40])); continue
                    if prev is not None and t < prev - 1e-9:
                        bad.append(('descending', path, i, prev, t))
                    prev = t
            else:
                for i, x in enumerate(v):
                    keys(x, path + f'[{i}]')
    for L in R.get('_layers', R.get('layers', [])):
        own = L.get('unit') or L.get('scene') or L.get('beat')
        def walk(n):
            keys(n.get('tracks') or {}, f'{own}:{n.get("id")}/tracks')
            for c in n.get('children') or []:
                walk(c)
        for n in L['nodes']:
            walk(n)
    return bad


def check(scenes, work, base=None):
    f = scan(E.player(scenes, work))
    if base:
        b = {x[:3] for x in scan(E.player(base, work))}
        f = [x for x in f if x[:3] not in b]
    return f


def selftest(cases_p):
    c = json.load(open(cases_p))['cases']['keys_check_planted_swap']
    b0 = scan(json.load(open(os.path.expanduser(c['fixture_base']))))
    b1 = scan(json.load(open(os.path.expanduser(c['fixture_swap']))))
    ok = not b0 and b1 and any(c['finding_has'] in x[1] for x in b1)
    print('base findings', len(b0), b0[:3]); print('planted swap findings', len(b1), b1[:3])
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--tree'); ap.add_argument('--base'); ap.add_argument('--resolved')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--cases', default=os.path.join(E.MA.PLANS, 'context', 'edit_ops_cases.json'))
    ap.add_argument('--work', default=os.path.join(os.environ.get('TMPDIR', '.'), 'keys_check'))
    a = ap.parse_args()
    if a.selftest:
        return selftest(a.cases)
    f = scan(json.load(open(a.resolved))) if a.resolved else \
        check(os.path.expanduser(a.tree), a.work, a.base and os.path.expanduser(a.base))
    for x in f:
        print(f'{x[0].upper()} {x[1]} key[{x[2]}]: {x[3]} -> {x[4]}')
    print(f'keys_check: {len(f)} finding(s)')
    return 1 if f else 0


if __name__ == '__main__':
    E.main_wrap(main)
