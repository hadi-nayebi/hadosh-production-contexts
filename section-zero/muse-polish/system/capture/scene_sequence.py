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
                 scene.visual.nodes: scene-local anchors can refer only to the scene's beats.
                 unit.visual.nodes: cross-beat nodes in unit-local time (0 = unit start); times written as
                 ["@B037", 1.2] are anchors (beat start + offset) and are resolved here, so they follow the beat.
"""
from math import ceil, floor, isfinite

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


def audit_speech(spec):
    """Validate the audible intervals of all selected takes without changing them."""
    errors = []
    modes = (spec.get('voice_modes') or {}).get('modes', {})
    narration = [c for c in spec.get('audio', []) if c.get('voices') is not None]
    if narration and not modes:
        return ['sequential speech requires voice modes']

    def number(value):
        return type(value) in (float, int) and isfinite(value)

    for mode, cfg in modes.items():
        order = cfg.get('order', list(cfg))
        spans = []
        for c in narration:
            name = f"{c['beat']}/{c['id']}"
            tag = f'{mode} {name}'
            v = next((c['voices'][k] for k in order if c['voices'].get(k)), None)
            if not v:
                errors.append(f'{tag}: no playable voice take')
                continue
            asset = spec.get('assets', {}).get(v['asset'], {})
            src, dur = asset.get('speech_s'), asset.get('dur_s')
            if (not number(dur) or not isinstance(src, list) or len(src) != 2 or not all(map(number, src))
                    or src[0] < 0 or src[1] <= src[0] or src[1] > dur + 1e-6):
                errors.append(f"{tag}: invalid speech_s or dur_s for {v['asset']}")
                continue
            trim = v.get('sourceStart', c.get('sourceStart', 0))
            length = v.get('len', dur - trim if number(trim) else None)
            if (('len' in c and 'len' not in v) or not number(trim) or not number(length)
                    or trim < 0 or length <= 0 or trim + length > dur + 0.0001):
                errors.append(f'{tag}: invalid trim. Check sourceStart and len for this take.')
                continue
            t0, t1 = v['time']
            start = _r6(max(t0, t0 + src[0] - trim))
            end = _r6(min(t1, t0 + src[1] - trim))
            if end <= start:
                errors.append(f'{tag}: no speech remains inside this trim')
                continue
            # File padding can cross a film edge. Actual selected speech cannot.
            if start < 0 or end > spec['duration']:
                errors.append(f'{tag}: speech outside film. Adjust placement, trim or the film boundary.')
            spans.append((start, end, name))
        active = None
        for start, end, name in sorted(spans, key=lambda s: s[0]):
            if active and start < active[0]:
                overlap = min(active[0], end) - start
                errors.append(f'{mode}: {active[1]} and {name} overlap by {overlap:.6f} s. '
                              'Adjust clip placement or trims and recheck every voice mode.')
            if not active or end > active[0]:
                active = end, name
    return errors


def _resolve_pulses(signals, index, voice_onsets):
    """A source-backed pulse runs on the picture clock. A local one follows the beat."""
    for name, signal in signals.items():
        if not signal or signal.get('type') != 'pulse':
            continue
        at = signal.get('at')
        anchors = at if isinstance(at, list) else [at]
        if not anchors or not all(isinstance(a, dict) for a in anchors):
            continue
        values = []
        for ref in anchors:
            beat = index.get(ref.get('beat'))
            if not beat:
                raise SequenceError(f"pulse {name}: beat {ref.get('beat')} does not exist")
            word = next((w for w in beat.get('words', []) if w.get('id') == ref.get('word_id')), None)
            if not word or type(word.get('onset_s')) not in (int, float):
                raise SequenceError(f"pulse {name}: word_id {ref.get('word_id')} not in beat {beat['id']} word table")
            source = beat['timing'].get('src')
            start = source[0] if source else beat['start']
            offset = ref.get('offset_s', 0)
            span = beat['end'] - beat['start']
            limit = min(span, source[1] - source[0]) if source else span
            starts = [word['onset_s']]
            for table in voice_onsets.values():
                onset = table.get(beat['id'], {}).get(ref['word_id'])
                if onset is not None:
                    starts.append(onset)
            # Holding the final frame does not advance a source-backed pulse.
            if (type(offset) not in (int, float) or not isfinite(offset)
                    or not all(0 <= _r6(dt + offset) < _r6(limit) for dt in starts)):
                raise SequenceError(f"pulse {name}: {beat['id']}/{ref['word_id']} peak outside shot. "
                                    "Recheck the word offset or extend the picture.")
            values.append(_r6(start + word['onset_s'] + offset - signal.get('attack', 0.08)))
        signal['_at_anchor'] = at
        signal['at'] = values if isinstance(at, list) else values[0]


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
        if tm.get('reverse'):
            seq[-1]['reverse'] = True
        if tm.get('blend_s'):
            seq[-1]['blend_s'] = tm['blend_s']
        t += d
    total = _r6(t)
    _resolve_pulses(spec.get('signals') or {}, index, spec.get('_voice_onsets', {}))
    # 2. units
    for u in spec.get('units', []):
        bb = u.get('beats') or []
        if len(bb) == 2 and bb[0] in index and bb[1] in index:
            u['start'] = index[bb[0]]['start']
            u['end'] = index[bb[1]]['end']
    scene_beats = _resolve_scenes(spec, beats, index)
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
        if _r6(src_end) > fill['source_limit_s']:
            loop = fill.get('repeat')
            if skip or loop is None or loop is False:
                raise SequenceError(f"score source exhausted before cue at {following['at']} s")
            if not isinstance(loop, dict):
                raise SequenceError(f"unsafe score repeat at {edit['at']}")
            # Match the optional repeat in player.js. The following cue stays fixed.
            first, last = edit['bars'][0], loop.get('through_bar')
            fade, ride = loop.get('xfade_beats'), loop.get('levels', [])

            def number(v):
                return type(v) in (int, float) and isfinite(v)

            if not all(number(v) and int(v) == v for v in (first, last)) or not number(fade):
                raise SequenceError(f"unsafe score repeat at {edit['at']}")
            cross = fade * grid['beat_s'] / 2
            span = (last - first + 1) * grid['bar_s']
            source = grid['downbeat_s'] + (first - 1) * grid['bar_s']
            if (first < 1 or last < first or not isfinite(cross) or cross <= 0 or not isfinite(span)
                    or span <= max(2*cross, horizon+cross)
                    or source < cross or source + span + cross > fill['source_limit_s']
                    or not isinstance(ride, list)
                    or any(not isinstance(key, list) or len(key) != 2 or not all(map(number, key))
                           or key[1] < 0 or key[0] < -cross or key[0] >= span-cross
                           or (k and key[0] <= ride[k-1][0]) for k, key in enumerate(ride))):
                raise SequenceError(f"unsafe score repeat at {edit['at']}")
            limit = max([cross] + [k[0] for k in ride])
            current, k = edit, 0
            while _r6(src_end - k * span) > fill['source_limit_s']:
                k += 1
                at = _r6(edit['at'] + k * span)
                if at + limit >= following['cue']['out_from']:
                    raise SequenceError('score repeat overlaps cue fade')
                current['bars'] = [first, last]
                current = {'at': at, 'bars': [first, first+ceil((following['at']-at)/grid['bar_s'])-1],
                           'xfade_beats': fade}
                edits.insert(i+k, current)
                mus.setdefault('gainKeys', []).extend([_r6(at+dt), gain] for dt, gain in ride)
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
    if 'sfx_approved' in seqd:
        approved = seqd['sfx_approved']
        if not isinstance(approved, list) or not all(isinstance(a, str) and a for a in approved):
            raise SequenceError('sfx_approved must list asset IDs')
        # An inserted unit may use a local ID for the exact same sound file.
        def allowed(aid):
            asset = assets.get(aid, {})
            src, digest = asset.get('src'), asset.get('sha256')
            return aid in approved or (src and digest and any(
                assets.get(k, {}).get('src') == src and assets[k].get('sha256') == digest
                for k in approved))

        for clip in clips:
            if clip.get('voices') is None and not allowed(clip['asset']):
                raise SequenceError(f"{clip['id']}: unlisted sound effect {clip['asset']}. "
                                    "Check voices or sfx_approved.")
    if seqd.get('speech_policy') == 'sequential':
        errors = audit_speech(spec)
        if errors:
            raise SequenceError('\n'.join(errors))
    # 5. Match the player's draw order and the local clock of each layer.
    layers = []
    for kind, rows in (('unit', spec.get('units', [])), ('scene', spec.get('scenes') or []), ('beat', beats)):
        for row in rows:
            visual = row.get('visual') or {}
            if not visual.get('nodes') or 'start' not in row:
                continue
            scope = (row['id'], scene_beats[row['id']]) if kind == 'scene' else None
            nodes = resolve_anchors(visual['nodes'], index, row['start'], scope)
            for node in nodes:
                if node.get('type') == 'space3d' and ('camera' in visual or 'layers' in visual):
                    words = {}
                    if kind == 'beat':
                        table = row.get('words')
                        if table is None:
                            table = ((row.get('audio') or {}).get('words') or {}).get('items') or []
                        words = {w['id']: w.get('onset_s', w.get('t0')) for w in table if w.get('id')}
                    node['_visual'] = {'camera': visual.get('camera'), 'layers': visual.get('layers') or [],
                                       'words': words}
            layers.append({kind: row['id'], 'S': row['start'], 'dur': _r6(row['end'] - row['start']),
                           'nodes': nodes})
    spec['_layers'] = layers
    return spec


def _resolve_scenes(spec, beats, index):
    """Resolve closed scene ranges after expansion and reject overlapping or orphaned beats."""
    scenes = spec.get('scenes')
    if scenes is None:
        return {}
    if not isinstance(scenes, list):
        raise SequenceError('scenes: must be a list')
    units = {u['id']: u.get('beats') for u in spec.get('units', [])}
    order = {b['id']: i for i, b in enumerate(beats)}
    owners, scopes = {}, {}

    def known(pair):
        return (isinstance(pair, list) and len(pair) == 2
                and all(isinstance(bid, str) and bid in index for bid in pair))

    for scene in scenes:
        sid = scene.get('id') if isinstance(scene, dict) else None
        if not isinstance(sid, str) or not sid:
            raise SequenceError('scene: needs a string id')
        if sid in scopes:
            raise SequenceError(f'scene {sid}: id is defined twice')
        span = scene.get('beats')
        if not known(span):
            raise SequenceError(f'scene {sid}: beats must be [first beat id, last beat id] of this film')
        first, last = span
        start, end = order[first], order[last]
        if start > end:
            raise SequenceError(f'scene {sid}: first beat {first} comes after last beat {last}')
        if 'unit' in scene:
            uid = scene['unit']
            parent = units.get(uid)
            if not known(parent):
                raise SequenceError(f'scene {sid}: unit "{uid}" does not exist')
            if start < order[parent[0]] or end > order[parent[1]]:
                raise SequenceError(f'scene {sid}: beats {first}..{last} are outside unit {uid} '
                                    f'({parent[0]}..{parent[1]})')
        scopes[sid] = set()
        for beat in beats[start:end+1]:
            bid = beat['id']
            if bid in owners:
                raise SequenceError(f'scene {sid}: beat {bid} already belongs to scene {owners[bid]}')
            if 'scene_id' in beat and beat['scene_id'] != sid:
                raise SequenceError(f"scene {sid}: beat {bid} says scene_id {beat['scene_id']}")
            owners[bid] = sid
            scopes[sid].add(bid)
        scene.update(start=index[first]['start'], end=index[last]['end'])
    for beat in beats:
        bid = beat['id']
        if 'scene_id' in beat and owners.get(bid) != beat['scene_id']:
            raise SequenceError(f"beat {bid}: scene_id {beat['scene_id']} names no scene that holds it")
        if bid in owners:
            beat['_scene'] = owners[bid]
    return scopes


def resolve_anchors(v, index, zero, scope=None):
    """Resolve numeric and end-relative anchors in the owning layer's local clock."""
    if isinstance(v, list):
        if ((len(v) == 2 or (len(v) == 3 and v[1] == 'beat_end' and type(v[2]) in (int, float) and isfinite(v[2])))
                and isinstance(v[0], str) and v[0].startswith(ANCHOR)
                and (type(v[1]) in (int, float) or v[1] == 'beat_end')):
            bid = v[0][1:]
            if bid not in index:
                raise SequenceError(f'anchor {v[0]}: beat does not exist')
            if scope and bid not in scope[1]:
                raise SequenceError(f'scene {scope[0]} anchor {v[0]}: beat is outside the scene')
            at = index[bid]['end'] if v[1] == 'beat_end' else index[bid]['start'] + v[1]
            return _r6(at + (v[2] if len(v) == 3 else 0) - zero)
        return [resolve_anchors(x, index, zero, scope) for x in v]
    if isinstance(v, dict):
        return {k: resolve_anchors(x, index, zero, scope) for k, x in v.items()}
    if isinstance(v, str) and v.startswith(ANCHOR) and v[1:] in index:
        if scope and v[1:] not in scope[1]:
            raise SequenceError(f'scene {scope[0]} anchor {v}: beat is outside the scene')
        return _r6(index[v[1:]]['start'] - zero)
    return v


def content_time(seq, F):
    """Read picture time using the next stored start as the half-open edge.

    Adding independently rounded starts and lengths can select the previous
    shot at an exact seek. A reversal keeps a forward source interval, walks
    backwards, then holds its first frame when its duration is extended.
    """
    for i, e in enumerate(seq):
        if i + 1 == len(seq) or F < seq[i + 1]['S']:
            src = e.get('src')
            if not src:
                return None
            delta = min(max(F - e['S'], 0.0), src[1] - src[0])
            return src[1] - delta if e.get('reverse') else src[0] + delta
    return None
