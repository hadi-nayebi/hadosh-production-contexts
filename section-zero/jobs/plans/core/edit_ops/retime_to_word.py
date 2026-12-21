#!/usr/bin/env python3
"""retime_to_word: set ONE node time or ONE track key time to a word pointer (audio = the only time source).

  python3 edit_ops/retime_to_word.py --tree <scenes_dir> --in <beat|scene|unit id> --node <node id>
        (--track <name> --key <index> | --time start|end)
        --word <word id, e.g. B013.w08> [--offset <s>] [--dry-run]

Stored form (what player.js plays, and its documented source, side by side):
  key/time = ["@<word's beat>", onset_s + offset]   (beat pointer; the player resolves it in beat, scene and unit
                                                     layers; see player.js resolveSequence anchors)
  source   = {"beat", "word_id", "offset_s"}       track key: dict-form key {"at", "value", "ease"|"hold", "word"};
             a list-form track is converted to dict form value-for-value (the player reads both identically);
             node time: "time_words": [start source|null, end source|null] on the node.
Refusals (exit 2): a numeric --at/--offset that is not a word offset (film seconds are never written; there is no
--seconds option); unknown word id; the node is in the legacy film-clock tree (pointers are not resolved there);
a scene-layer node pointing at a beat outside the scene; the key/time index does not exist.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _content_helpers as H
from add_object_state import container

R6 = lambda x: round(x * 1e6) / 1e6


def find_word(T, wid):
    bid = wid.rsplit('.w', 1)[0] if '.w' in wid else None
    beats = [bid] if bid else []
    for b0 in beats:
        f, i, _ = T.find_beat(b0)
        b = T.doc(f)['beats'][i]
        for w in b.get('words') or []:
            if w.get('id') == wid and isinstance(w.get('onset_s'), (int, float)):
                return b0, w
    raise H.Refuse(f'word {wid}: not in the word table of beat {bid} (word ids look like <beat>.wNN)')


def to_dict_key(k):
    if isinstance(k, dict):
        return k
    d = {'at': k[0], 'value': k[1]}
    if len(k) > 2 and k[2] is not None:
        if k[2] == 'hold':
            d['hold'] = True
        else:
            d['ease'] = k[2]
    return d


def main(argv=None):
    ap = H.common_args(argparse.ArgumentParser(description=__doc__.split('\n')[0]))
    ap.add_argument('--in', dest='within', required=True); ap.add_argument('--node', required=True)
    ap.add_argument('--track'); ap.add_argument('--key', type=int); ap.add_argument('--time', choices=('start', 'end'))
    ap.add_argument('--word', required=True); ap.add_argument('--offset', type=float, default=0.0)
    ap.add_argument('--at', help='refused: film seconds are never stored')
    a = ap.parse_args(argv)
    if a.at is not None:
        raise H.Refuse(f'--at {a.at}: stored film-second literals are refused (audio is the only time source); '
                       'give --word and --offset')
    if (a.track is None) == (a.time is None):
        raise H.Refuse('give exactly one of --track/--key or --time start|end')
    T = H.Tree(a.tree, H.load_cfg(a.config))
    wbeat, w = find_word(T, a.word)
    f, path = container(T, a.within)
    c = T.doc(f)
    for k in path:
        c = c[k]
    if path[0] == 'scenes':
        f2, i2, _ = T.find_beat(wbeat)
        order = [b['id'] for b in T.doc(f2)['beats']]
        b0, b1 = c['beats']
        if f2 != f or not (order.index(b0) <= order.index(wbeat) <= order.index(b1)):
            raise H.Refuse(f'scene {a.within} spans {b0}..{b1}; a scene-layer pointer to {wbeat} is refused by the player')
    hits = []
    def walk(v):
        if isinstance(v, dict):
            if v.get('id') == a.node:
                hits.append(v)
            for x in v.values(): walk(x)
        elif isinstance(v, list):
            for x in v: walk(x)
    walk((c.get('visual') or {}).get('nodes', []))
    if len(hits) != 1:
        legacy = [x for x in T.find_nodes(f, a.node) if x[1][:1] == ['nodes']]
        if legacy:
            raise H.Refuse(f'node {a.node} is in the legacy film-clock tree ({f}::nodes); beat pointers are not '
                           'resolved there (PHASE-B times->beat-anchors rows)')
        raise H.Refuse(f'node {a.node} found {len(hits)}x in {a.within} visual.nodes')
    n = hits[0]
    ptr = ['@' + wbeat, R6(w['onset_s'] + a.offset)]
    src = {'beat': wbeat, 'word_id': a.word, 'offset_s': a.offset}
    if a.time:
        t = n.get('time')
        if not isinstance(t, list) or len(t) != 2:
            raise H.Refuse(f'node {a.node} has no [start, end] time')
        i = 0 if a.time == 'start' else 1
        old = t[i]; t[i] = ptr
        tw = n.get('time_words') or [None, None]; tw[i] = src; n['time_words'] = tw
        print(f'  {a.within}/{a.node}.time[{i}]: {old} -> {ptr}  (word {a.word} "{w.get("word")}" {a.offset:+g}s)')
    else:
        trk = (n.get('tracks') or {}).get(a.track)
        if not isinstance(trk, list) or not trk or a.key is None or not (0 <= a.key < len(trk)):
            raise H.Refuse(f'node {a.node} track {a.track} has no key {a.key}')
        if not all(isinstance(k, (list, dict)) for k in trk):
            raise H.Refuse(f'track {a.track} is not a key list')
        conv = any(isinstance(k, list) for k in trk)
        trk[:] = [to_dict_key(k) for k in trk]
        old = trk[a.key]['at']
        k = trk[a.key]; k['at'] = ptr; k['word'] = src
        print(f'  {a.within}/{a.node}.tracks.{a.track}[{a.key}].at: {old} -> {ptr}  (word {a.word} "{w.get("word")}" '
              f'{a.offset:+g}s)' + ('  [track converted to dict-form keys, values unchanged]' if conv else ''))
    T.commit({f: None}, dry=a.dry_run)
    return 0


if __name__ == '__main__':
    sys.exit(main())
