"""Beat-compartment sequence resolver (generic, muse-scene/2 + root "sequence").  Python twin of
MuseScene.resolveSequence in compiler/v2/player.js -- both must give identical numbers.

Film time is never stored below the root. The film is the ordered list of beats; every beat is a closed
compartment whose contents are in beat-local seconds. This module DERIVES all film times in memory:

  beat duration  dur = timing.dur_s                       (a beat authored as one block, e.g. legacy picture)
                     | timing.hold_s                      (a silent beat)
                     | timing.lead_s + take + timing.tail_s
                       (take = playable length of the beat's narration clip: asset dur_s - sourceStart, or clip len)
                   + timing.pause_after_s (default 0)     -- a pause is a VALUE; it moves everything after it
  beat start     S(b) = sum of the durations of the beats before it (order = beats list after $include)
  unit start/end = first beat start / last beat end
  narration clip {beat, at}: `at` = beat-local time of the SPEECH ONSET (sync point). Every voice-mode variant
                 plays from S(b) + at - (variant speech onset - variant sourceStart): one onset for all modes.
                 In a lead/take/tail beat `at` is derived (= lead_s + onset of its take) and must not be stored.
  other clip     {beat, at}: `at` = beat-local file start (sound effects)
  duration       = end of the last beat (the root "duration" is only a cache; the validator compares)
  legacy picture a beat with timing.src [in, out] shows the root picture tree at source time in + local time,
                 held at `out` if the beat is longer (holds never stretch motion); a beat without src shows
                 no legacy picture.
  beat layers    beat.visual.nodes: picture nodes in beat-local time (0 = beat start), drawn only during the beat.
                 unit.visual.nodes: cross-beat nodes in unit-local time (0 = unit start); times written as
                 ["@B037", 1.2] are anchors (beat start + offset) and are resolved here, so they follow the beat.
"""
import copy

ANCHOR = '@'


class SequenceError(Exception):
    pass


def _clip_variants(c):
    out = []
    for k, v in (c.get('voices') or {}).items():
        if not v:
            continue
        out.append((k, {'asset': v} if isinstance(v, str) else v))
    return out


def _meta(assets, aid):
    a = assets.get(aid)
    if a is None:
        raise SequenceError(f'audio asset {aid} is not defined')
    if 'dur_s' not in a:
        raise SequenceError(f'audio asset {aid} has no dur_s (run tools/audio_meta.py --write)')
    return a


def _onset(assets, aid):
    a = _meta(assets, aid)
    if not a.get('speech_s'):
        raise SequenceError(f'narration asset {aid} has no speech_s (run tools/audio_meta.py --write)')
    return a['speech_s'][0]


def resolve(spec):
    """Mutates and returns spec (already include-joined). No-op without spec['sequence']."""
    if not spec.get('sequence'):
        return spec
    assets = spec.get('assets', {})
    beats = spec.get('beats', [])
    clips = spec.get('audio', [])
    by_beat = {}
    for c in clips:
        if 'beat' in c:
            by_beat.setdefault(c['beat'], []).append(c)
    # 1. durations
    t = 0.0
    seq = []
    index = {}
    for b in beats:
        tm = b.get('timing')
        if not tm:
            raise SequenceError(f'beat {b["id"]}: no timing')
        if 'src' in tm:
            d = float(tm['dur_s']) if 'dur_s' in tm else float(tm['src'][1]) - float(tm['src'][0])
        elif 'dur_s' in tm:
            d = float(tm['dur_s'])
        elif 'hold_s' in tm:
            d = float(tm['hold_s'])
        elif 'lead_s' in tm:
            nar = [c for c in by_beat.get(b['id'], []) if c.get('voices') is not None]
            if len(nar) != 1:
                raise SequenceError(f'beat {b["id"]}: lead/tail timing needs exactly one narration clip, has {len(nar)}')
            c = nar[0]
            def playable(aid, ss, ln):
                return float(ln) if ln is not None else _meta(assets, aid)['dur_s'] - ss
            take = playable(c['asset'], float(c.get('sourceStart', 0)), c.get('len'))
            for _k, v in _clip_variants(c):   # beat covers the LONGEST voice mode (class 1/3/25)
                take = max(take, playable(v['asset'], float(v.get('sourceStart', c.get('sourceStart', 0))), v.get('len')))
            d = float(tm['lead_s']) + take + float(tm.get('tail_s', 0))
        else:
            raise SequenceError(f'beat {b["id"]}: timing needs dur_s, hold_s or lead_s')
        d += float(tm.get('pause_after_s', 0))
        b['start'] = round(t, 6)
        b['end'] = round(t + d, 6)
        index[b['id']] = b
        seq.append({'id': b['id'], 'S': b['start'], 'dur': round(d, 6), 'src': tm.get('src')})
        t += d
    total = round(t, 6)
    # 2. units
    for u in spec.get('units', []):
        bb = u.get('beats') or []
        if len(bb) == 2 and bb[0] in index and bb[1] in index:
            u['start'] = index[bb[0]]['start']
            u['end'] = index[bb[1]]['end']
    # 3. clips
    for c in clips:
        if 'beat' not in c:
            raise SequenceError(f'audio clip {c.get("id")}: no beat (every clip lives in a beat)')
        b = index.get(c['beat'])
        if b is None:
            raise SequenceError(f'audio clip {c.get("id")}: beat {c["beat"]} does not exist')
        S = b['start']
        tm = b['timing']
        nar = c.get('voices') is not None
        if nar and 'lead_s' in tm:
            if 'at' in c:
                raise SequenceError(f'audio clip {c["id"]}: stores at, but beat {b["id"]} derives it from lead_s')
            at = float(tm['lead_s']) + _onset(assets, c['asset']) - float(c.get('sourceStart', 0))
        else:
            if 'at' not in c:
                raise SequenceError(f'audio clip {c.get("id")}: no at')
            at = float(c['at'])
        c['_at'] = round(at, 6)

        def place(aid, ss, ln):
            t0 = S + at - ((_onset(assets, aid) - ss) if nar else 0.0)
            L = float(ln) if ln is not None else _meta(assets, aid)['dur_s'] - ss
            return [round(t0, 6), round(t0 + L, 6)]
        c['time'] = place(c['asset'], float(c.get('sourceStart', 0)), c.get('len'))
        if c.get('voices'):
            nv = {}
            for k, v in c['voices'].items():
                if not v:
                    nv[k] = v
                    continue
                o = {'asset': v} if isinstance(v, str) else dict(v)
                o['time'] = place(o['asset'], float(o.get('sourceStart', c.get('sourceStart', 0))), o.get('len'))
                nv[k] = o
            c['voices'] = nv
    # 4. root caches and anchors
    spec['_cached_duration'] = spec.get('duration')
    spec['duration'] = total
    seqd = spec['sequence'] if isinstance(spec['sequence'], dict) else {}
    seqd = dict(seqd)
    seqd['_beats'] = seq
    spec['sequence'] = seqd
    mus = spec.get('music') or {}
    def _anchor_s(a):
        return round(index[a[0]]['start'] + float(a[1]), 6)
    for e in mus.get('edits', []):
        if isinstance(e.get('at'), list):
            e['_at_anchor'] = e['at']
            e['at'] = _anchor_s(e['at'])
        cue = e.get('cue') or {}
        if isinstance(cue.get('out_from'), list):
            cue['_out_from_anchor'] = cue['out_from']
            cue['out_from'] = _anchor_s(cue['out_from'])
    if mus.get('gainKeys'):
        mus['gainKeys'] = [[_anchor_s(t) if isinstance(t, list) else t, g] for t, g in mus['gainKeys']]
    fo = mus.get('fadeOut') or {}
    if isinstance(fo.get('at'), list):
        fo['at'] = _anchor_s(fo['at'])
    for a in (mus.get('plan') or {}).get('anchors', []):
        if isinstance(a.get('at'), list):
            a['_at_s'] = round(index[a['at'][0]]['start'] + float(a['at'][1]), 6)
    pu = (spec.get('integration') or {}).get('playUntil')
    if isinstance(pu, str) and pu in index:
        spec['integration']['_playUntil_s'] = index[pu]['end']
    elif isinstance(pu, list) and len(pu) == 2 and pu[0] in index:
        spec['integration']['_playUntil_s'] = round(index[pu[0]]['start'] + float(pu[1]), 6)
    # 4b. A/B variants: fork/rejoin seconds and option lengths are DERIVED from beat ids and
    # the option beats' hold_s; option clips are option-local {beat, at} (speech onset).
    _vars = spec.get('variants') or {}
    if isinstance(_vars, list):    # root-list shape: fork/rejoin are beat ids; derive _fork_s/_rejoin_s
        for g in _vars:
            if not isinstance(g, dict):
                continue
            if g.get('fork') in index:
                g['_fork_s'] = index[g['fork']]['start']
            if g.get('rejoin') in index:
                g['_rejoin_s'] = index[g['rejoin']]['start']
        _vars = {}
    for gid, g in _vars.items():
        if not isinstance(g, dict) or gid.startswith('_') or g.get('dormant'):
            continue
        fork = g.get('fork_beat') or g.get('fork')
        rejoin = g.get('rejoin_beat') or g.get('rejoin')
        if fork in index:
            g['fork'] = index[fork]['start']
        if rejoin in index:
            g['rejoin'] = index[rejoin]['start']
        for o in g.get('options') or []:
            obeats = [b for b in o.get('beats') or [] if isinstance(b, dict)]
            if obeats:
                t0 = 0.0
                for b in obeats:
                    d = float((b.get('timing') or {}).get('hold_s', 0))
                    b['start'] = round(t0, 6); b['end'] = round(t0 + d, 6); t0 += d
                o['length'] = round(t0, 6)
            for c in o.get('audio') or []:
                if 'at' not in c:
                    continue
                nar = c.get('voices') is not None
                at = float(c['at'])
                def oplace(aid, ss, ln):
                    t0 = at - ((_onset(assets, aid) - ss) if nar else 0.0)
                    L = float(ln) if ln is not None else _meta(assets, aid)['dur_s'] - ss
                    return [round(t0, 6), round(t0 + L, 6)]
                c['time'] = oplace(c['asset'], float(c.get('sourceStart', 0)), c.get('len'))
                if c.get('voices'):
                    nv = {}
                    for k, v in c['voices'].items():
                        if not v:
                            nv[k] = v; continue
                        oo = {'asset': v} if isinstance(v, str) else dict(v)
                        oo['time'] = oplace(oo['asset'], float(oo.get('sourceStart', c.get('sourceStart', 0))), oo.get('len'))
                        nv[k] = oo
                    c['voices'] = nv
    # 4c. word-anchored pulses: {beat, word_id, offset_s} -> scene time (peak = onset + offset_s)
    for name, sg in (spec.get('signals') or {}).items():
        if not isinstance(sg, dict) or sg.get('type') != 'pulse':
            continue
        at = sg.get('at')
        entries = at if isinstance(at, list) and at and all(isinstance(a, dict) for a in at) else [at]
        if not all(isinstance(a, dict) for a in entries):
            continue
        resolved = []
        for a in entries:
            b = index.get(a.get('beat'))
            if b is None:
                raise SequenceError(f"pulse {name}: beat {a.get('beat')} does not exist")
            w = next((x for x in (b.get('words') or []) if x.get('id') == a.get('word_id')), None)
            if w is None or not isinstance(w.get('onset_s'), (int, float)):
                raise SequenceError(f"pulse {name}: word_id {a.get('word_id')} not in beat {b['id']} word table")
            base = (b.get('timing') or {}).get('src', [b['start']])[0]
            resolved.append(round(base + w['onset_s'] + float(a.get('offset_s', 0))
                                  - float(sg.get('attack', 0.08)), 6))
        sg['_at_anchor'] = at
        sg['at'] = resolved[0] if len(resolved) == 1 and not isinstance(at, list) else resolved
    # 5. beat/unit layers: resolve anchors to the compartment's local clock
    layers = []
    for b in beats:
        ns = (b.get('visual') or {}).get('nodes')
        if ns:
            layers.append({'beat': b['id'], 'S': b['start'], 'dur': b['end'] - b['start'],
                           'nodes': resolve_anchors(copy.deepcopy(ns), index, b['start'])})
    for u in spec.get('units', []):
        ns = (u.get('visual') or {}).get('nodes')
        if ns and u.get('start') is not None:
            layers.append({'unit': u['id'], 'S': u['start'], 'dur': u['end'] - u['start'],
                           'nodes': resolve_anchors(copy.deepcopy(ns), index, u['start'])})
    spec['_layers'] = layers
    return spec


def resolve_anchors(v, index, zero):
    """["@B037", 1.2] -> beat start + 1.2 - zero (local seconds of the compartment)."""
    if isinstance(v, list):
        if len(v) == 2 and isinstance(v[0], str) and v[0].startswith(ANCHOR) and (isinstance(v[1], (int, float)) or v[1] == 'beat_end'):
            bid = v[0][1:]
            if bid not in index:
                raise SequenceError(f'anchor {v[0]}: beat does not exist')
            return round((index[bid]['end'] if v[1] == 'beat_end' else index[bid]['start'] + v[1]) - zero, 6)
        return [resolve_anchors(x, index, zero) for x in v]
    if isinstance(v, dict):
        return {k: resolve_anchors(x, index, zero) for k, x in v.items()}
    if isinstance(v, str) and v.startswith(ANCHOR) and v[1:] in index:
        return round(index[v[1:]]['start'] - zero, 6)
    return v


def content_time(seq, F):
    """Film time -> legacy picture source time (None = no legacy picture in this beat)."""
    for e in seq:
        if F < e['S'] + e['dur'] or e is seq[-1]:
            if F < e['S'] and e is not seq[0]:
                continue
            s = e.get('src')
            if not s:
                return None
            return s[0] + min(max(F - e['S'], 0.0), s[1] - s[0])
    return None
