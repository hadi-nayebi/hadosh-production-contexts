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
from math import floor, isfinite

ANCHOR = '@'


class SequenceError(Exception):
    pass


def _r6(t):
    """Match the player's Math.round(t * 1e6), including negative half ties."""
    scaled = t * 1e6
    base = floor(scaled)
    return (base + (scaled - base >= 0.5)) / 1e6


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
        if 'dur_s' in tm:  # A duration override keeps src as the picture clock, as in player.js.
            d = float(tm['dur_s'])
        elif 'src' in tm:
            d = float(tm['src'][1]) - float(tm['src'][0])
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
        pause = tm.get('pause_after_s', 0)
        if type(pause) not in (float, int) or not isfinite(pause) or pause < 0:
            raise SequenceError(f'beat {b["id"]}: invalid pause')
        if d <= 0 or not isfinite(d + pause) or not isfinite(t + d + pause):
            raise SequenceError(f'beat {b["id"]}: invalid duration')
        d += pause
        b['start'] = _r6(t)
        b['end'] = _r6(t + d)
        index[b['id']] = b
        seq.append({'id': b['id'], 'S': b['start'], 'dur': _r6(d), 'src': tm.get('src')})
        t += d
    total = _r6(t)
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
        c['_at'] = _r6(at)

        def place(aid, ss, ln):
            t0 = S + at - ((_onset(assets, aid) - ss) if nar else 0.0)
            L = float(ln) if ln is not None else _meta(assets, aid)['dur_s'] - ss
            return [_r6(t0), _r6(t0 + L)]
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
        if len(a) != 2 or a[0] not in index or type(a[1]) not in (int, float):
            raise SequenceError(f'unknown timeline anchor {a!r}')
        return _r6(index[a[0]]['start'] + a[1])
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
    # Keep optional grid fills and their automation together as the edit changes.
    edits = mus.get('edits', [])
    for i, edit in enumerate(edits):
        fill = edit.get('fill')
        if not fill:
            continue
        if not i or i + 1 >= len(edits) or not edits[i+1].get('cue'):
            raise SequenceError('score fill needs an outgoing track and a following cue')
        grid, following = mus['grid'], edits[i+1]
        levels = fill.get('levels', [])
        horizon = max(0, edit.get('xfade_beats', 1)*grid['beat_s']/2, *(k[0] for k in levels))
        skip = edit['at'] + horizon >= following['cue']['out_from']
        start = edits[i-1] if skip else edit
        src_end = grid['downbeat_s'] + (start['bars'][0]-1)*grid['bar_s'] + following['at'] - start['at']
        if src_end > fill['source_limit_s']:
            raise SequenceError(f"score source exhausted before cue at {following['at']} s")
        if skip:
            del edits[i]
        else:
            keys = mus.setdefault('gainKeys', [])
            keys.extend([_r6(edit['at'] + dt), gain] for dt, gain in levels)
            keys.sort(key=lambda k: k[0])
            del edit['fill']
    fo = mus.get('fadeOut') or {}
    if isinstance(fo.get('at'), list):
        fo['at'] = _anchor_s(fo['at'])
    for a in (mus.get('plan') or {}).get('anchors', []):
        if isinstance(a.get('at'), list):
            a['_at_s'] = _r6(index[a['at'][0]]['start'] + float(a['at'][1]))
    pu = (spec.get('integration') or {}).get('playUntil')
    if isinstance(pu, list) and pu and pu[0] in index:
        spec['integration']['_playUntil_s'] = _anchor_s(pu)
    elif isinstance(pu, str) and pu in index:
        spec['integration']['_playUntil_s'] = index[pu]['end']
    # 5. beat/unit layers: resolve anchors to the compartment's local clock
    layers = []
    for b in beats:
        ns = (b.get('visual') or {}).get('nodes')
        if ns:
            layers.append({'beat': b['id'], 'S': b['start'], 'dur': _r6(b['end'] - b['start']),
                           'nodes': resolve_anchors(copy.deepcopy(ns), index, b['start'])})
    for u in spec.get('units', []):
        ns = (u.get('visual') or {}).get('nodes')
        if ns and u.get('start') is not None:
            layers.append({'unit': u['id'], 'S': u['start'], 'dur': _r6(u['end'] - u['start']),
                           'nodes': resolve_anchors(copy.deepcopy(ns), index, u['start'])})
    spec['_layers'] = layers
    return spec


def resolve_anchors(v, index, zero):
    """["@B037", 1.2] -> beat start + 1.2 - zero (local seconds of the compartment)."""
    if isinstance(v, list):
        if ((len(v) == 2 or (len(v) == 3 and v[1] == 'beat_end')) and isinstance(v[0], str) and v[0].startswith(ANCHOR)
                and (isinstance(v[1], (int, float)) or v[1] == 'beat_end')):
            bid = v[0][1:]
            if bid not in index:
                raise SequenceError(f'anchor {v[0]}: beat does not exist')
            at = index[bid]['end'] if v[1] == 'beat_end' else index[bid]['start'] + v[1]
            return _r6(at + (v[2] if len(v) == 3 else 0) - zero)
        return [resolve_anchors(x, index, zero) for x in v]
    if isinstance(v, dict):
        return {k: resolve_anchors(x, index, zero) for k, x in v.items()}
    if isinstance(v, str) and v.startswith(ANCHOR) and v[1:] in index:
        return _r6(index[v[1:]]['start'] - zero)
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
