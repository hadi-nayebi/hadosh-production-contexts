#!/usr/bin/env python3
"""P066 / J0090 — restructure the Section Zero scene for the full-length video (PLN-P062).

Run on a worktree of the CURRENT live head (deterministic, re-runnable):
    python3 restructure.py <worktree>/system/scenes [--final-script final_script.json] [--stretches stretches.json]

What it does (scene files only; B001-B035 fragments are never touched):
  * replaces the B036+ beat-only fragments (b036-040 ... b106-107, metadata only, no nodes/clips) with one fragment
    per PLN-P062 stretch (P069-P085), named by first-last beat id (b066-072, b082a-082d, b102-107 ...);
  * beats = final_script.json order/text (122 beats total), new IDs added, retired IDs dropped (listed in
    integration.retired_beats); kept beats keep their title/unit/purpose/motifs/notes, narration = final script;
  * B036 starts where the live B035 ends (whatever time-inserts have made it), each beat lasts its final-script
    estimate (P068 rewrites times from measured takes);
  * every root $include list that enumerated the old fragments is rebuilt for the new ones (same JSON pointer);
  * units re-ranged to the new beats; motif references to retired beats remapped (logged);
  * root duration = end of the last beat; integration.playUntil = "B035" (live plays only the verified prefix).
"""
import json, os, sys, glob, argparse, collections

HERE = os.path.dirname(os.path.abspath(__file__))
P062 = os.path.join(HERE, '..', 'P062-full-video')
ROOT = 'section-zero-b001-035.final.json'
FIRST_NEW = 'B036'

# retired beat -> the beat that now carries its job (for motif references)
RETIRED_MAP = {'B069': 'B068', 'B070': 'B071', 'B090': 'B092', 'B091': 'B092', 'B098': 'B097a',
               'B100': 'B099', 'B101': 'B102', 'B103': 'B102', 'B104': 'B092b'}
# unit of each beat range in the new order (inclusive first..last, by order index)
UNIT_RANGES = [('U04', 'B034', 'B048'), ('U05', 'B049', 'B077'), ('U06', 'B078', 'B086e'),
               ('U07', 'B087', 'B099'), ('U08', 'B102', 'B107')]
NEW_TITLES = {
    'B075a': 'Kinds inside one category', 'B079a': 'Every concept: tips cover a ball',
    'B082a': 'One step across the ball: man to woman', 'B082b': 'Other shared steps: plural, past',
    'B082c': 'One direction, many words', 'B082d': 'Thin it out to a handful',
    'B086a': 'Translation is a step', 'B086b': 'Learned from translated text',
    'B086c': 'Directions alike across languages', 'B086d': 'The text calculator named',
    'B086e': 'Token space', 'B092a': 'Dictionaries go in circles', 'B092b': 'About twelve thousand directions',
    'B094a': 'The ball bursts open', 'B094b': 'Categories inside directions', 'B094c': 'Deeper means more',
    'B094d': 'It is a sketch', 'B094e': 'Boatness: tokens add', 'B094f': 'The ness step moves to house',
    'B094g': 'What makes a boat a boat', 'B094h': 'Roads join: things people make',
    'B094i': 'New plus ness', 'B094j': 'The quality of being', 'B097a': 'A prompt is a direction too'}


def fname(first, last):
    return f"b{first[1:].lower()}-{last[1:].lower()}.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scenes')
    ap.add_argument('--final-script', default=os.path.join(P062, 'final_script.json'))
    ap.add_argument('--stretches', default=os.path.join(P062, 'stretches.json'))
    ap.add_argument('--log', default=os.path.join(HERE, 'restructure.log.json'))
    a = ap.parse_args()
    sd = a.scenes
    fdir = os.path.join(sd, 'section-zero')
    rootp = os.path.join(sd, ROOT)
    root = json.load(open(rootp), object_pairs_hook=collections.OrderedDict)
    script = json.load(open(a.final_script))
    stretches = json.load(open(a.stretches))
    log = {'retired_dropped': [], 'new_beats': [], 'motif_remaps': [], 'fragments_removed': [], 'fragments_written': [],
           'include_lists': []}

    # ---- old fragments: which are B036+ (beat-only) and which stay
    old = {}
    for p in sorted(glob.glob(os.path.join(fdir, 'b*.json'))):
        d = json.load(open(p), object_pairs_hook=collections.OrderedDict)
        ids = [b['id'] for b in d.get('beats', [])]
        if ids and ids[0] >= FIRST_NEW:
            for k in ('nodes', 'signals', 'cues', 'tracks', 'assets'):
                if d.get(k): sys.exit(f'{p}: has {k} content; refusing (not a beat-only fragment)')
            if d.get('audio_runs'): sys.exit(f'{p}: has audio runs; refusing')
            old[os.path.basename(p)] = d
    oldbeats = collections.OrderedDict((b['id'], b) for d in old.values() for b in d['beats'])
    # end of the verified/live prefix = end of B035 in its own fragment
    prefix_end = None
    for p in glob.glob(os.path.join(fdir, 'b*.json')):
        if os.path.basename(p) in old: continue
        for b in json.load(open(p)).get('beats', []):
            if b['id'] == 'B035': prefix_end = b['end']
    if prefix_end is None: sys.exit('B035 not found')

    # ---- new beats from the final script (B036 on)
    sc = [x for x in script if x['id'] >= FIRST_NEW or not x['id'].startswith('B0')]
    sc = [x for x in script if order_key(x['id']) >= order_key(FIRST_NEW)]
    keep_ids = [x['id'] for x in sc]
    for bid in oldbeats:
        if bid not in keep_ids: log['retired_dropped'].append(bid)
    t = prefix_end
    newbeats = collections.OrderedDict()
    for x in sc:
        bid = x['id']
        if bid in oldbeats:
            b = json.loads(json.dumps(oldbeats[bid]), object_pairs_hook=collections.OrderedDict)
        else:
            log['new_beats'].append(bid)
            b = collections.OrderedDict([
                ('id', bid), ('title', NEW_TITLES.get(bid, x['text'][:40])), ('unit', None), ('start', 0), ('end', 0),
                ('purpose', f"{NEW_TITLES.get(bid, '')} — new beat (arc v4, PLN-P062); visuals per its stretch build job"),
                ('motifs', []),
                ('written', collections.OrderedDict([('narration', x['text']), ('on_screen_text', []),
                                                     ('on_screen_text_note', 'set by the stretch build job')])),
                ('visual', collections.OrderedDict([('notes', 'New beat: built by its stretch job (PLN-P062 §2).')])),
                ('audio', collections.OrderedDict([('voice', 'Ravi TTS placeholder until Hadi approves the wording (P064/P068)'),
                                                   ('music', 'continuous score (P067)'), ('sfx', [])])),
                ('status', f"new ({x.get('kind')}); wording per final_script.json (P062/P065)")])
        b['written']['narration'] = x['text']
        b['start'] = round(t, 3); t += float(x['dur']); b['end'] = round(t, 3)
        b['timing'] = f"estimate {x['dur']} s ({x.get('src', '')}); P068 replaces with the measured Ravi take"
        newbeats[bid] = b
    # units
    order = list(newbeats)
    for uid, f, l in UNIT_RANGES:
        if f not in newbeats and order_key(f) < order_key(FIRST_NEW): continue
        lo = order.index(f) if f in newbeats else 0
        for bid in order[lo:order.index(l) + 1]: newbeats[bid]['unit'] = uid
    missing_unit = [b for b in newbeats if not newbeats[b]['unit']]
    if missing_unit: sys.exit(f'no unit for {missing_unit}')

    # ---- fragments per stretch
    newfrags = []
    for s in stretches:
        name = fname(s['first'], s['last'])
        beats = [newbeats[i] for i in s['ids']]
        frag = collections.OrderedDict([
            ('_readme', [f"Fragment of {ROOT}: beats {s['first']}-{s['last']} and the render subtrees / clips / signals / cues this stretch owns.",
                         'Paths (asset srcs, includes) are relative to the ROOT scene file. Joined by the generic $include (player.js).']),
            ('stretch', collections.OrderedDict([('id', name[:-5]), ('build_job', s['job']), ('talking_point', s['desc']),
                                                 ('kind', s['kind']), ('plan', 'plans/plan/PLN-P062-full-video.md §2')])),
            ('beats', beats), ('nodes', {}), ('signals', {}), ('cues', {}), ('tracks', {}), ('assets', {})])
        newfrags.append((name, frag))
    covered = [i for s in stretches for i in s['ids']]
    if covered != order: sys.exit(f'stretches do not cover the script in order: {set(order) ^ set(covered)}')

    # ---- rebuild every root include list that enumerated the old fragments
    oldset = set(old)
    newnames = [n for n, _ in newfrags]
    newkeys = {n: set(f.keys()) for n, f in newfrags}

    def fix_list(lst, where):
        idx = [i for i, e in enumerate(lst) if inc_file(e) in oldset]
        if not idx: return lst
        ptrs = {inc_ptr(lst[i]) for i in idx}
        if len(ptrs) != 1: sys.exit(f'{where}: mixed pointers {ptrs}')
        ptr = ptrs.pop(); wrap = isinstance(lst[idx[0]], dict)
        top = ptr.strip('/').split('/')[0]
        repl = [f'section-zero/{n}#{ptr}' for n in newnames if top in newkeys[n]]
        repl = [{'$include': r} for r in repl] if wrap else repl
        out = lst[:idx[0]] + repl + [e for i, e in enumerate(lst[idx[0]:], idx[0]) if i not in idx]
        log['include_lists'].append({'where': where, 'removed': len(idx), 'added': len(repl), 'pointer': ptr})
        return out

    def walk(n, where):
        if isinstance(n, dict):
            for k in list(n.keys()):
                v = n[k]
                if isinstance(v, list): n[k] = fix_list(v, f'{where}.{k}')
                walk(n[k], f'{where}.{k}')
        elif isinstance(n, list):
            for i, v in enumerate(n): walk(v, f'{where}[{i}]')
    walk(root, 'root')
    left = []; gone = oldset - set(newnames)
    def scan(n):
        if isinstance(n, dict):
            if inc_file(n) in gone: left.append(n)
            for v in n.values(): scan(v)
        elif isinstance(n, list):
            for v in n:
                if isinstance(v, str) and inc_file(v) in gone: left.append(v)
                scan(v)
    scan(root)
    if left: sys.exit(f'unrewritten includes to old fragments: {left[:3]}')

    # ---- units, motifs, duration, playUntil
    allbeats_order = None
    for u in root['units']:
        rng = [r for r in UNIT_RANGES if r[0] == u['id']]
        if not rng or not u.get('beats'): continue
        f, l = rng[0][1], rng[0][2]
        u['beats'] = [u['beats'][0] if order_key(u['beats'][0]) < order_key(FIRST_NEW) else f, l]
        if l in newbeats: u['end'] = newbeats[l]['end']
        if f in newbeats: u['start'] = newbeats[f]['start']
    for m in root.get('story', {}).get('motifs', []):
        for kind in ('setups', 'payoffs'):
            for x in m.get(kind, []):
                if x.get('beat') in RETIRED_MAP:
                    log['motif_remaps'].append({'motif': m['id'], kind: x['beat'], 'to': RETIRED_MAP[x['beat']]})
                    x['how'] = f"{x.get('how', '')} (was {x['beat']}, retired in arc v4; carried by {RETIRED_MAP[x['beat']]})"
                    x['beat'] = RETIRED_MAP[x['beat']]
    end = newbeats[order[-1]]['end']
    root['duration'] = round(end, 3)
    integ = root.setdefault('integration', collections.OrderedDict())
    integ['playUntil'] = 'B035'
    integ['playUntil_why'] = ("Live plays only the verified CONTIGUOUS prefix (PLN-P062 §5): a beat id = play to that beat's end "
                              "(follows time-inserts), a number = seconds. The integrator moves it to the last beat of the newest "
                              "stretch whose earlier stretches are all verified. Builders/previews open the live page with ?full=1.")
    integ['timeline'] = ("B036+ beat times are estimates from plans/jobs/P062-full-video/final_script.json (syllables/5.0 + pauses); "
                         "P068 rewrites them once from the measured Ravi takes.")
    integ['retired_beats'] = sorted(set(log['retired_dropped']) | set(integ.get('retired_beats', [])))
    integ['fragments'] = 'B001-B035: original five-beat fragments; B036 on: one fragment per PLN-P062 stretch (P069-P085), named first-last beat id.'

    # ---- write
    for n in sorted(oldset - set(newnames)):
        os.remove(os.path.join(fdir, n)); log['fragments_removed'].append(n)
    for n, f in newfrags:
        with open(os.path.join(fdir, n), 'w') as fh: json.dump(f, fh, indent=1, ensure_ascii=False); fh.write('\n')
        log['fragments_written'].append(n)
    with open(rootp, 'w') as fh: json.dump(root, fh, indent=1, ensure_ascii=False); fh.write('\n')
    log.update({'prefix_end_B035': prefix_end, 'duration': root['duration'], 'beats_b036_on': len(order)})
    json.dump(log, open(a.log, 'w'), indent=2)
    print(json.dumps({k: (v if not isinstance(v, list) or len(v) < 30 else len(v)) for k, v in log.items()}, indent=1))


def inc_file(e):
    s = e.get('$include') if isinstance(e, dict) else e
    if not isinstance(s, str) or not s.startswith('section-zero/'): return None
    return s.split('#')[0].split('/', 1)[1]


def inc_ptr(e):
    s = e.get('$include') if isinstance(e, dict) else e
    return '#'.join(s.split('#')[1:]) if '#' in s else ''


def order_key(bid):
    return (int(bid[1:4]), bid[4:])


if __name__ == '__main__':
    main()
