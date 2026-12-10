#!/usr/bin/env python3
"""Generic self-consistency validator for muse-scene/2 files with a story layer.
(A tool, not part of the player. The player ignores objective/story/units/beats.)

  python validate_scene.py SCENE.json [--film-end SECONDS]

Checks and reports violations (exit code 1 if any ERROR):
  objective   present, has title/goal/core_idea
  story       every motif has >=1 setup and >=1 payoff; motif beats exist
  units       ids unique; beat ranges exist; units tile the film without gaps/overlaps
  beats       ids unique; each beat belongs to an existing unit and lies inside that unit's range;
              beat times contiguous (start == previous end); narration text exists (written.narration)
              unless the beat is archived (zero length)
  layers      every root layer is referenced by at least one beat's visual.layers (if any beat has layers);
              every beat layer reference exists in root; every audio clip referenced exists
  rules       unit theme_rules.entrance_rule: every beat layer marked "entrance": true must name a
              signal of the declared type, whose hop count lies within [min_hops, max_hops]
  render      every asset referenced exists in assets and on disk; every cue / signal / shared track
              referenced resolves; signal types are known
Anything marked "draft: needs Hadi" is counted and listed as INFO (not an error).
"""
import json, sys, os, argparse

KNOWN_SIGNALS = {'bounce'}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('scene'); ap.add_argument('--film-end', type=float)
    a = ap.parse_args()
    s = json.load(open(a.scene)); base = os.path.dirname(os.path.abspath(a.scene))
    errs, warns, info = [], [], []
    E, Wn = errs.append, warns.append

    ob = s.get('objective')
    if not ob: E('objective: missing')
    else:
        for k in ('title', 'goal', 'core_idea'):
            if not ob.get(k): E(f'objective: missing {k}')

    beats = s.get('beats', []); units = s.get('units', [])
    bid = {}
    for b in beats:
        if b['id'] in bid: E(f'beat {b["id"]}: duplicate id')
        bid[b['id']] = b
    order = [b['id'] for b in beats]

    for m in s.get('story', {}).get('motifs', []):
        if not m.get('setups'): E(f'motif {m["id"]}: no setup')
        if not m.get('payoffs'): E(f'motif {m["id"]}: no payoff (a setup that is never paid off)')
        for kind in ('setups', 'payoffs'):
            for x in m.get(kind, []):
                if x.get('beat') not in bid: E(f'motif {m["id"]}: {kind} beat {x.get("beat")} does not exist')

    uid = {}
    for u in units:
        if u['id'] in uid: E(f'unit {u["id"]}: duplicate id')
        uid[u['id']] = u
    built_units = [u for u in units if u.get('beats')]
    prev_end = 0.0
    for u in sorted(built_units, key=lambda u: u['start']):
        b0, b1 = u['beats']
        if b0 not in bid or b1 not in bid: E(f'unit {u["id"]}: beat range {b0}-{b1} not found'); continue
        if abs(u['start'] - prev_end) > 1e-3: E(f'unit {u["id"]}: starts {u["start"]} but previous unit ends {prev_end}')
        prev_end = u['end']

    prev = None
    for b in beats:
        u = uid.get(b.get('unit'))
        if not u: E(f'beat {b["id"]}: unit {b.get("unit")} does not exist')
        elif u.get('beats'):
            i0, i1 = order.index(u['beats'][0]), order.index(u['beats'][1])
            if not (i0 <= order.index(b['id']) <= i1): E(f'beat {b["id"]}: outside its unit {u["id"]} range')
        if b['end'] < b['start']: E(f'beat {b["id"]}: ends before it starts')
        if prev and abs(b['start'] - prev['end']) > 1e-3:
            E(f'beat {b["id"]}: starts {b["start"]} but {prev["id"]} ends {prev["end"]} (not contiguous)')
        archived = abs(b['end'] - b['start']) < 1e-6
        if not archived and not (b.get('written') or {}).get('narration', '').strip():
            Wn(f'beat {b["id"]}: no narration text (written.narration)')
        prev = b
    if a.film_end and beats and abs(beats[-1]['end'] - a.film_end) > 1e-3:
        E(f'beats end at {beats[-1]["end"]}, film ends at {a.film_end}')

    root_ids = {p.get('id') for p in s['root'].get('children', [])}
    def _all_ids(n):  # a beat may name any layer of the tree (e.g. a root layer that now sits inside a wrapper)
        yield n.get('id')
        for c in n.get('children', []): yield from _all_ids(c)
    tree_ids = set(_all_ids(s['root']))
    audio_ids = {c.get('id') for c in s.get('audio', [])}
    used = set()
    signals = s.get('signals', {})
    for b in beats:
        u = uid.get(b.get('unit'), {})
        rule = (u.get('theme_rules') or {}).get('entrance_rule')
        for L in (b.get('visual') or {}).get('layers', []):
            used.add(L['layer'])
            if L['layer'] not in tree_ids: E(f'beat {b["id"]}: layer {L["layer"]} not in the layer tree')
            if not L.get('why'): Wn(f'beat {b["id"]}: layer {L["layer"]} has no why')
            if L.get('entrance') and rule:
                sg = signals.get(L.get('signal'))
                if not sg: E(f'beat {b["id"]}: entrance of {L["layer"]} has no signal, but unit {u["id"]} requires a {rule["signal_type"]} entrance')
                elif sg['type'] != rule['signal_type']: E(f'beat {b["id"]}: entrance of {L["layer"]} uses {sg["type"]}, unit {u["id"]} requires {rule["signal_type"]}')
                else:
                    h = sg.get('hops', 2)
                    if not (rule.get('min_hops', 0) <= h <= rule.get('max_hops', 99)):
                        E(f'beat {b["id"]}: {L["layer"]} bounces {h} times; unit {u["id"]} allows {rule.get("min_hops")}-{rule.get("max_hops")}')
        for c in (b.get('audio') or {}).get('clips', []):
            if c not in audio_ids: E(f'beat {b["id"]}: audio clip {c} not in audio')
    if used:
        for r in root_ids - used: Wn(f'root layer {r}: not referenced by any beat')

    assets = s.get('assets', {}); cues = s.get('cues', {}); shared = s.get('tracks', {})
    for k, v in assets.items():
        if not os.path.exists(os.path.join(base, v['src'])): E(f'asset {k}: file missing {v["src"]}')
    for k, sg in signals.items():
        if sg.get('type') not in KNOWN_SIGNALS: E(f'signal {k}: unknown type {sg.get("type")}')
        at = sg.get('at')
        if isinstance(at, str) and at not in cues: E(f'signal {k}: cue {at} missing')

    def tref(v, where):
        if isinstance(v, str) and v not in cues: E(f'{where}: cue {v} missing')
        if isinstance(v, list) and v and isinstance(v[0], str) and v[0] not in cues: E(f'{where}: cue {v[0]} missing')

    def walk(n, path):
        where = path + '/' + str(n.get('id'))
        if n.get('asset') and n['asset'] not in assets: E(f'{where}: asset {n["asset"]} missing')
        for f in n.get('frames', []):
            if f[1] not in assets: E(f'{where}: frame asset {f[1]} missing')
            tref(f[0], where)
        for t in n.get('time', []): tref(t, where)
        for k, v in (n.get('tracks') or {}).items():
            vs = [v]
            if isinstance(v, dict) and 'base' in v:
                vs = [v['base']]
                for ad in v.get('add', []):
                    if ad.get('signal') not in signals: E(f'{where}.{k}: signal {ad.get("signal")} missing')
            for x in vs:
                if isinstance(x, dict) and 'use' in x and x['use'] not in shared: E(f'{where}.{k}: shared track {x["use"]} missing')
                if isinstance(x, list):
                    for key in x: tref(key[0], f'{where}.{k}')
        for c in n.get('children', []): walk(c, where)
    walk(s['root'], '')
    for c in s.get('audio', []):
        if c.get('asset') not in assets: E(f'audio {c.get("id")}: asset {c.get("asset")} missing')

    def drafts(o, p):
        if isinstance(o, dict):
            for k, v in o.items(): drafts(v, p + '.' + k)
        elif isinstance(o, list):
            for i, v in enumerate(o): drafts(v, f'{p}[{i}]')
        elif isinstance(o, str) and 'needs Hadi' in o: info.append(p)
    for k in ('objective', 'story', 'units', 'beats'): drafts(s.get(k), k)

    for x in errs: print('ERROR  ', x)
    for x in warns: print('WARN   ', x)
    print(f'INFO    {len(info)} fields marked "draft: needs Hadi"')
    print(f'SUMMARY {len(errs)} errors, {len(warns)} warnings; {len(beats)} beats, {len(units)} units, '
          f'{len(s.get("story", {}).get("motifs", []))} motifs, {len(root_ids)} root layers')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
