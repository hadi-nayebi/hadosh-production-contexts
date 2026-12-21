#!/usr/bin/env python3
"""split_beat: B -> B + <new_id> at beat-local cut_s, pause_s silence between (ids stable, never renumber).
Edit core = migration_acceptance.edit_split (imported): timing, anchors [@B,off>=cut] and [@B,"beat_end"] -> new beat,
scene/unit range end, words onset>=cut, first-segment len on the clip AND every voice variant (mixed/ravi modes).
Added here: refusals before any write, word-anchored signals re-pointed, real second-half audio.

Second half audio must be its own regenerated Ravi take: --second-asset <asset id already registered in the owning
unit file>. Without it the op refuses; --fixture-ok runs with a flagged TEST FIXTURE (same wav) and exits 3.

Usage: split_beat.py --tree <scenes> --beat B --cut-s S --pause-s P --new-id B.1 [--second-asset ID]
       [--narration2 TEXT] [--fixture-ok] [--dry-run]"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editlib as E


def main():
    ap = argparse.ArgumentParser()
    for k in ('--tree', '--beat', '--new-id'):
        ap.add_argument(k, required=True)
    ap.add_argument('--cut-s', type=float, required=True); ap.add_argument('--pause-s', type=float, default=0.0)
    ap.add_argument('--second-asset'); ap.add_argument('--narration2'); ap.add_argument('--fixture-ok', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    T = E.Tree(a.tree); bid, nid, cut = a.beat, a.new_id, a.cut_s
    path = T.find_beat(bid); u = T.load(path)
    b = u['beats'][E.by_id(u['beats'], bid)]
    # ---- refusals (nothing written yet)
    if any(x.get('id') == nid for p in T.loaded_unit_files() for x in T.load(p).get('beats', [])) or E.consumers(T, nid, False):
        raise E.Refuse(f'id {nid} already exists or is referenced')
    tm = b.get('timing', {})
    if 'src' in tm:
        L = tm['src'][1] - tm['src'][0]
    else:
        L = tm.get('dur_s', tm.get('hold_s'))
    if L is None or not (0 < cut < L):
        raise E.Refuse(f'cut_s {cut} outside beat {bid} length {L}')
    if a.second_asset:
        sa = u.get('assets', {}).get(a.second_asset)
        if not sa or not sa.get('src'):
            raise E.Refuse(f'--second-asset {a.second_asset} is not registered (with src) in {os.path.relpath(path, T.scenes)}')
    elif not a.fixture_ok:
        raise E.Refuse('second half needs its own regenerated Ravi take (--second-asset <id>); '
                       'pass --fixture-ok only for a test fixture')
    moved_words = [w['id'] for w in (b.get('words') or []) if w.get('onset_s', 0) >= cut]
    wmap = {w: f'{nid}.w{k:02d}' for k, w in enumerate(moved_words, 1)}
    others = [os.path.relpath(p, T.scenes) for p in T.all_files() if p != path]
    ext = [c for w in moved_words for c in E.consumers(T, w, False, [os.path.join(T.scenes, f) for f in others])]
    if ext:
        raise E.Refuse('moved words are referenced outside the owning unit file: ' + '; '.join(f'{f}{j}' for f, j, _ in ext[:8]))
    txn = E.Txn([path]); notes = []
    # ---- edit core (imported)
    log = {}
    E.MA.edit_split(E.MA.Tree(T.scenes, T.cfg), {'beat': bid, 'cut_s': cut, 'pause_s': a.pause_s, 'new_id': nid}, log)
    u, st = E.read(path)
    nb = u['beats'][E.by_id(u['beats'], nid)]
    # word-anchored / beat-offset signals in the owning file follow the words
    def fix(v):
        if isinstance(v, dict):
            if v.get('beat') == bid and v.get('word_id') in wmap:
                v['beat'] = nid; v['word_id'] = wmap[v['word_id']]; notes.append(f'signal ref {bid}/{v["word_id"]} -> {nid}')
            elif v.get('beat') == bid and 'word_id' not in v and isinstance(v.get('offset_s'), (int, float)) \
                    and v['offset_s'] >= cut and 'asset' not in v:
                v['beat'] = nid; v['offset_s'] = round(v['offset_s'] - cut, 6); notes.append(f'beat-offset ref -> {nid}')
            for x in v.values():
                fix(x)
        elif isinstance(v, list):
            for x in v:
                fix(x)
    fix(u.get('signals')); fix(u.get('cues'))
    fixture = True
    if a.second_asset:
        fixture = False
        nb.pop('_test_fixture', None)
        for run in u.get('audio_runs', {}).values():
            for cl in run:
                if cl.get('beat') == nid and cl.get('why') == 'migration_acceptance split fixture':
                    cl['asset'] = a.second_asset; cl['sourceStart'] = 0.0
                    cl['why'] = f'second half of {bid} after split (own Ravi take {a.second_asset})'
                    if 'voices' in cl:
                        cl['voices'] = {k: (a.second_asset if k == 'ravi' else None) for k in cl['voices']}
        for k in [k for k, v in u['assets'].items() if v.get('_test_fixture') and k.endswith('.' + nid + '-fixture')]:
            del u['assets'][k]
    if a.narration2:
        nb['written'] = {'narration': a.narration2, 'caption': a.narration2}
    E.write(path, u, st)
    notes += log.get('places', [])
    hand = [p for p in notes if 'by hand' in p]
    if fixture:
        notes.append('FLAG second-half audio is a TEST FIXTURE (same wav); regenerate with the Ravi voice before live')
    if hand:
        notes.append('FLAG hand steps above (legacy timing.src source-clock re-cut) -> blocked by Phase B row legacy->layers / times->anchors')
    E.finish(T, txn, notes, a.dry_run)
    return 3 if (fixture or hand) and not a.dry_run else 0


if __name__ == '__main__':
    E.main_wrap(main)
