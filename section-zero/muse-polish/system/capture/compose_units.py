"""Assemble composition v1 after includes, before scene_sequence resolves film time.

Keep this lowering in sync with compiler/v2/player.js. Both paths produce the
ordinary units, scenes, beats and audio arrays, including any unconverted tail.
"""
from math import floor, isfinite


def _number(x):
    if type(x) not in (int, float) or not isfinite(x):
        raise ValueError(f'composition: expected seconds, got {x!r}')
    return x


def _seconds(x):
    scaled = _number(x) * 1e9
    base = floor(scaled)
    return (base + (scaled - base >= 0.5)) / 1e9


def _hold(beat, seconds):
    if _number(seconds) < 0:
        raise ValueError(f'{beat["id"]}: negative hold')
    if seconds:
        timing = beat['timing']
        timing['pause_after_s'] = _seconds(timing.get('pause_after_s', 0) + seconds)


def _follow(spec, beat, clips):
    timing = beat.get('timing')
    bid = beat['id']
    if not isinstance(timing, dict):
        raise ValueError(f'{bid}: missing timing')
    methods = timing.keys() & {'dur_s', 'hold_s', 'lead_s', 'follow'}
    if len(methods) > 1 or (not methods and 'src' not in timing):
        raise ValueError(f'{bid}: expected one duration source')
    if 'src' in timing:
        src = timing['src']
        if not isinstance(src, list) or len(src) != 2:
            raise ValueError(f'{bid}: expected two source times')
        start, end = map(_number, src)
        if (start < 0 or end < start or (end == start and not methods)
                or methods & {'hold_s', 'lead_s'}):
            raise ValueError(f'{bid}: invalid source range or conflicting duration')
    for k in methods & {'dur_s', 'hold_s'}:
        if _number(timing[k]) <= 0:
            raise ValueError(f'{bid}: nonpositive {k}')
    if 'lead_s' in timing and _number(timing['lead_s']) < 0:
        raise ValueError(f'{bid}: negative lead')
    if _number(timing.get('pause_after_s', 0)) < 0:
        raise ValueError(f'{bid}: negative pause')
    if 'follow' not in timing:
        return
    follow = timing.pop('follow')
    if not isinstance(follow, dict) or not follow.get('clip_id'):
        raise ValueError(f'{bid}: missing timing clip')
    clip = clips.get(follow['clip_id'])
    if clip is None:
        raise ValueError(f'{beat["id"]}: unknown timing clip {follow["clip_id"]}')
    take = clip
    if clip.get('voices') is not None:
        modes = spec['voice_modes']
        order = modes['modes'][modes['default']]['order']
        take = next((clip['voices'][k] for k in order if clip['voices'].get(k)), None)
        if not take:
            raise ValueError(f'{beat["id"]}: no default take for {clip["id"]}')
        if isinstance(take, str):
            take = {'asset': take}
    asset = spec.get('assets', {}).get(take['asset'])
    if not asset or not asset.get('speech_s'):
        raise ValueError(f'{clip["id"]}: missing speech bounds in {take["asset"]}')
    start, end = map(_number, asset['speech_s'])
    file_duration = _number(asset['dur_s'])
    trim = take.get('sourceStart')
    if trim is None:
        trim = clip.get('sourceStart')
    trim = 0 if trim is None else _number(trim)
    length = take.get('len')
    length = file_duration - trim if length is None else _number(length)
    if trim < 0 or length <= 0 or trim + length > file_duration + 0.0001:
        raise ValueError(f'{clip["id"]}: invalid trim for {take["asset"]}')
    duration = _seconds(_number(clip.get('at')) + min(end, trim + length) - start
                        + _number(follow.get('tail_s')))
    if duration <= 0:
        raise ValueError(f'{beat["id"]}: nonpositive audio-derived duration')
    src = timing.get('src')
    if not src or src[0] == src[1] or abs(duration - (src[1] - src[0])) > 1e-8:
        timing['dur_s'] = duration
    else:
        timing.pop('dur_s', None)


def _check_pulses(owner, signals, clocks, local=False):
    for name, signal in signals.items():
        if signal.get('type') != 'pulse':
            continue
        at = signal.get('at')
        for ref in (at if isinstance(at, list) else [at]):
            if not isinstance(ref, dict):
                continue
            if ((local and ref.get('beat') != owner)
                    or (ref.get('beat'), 'word_id', ref.get('word_id')) not in clocks):
                raise ValueError(f'{owner}: unknown word anchor for {name}: {ref}')
            _number(ref.get('offset_s', 0))


def _anchors(value, clocks, beats):
    """Expand scene boundaries and beat joins before resolving local cue times."""
    first, last = '@' + beats[0]['id'], '@' + beats[-1]['id']
    aliases = {'@scene_first': first, '@scene_last': last,
               '@scene_start': [first, 0], '@scene_end': [last, 'beat_end']}

    def bind(v):
        if isinstance(v, str):
            return aliases.get(v, v)
        if isinstance(v, list):
            if (len(v) == 2 and isinstance(v[0], str) and v[0].startswith('@')
                    and isinstance(v[1], dict)):
                ref, cue = bind(v[0]), v[1]
                if not isinstance(ref, str):
                    raise ValueError(f'{v[0]} cannot be used with a word or clip anchor')
                keys = [k for k in ('word_id', 'clip_id') if k in cue]
                at = clocks.get((ref[1:], keys[0], cue[keys[0]])) if len(keys) == 1 else None
                if at is None:
                    raise ValueError(f'{ref}: unknown scene anchor {cue}')
                offset = cue.get('offset_s')
                return [ref, _seconds(at + (0 if offset is None else _number(offset)))]
            return [bind(x) for x in v]
        if isinstance(v, dict) and '$joins' in v:
            rows, initial = v['$joins'], v.get('initial', [])
            if not isinstance(rows, list) or not rows or not isinstance(initial, list):
                raise ValueError('expected join keys and an optional initial key list')
            previous = None
            for row in rows:
                if not isinstance(row, list) or len(row) < 2:
                    raise ValueError('expected [join offset, value]')
                offset = _number(row[0])
                if previous is not None and offset < previous:
                    raise ValueError('join offsets must be in order')
                previous = offset
            return bind(initial) + [[['@' + b['id'], row[0]], *row[1:]]
                                    for b in beats[1:] for row in rows]
        if isinstance(v, dict):
            return {k: bind(x) for k, x in v.items()}
        return v

    return bind(value)


def _unit_end(value, last):
    """Bind the end of the current unit after the edit has chosen its last beat."""
    if isinstance(value, dict):
        return {k: _unit_end(v, last) for k, v in value.items()}
    if isinstance(value, list):
        return [_unit_end(v, last) for v in value]
    if value == '@unit_last':
        return '@' + last
    return ['@' + last, 'beat_end'] if value == '@unit_end' else value


def _mount(node, slots, units, mounted):
    if not isinstance(node, dict) or 'children' not in node:
        return
    children = []
    for child in node['children']:
        if isinstance(child, dict) and '$slot' in child:
            pair = child['$slot']
            if not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(k, str) and k for k in pair):
                raise ValueError(f'invalid slot {pair}')
            key = tuple(pair)
            if key in mounted:
                raise ValueError(f'repeated slot {key}')
            mounted.add(key)
            if child.get('optional') is True and key[0] not in units:
                continue
            if not isinstance(slots.get(key), list):
                raise ValueError(f'unknown or repeated slot {key}')
            children.extend(slots.pop(key))
        else:
            _mount(child, slots, units, mounted)
            children.append(child)
    node['children'] = children


def _active_modifiers(node, seen):
    """A shared picture may outlive the beat or scene authoring its pulse."""
    if isinstance(node, list):
        for item in node:
            _active_modifiers(item, seen)
    elif isinstance(node, dict):
        if isinstance(node.get('add'), list):
            keep = []
            for item in node['add']:
                if isinstance(item, dict):
                    if (('requires_beat' in item and item['requires_beat'] not in seen['beats'])
                            or ('requires_scene' in item and item['requires_scene'] not in seen['scenes'])):
                        continue
                    item.pop('requires_beat', None)
                    item.pop('requires_scene', None)
                keep.append(item)
            node['add'] = keep
        for item in node.values():
            _active_modifiers(item, seen)


def compose(spec):
    """Lower once, removing the composition so prepared scenes can be loaded again."""
    composition = spec.pop('composition')
    if (not isinstance(composition, dict) or isinstance(composition.get('version'), bool)
            or composition.get('version') != 1 or not isinstance(composition.get('units'), list)):
        raise ValueError('unsupported composition')
    arrays = {k: [] for k in ('units', 'scenes', 'beats', 'audio')}
    seen = {k: {x['id'] for x in spec.get(k, [])} for k in arrays}
    slots = {}

    def append(key, row):
        uid = row['id']
        if not uid or uid in seen[key]:
            raise ValueError(f'{key}: missing or duplicate ID {uid}')
        seen[key].add(uid)
        arrays[key].append(row)

    def merge(key, entries):
        if not entries:
            return
        target = spec.setdefault(key, {})
        overlap = entries.keys() & (target.keys() | {'__proto__'})
        if overlap:
            raise ValueError(f'{key}: duplicate or invalid key {sorted(overlap)}')
        target.update(entries)

    sources = [entry['source'] for entry in composition['units']]
    for source in sources:
        for key in ('assets', 'cues', 'signals', 'tracks', 'spaces'):
            merge(key, source.get(key))
        unit = source['unit']
        append('units', unit)
        for name, nodes in source.get('nodes', {}).items():
            slots[unit['id'], name] = nodes

    for entry, source in zip(composition['units'], sources):
        unit, scenes = source['unit'], source['scenes']
        if not scenes:
            raise ValueError(f'{unit["id"]}: empty unit')
        for scene in scenes:
            append('scenes', scene)
            scene['unit'] = unit['id']
            signals = scene.pop('signals', {})
            beats = scene['beats']
            if not beats:
                raise ValueError(f'{scene["id"]}: empty scene')
            clocks = {}
            for beat in beats:
                append('beats', beat)
                beat.update(unit=unit['id'], scene_id=scene['id'])
                clips, words = {}, []
                for clip in beat.pop('clips', []):
                    append('audio', clip)
                    clip['beat'] = beat['id']
                    clips[clip['id']] = clip
                    if 'len' in clip:
                        for take in (clip.get('voices') or {}).values():
                            if take and (not isinstance(take, dict) or 'len' not in take):
                                raise ValueError(f"{clip['id']}: trimmed voice needs a length per take")
                    if 'at' in clip:
                        clocks[beat['id'], 'clip_id', clip['id']] = _number(clip['at'])
                    for word in clip.pop('markers', []):
                        key = (beat['id'], 'word_id', word['id'])
                        if not word['id'] or key in clocks:
                            raise ValueError(f'missing or duplicate word {key}')
                        word['onset_s'] = _seconds(_number(clip.get('at')) + _number(word.pop('offset_s', None)))
                        clocks[key] = word['onset_s']
                        words.append(word)
                if words:
                    beat['words'] = words
                owned = beat.pop('signals', {})
                _check_pulses(beat['id'], owned, clocks, local=True)
                merge('signals', owned)
                _follow(spec, beat, clips)
            _check_pulses(scene['id'], signals, clocks)
            merge('signals', signals)
            if 'visual' in scene:
                scene['visual'] = _anchors(scene['visual'], clocks, beats)
            _hold(beats[-1], scene.pop('hold_after_s', 0))
            scene['beats'] = [beats[0]['id'], beats[-1]['id']]
        _hold(arrays['beats'][-1], entry.get('hold_after_s', 0))
        unit['beats'] = [scenes[0]['beats'][0], scenes[-1]['beats'][1]]
        if 'visual' in unit:
            unit['visual'] = _unit_end(unit['visual'], unit['beats'][1])
    for key, rows in arrays.items():
        spec[key] = rows + spec.get(key, [])
    _mount(spec.get('root'), slots, seen['units'], set())
    _active_modifiers(spec.get('root'), seen)
    if slots:
        raise ValueError(f'unused slots: {sorted(slots)}')
    return spec
