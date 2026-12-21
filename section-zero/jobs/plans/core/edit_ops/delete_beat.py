#!/usr/bin/env python3
"""delete_beat: remove a beat only when nothing else still consumes it.
Owned items go with it: its own audio clips (clip.beat == B) and their asset entries when no other consumer uses
them. A scene/unit range edge on B moves to the neighbour beat; a scene holding only B is refused (delete the scene).
Every other consumer (anchors, signals, word refs, cues, root references, other files) refuses the delete and is
listed, so it can be removed or re-pointed first by its own row.

Usage: delete_beat.py --tree <scenes> --beat B [--dry-run]"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editlib as E


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--tree', required=True); ap.add_argument('--beat', required=True)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    T = E.Tree(a.tree); bid = a.beat; path = T.find_beat(bid); rel = os.path.relpath(path, T.scenes)
    u, st = E.read(path)
    own_clips = {(r, c['id']) for r, run in u.get('audio_runs', {}).items() for c in run if c.get('beat') == bid}
    blockers = []
    for f, jp, v in E.consumers(T, bid):
        if f == rel and re.fullmatch(r'/beats\[\d+\](/.*)?', jp) and jp.startswith(f'/beats[{E.by_id(u["beats"], bid)}]'):
            continue                                    # inside the beat itself
        if f == rel and re.fullmatch(r'/audio_runs/[^/]+\[\d+\]/beat', jp):
            continue                                    # its own clip
        if f == rel and re.fullmatch(r'/(scenes|unit)\[\d+\]/beats\[\d+\]', jp):
            continue                                    # range edge, handled below
        blockers.append(f'{f}{jp} = {v!r}'[:160])
    sigs = sorted({m.group(1) for b in blockers for m in [re.search(r'/signals/([^/]+)/', b)] if m})
    for sg in sigs:                                  # what still listens to the signals this beat drives
        for f, jp, v in E.consumers(T, sg, False):
            if not jp.startswith('/signals/'):
                blockers.append(f'  via signal {sg}: {f}{jp}'[:160])
    if blockers:
        raise E.Refuse(f'{len(blockers)} consumer(s) of {bid} remain:\n  ' + '\n  '.join(blockers))
    ids = [b['id'] for b in u['beats']]; i = ids.index(bid); notes = []
    for key in ('scenes', 'unit'):
        for s in (u.get(key) if isinstance(u.get(key), list) else [u.get(key)]):
            if not s or not s.get('beats'):
                continue
            if s['beats'][0] == bid and s['beats'][-1] == bid:
                raise E.Refuse(f'{key} {s["id"]} holds only {bid}; delete/merge the scene first')
            if s['beats'][0] == bid:
                s['beats'][0] = ids[i + 1]; notes.append(f'{s["id"]}.beats start -> {ids[i + 1]}')
            if s['beats'][-1] == bid:
                s['beats'][-1] = ids[i - 1]; notes.append(f'{s["id"]}.beats end -> {ids[i - 1]}')
    del u['beats'][i]
    gone_assets = set()
    for r, run in u.get('audio_runs', {}).items():
        for c in [c for c in run if (r, c['id']) in own_clips]:
            run.remove(c); notes.append(f'clip {c["id"]} removed with {bid}')
            gone_assets |= {c.get('asset')} | {(v if isinstance(v, str) else v.get('asset')) for v in (c.get('voices') or {}).values() if v}
    txn = E.Txn([path]); E.write(path, u, st); T._cache.clear()
    for aid in sorted(x for x in gone_assets if x):
        if aid in u.get('assets', {}) and not E.consumers(T, aid, False):
            del u['assets'][aid]; notes.append(f'asset entry {aid} removed (no consumer left)')
    E.write(path, u, st)
    return E.finish(T, txn, notes, a.dry_run)


if __name__ == '__main__':
    E.main_wrap(main)
