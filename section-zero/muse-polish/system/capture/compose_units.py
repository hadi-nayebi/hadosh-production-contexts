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


def _take_onsets(spec, beat, clip, word):
    """Compile asset-specific starts for pulses. Keep the shared word table intact."""
    if 'take_offsets_s' not in word:
        return
    offsets = word.pop('take_offsets_s')
    if not isinstance(offsets, dict):
        raise ValueError(f"{word['id']}: expected offsets by asset")
    voices = clip.get('voices') or {}
    variants = {k: {'asset': v} if isinstance(v, str) else v for k, v in voices.items() if v}
    for asset, dt in offsets.items():
        if not any(v['asset'] == asset for v in variants.values()) or _seconds(dt) < 0:
            raise ValueError(f"{word['id']}: invalid offset for {asset}")
    for mode, config in spec.get('voice_modes', {}).get('modes', {}).items():
        take = next((variants[k] for k in config.get('order', config) if k in variants), None)
        if not take or take['asset'] not in offsets:
            continue
        asset = take['asset']
        a = spec.get('assets', {}).get(asset)
        if not a or not a.get('speech_s'):
            raise ValueError(f"{word['id']}: missing speech bounds for {asset}")
        trim = take.get('sourceStart', clip.get('sourceStart', 0))
        pos = a['speech_s'][0] + offsets[asset]
        stop = min(a['speech_s'][1], trim + take.get('len', a['dur_s'] - trim))
        if not trim <= pos < stop:
            raise ValueError(f"{word['id']}: outside {asset} speech window")
        table = spec.setdefault('_voice_onsets', {}).setdefault(mode, {}).setdefault(beat['id'], {})
        table[word['id']] = _seconds(clip['at'] + offsets[asset])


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


def _anchors(value, clocks, beats, trimmed_words):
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
                if 'word_id' in cue and (ref[1:], cue['word_id']) in trimmed_words:
                    raise ValueError(f"{ref}: {cue['word_id']} outside narration trim")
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


def _unit_boundaries(value, first, last):
    """Bind the current unit boundaries after an edit chooses its first and last beats."""
    if isinstance(value, dict):
        return {k: _unit_boundaries(v, first, last) for k, v in value.items()}
    if isinstance(value, list):
        return [_unit_boundaries(v, first, last) for v in value]
    if value == '@unit_first':
        return '@' + first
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


def _finite(value):
    return type(value) in (float, int) and isfinite(value)


def _check_stage(spec, node, seen):
    """Remove unavailable optional modifiers, then validate the mounted stage."""
    if isinstance(node, list):
        for item in node:
            _check_stage(spec, item, seen)
    elif isinstance(node, dict):
        if isinstance(node.get('add'), list):
            keep = []
            for item in node['add']:
                if isinstance(item, dict):
                    if ((item.get('requires_beat') and item['requires_beat'] not in seen['beats'])
                            or (item.get('requires_scene') and item['requires_scene'] not in seen['scenes'])):
                        continue
                    item.pop('requires_beat', None)
                    item.pop('requires_scene', None)
                keep.append(item)
            node['add'] = keep
        for name, track in (node.get('tracks') or {}).items():
            if (isinstance(track, list) and all(isinstance(x, list) and x and _finite(x[0]) for x in track)
                    and any(b[0] < a[0] for a, b in zip(track, track[1:]))):
                raise ValueError(f"{node.get('id')}: descending {name} times")
        for kind in ('signal', 'asset'):
            name = node.get(kind)
            if isinstance(name, str) and name not in spec.get(kind + 's', {}):
                raise ValueError(f'dangling stage {kind} {name}')
        for item in node.values():
            _check_stage(spec, item, seen)


def _valid_adjustment(prop, value):
    if prop not in ('x', 'y', 'scale', 'angle', 'opacity'):
        return False

    def valid(v):
        return (_finite(v) and (prop != 'opacity' or 0 <= v <= 1)
                and (prop != 'scale' or v > 0))

    if valid(value):
        return True
    if not isinstance(value, list) or not value:
        return False
    previous = -1
    for key in value:
        if (not isinstance(key, list) or len(key) < 2 or not _finite(key[0])
                or key[0] < 0 or key[0] <= previous or not valid(key[1])):
            return False
        previous = key[0]
    return True


def _check_adjustments(spec, arrays):
    """Only unique, mounted targets can accept a beat's local overrides."""
    modified = [beat for beat in arrays['beats'] if beat.get('visual', {}).get('adjust')]
    if not modified:
        return
    targets = {}

    def index(node):
        if not isinstance(node, dict):
            return
        name = node.get('id')
        if name:
            targets[name] = None if name in targets else node
        for child in node.get('children', []):
            index(child)

    index(spec.get('root'))
    for kind in ('units', 'scenes', 'beats'):
        for row in arrays[kind]:
            for node in row.get('visual', {}).get('nodes', []):
                index(node)
    for beat in modified:
        bid = beat['id']
        for name, props in beat['visual']['adjust'].items():
            node = targets.get(name)
            if not node:
                raise ValueError(f'{bid}: unknown or ambiguous stage target {name}')
            for prop, value in props.items():
                if prop == 'asset':
                    if (node.get('type') != 'image' or node.get('frames') is not None
                            or not isinstance(value, str) or value not in spec.get('assets', {})):
                        raise ValueError(f'{bid}: invalid replacement for {name}')
                elif not _valid_adjustment(prop, value):
                    raise ValueError(f'{bid}: invalid local {prop} on {name}')


def _check_markers(spec, beat, clip, trimmed):
    """Keep source transcript onsets, but exclude trimmed words from active pulses and scene keys."""
    if (not clip.get('markers') or not clip.get('voices')
            or spec.get('sequence', {}).get('speech_policy') != 'sequential'):
        return
    vm = spec.get('voice_modes') or {}
    order = vm.get('modes', {}).get(vm.get('default'), {}).get('order', [])
    take = next((clip['voices'][k] for k in order if clip['voices'].get(k)), {})
    if isinstance(take, str):
        take = {'asset': take}
    asset = spec.get('assets', {}).get(take.get('asset'), {})
    if not asset.get('speech_s'):
        raise ValueError(f"{clip['id']}: missing default recording for markers")
    trim = _number(take.get('sourceStart', clip.get('sourceStart', 0)))
    duration = _number(asset.get('dur_s'))
    end = trim + _number(take.get('len', duration - trim))
    previous = -1
    for word in clip['markers']:
        at = _seconds(_number(asset['speech_s'][0]) + _seconds(word.get('offset_s')))
        # Allow half a millisecond for inherited rounded transcript onsets.
        if at < -0.0005 or at >= duration or at < previous:
            raise ValueError(f"{clip['id']}/{word['id']}: invalid marker position in recording")
        if at < trim - 0.0005 or at >= end:
            trimmed.add((beat['id'], word['id']))
        previous = at


def prepare_shots(spec, required_motion):
    """Mount shared camera curves and connect adjacent authored poses in edit order."""
    plan = spec.pop('stage_plan', None)
    if plan is None:
        return []
    if not isinstance(plan, dict) or not isinstance(plan.get('rigs'), dict):
        raise ValueError('missing stage rigs')
    units, rigs = spec['composition']['units'], plan['rigs']

    def rounded(t):
        scaled = _number(t) * 1e10
        base = floor(scaled)
        return (base + (scaled - base >= 0.5)) / 1e10

    def pos(t, name):
        if _number(t) < 0:
            raise ValueError(f'{name}: expected nonnegative seconds')
        return t

    graph, poses = {}, set()
    for name, rig in rigs.items():
        pos(rig.get('origin_s'), name)
        if not pos(rig.get('duration_s'), name) or not rig.get('from') or not rig.get('to'):
            raise ValueError(f'{name}: incomplete rig')
        poses.update((rig['from'], rig['to']))
        if 'route' in rig:
            motion = rig['route']
            if (not pos(motion.get('duration_s'), name)
                    or pos(motion.get('at_s'), name) + motion['duration_s'] > rig['duration_s'] + 1e-8):
                raise ValueError(f'{name}: invalid camera route interval')
            for reverse in ([False, True] if motion.get('reversible') else [False]):
                a, b = (rig['to'], rig['from']) if reverse else (rig['from'], rig['to'])
                graph.setdefault(a, []).append({'rig': name, 'from': a, 'to': b,
                                                'reverse': reverse, 'at_s': motion.get('at_s'),
                                                'duration_s': motion.get('duration_s')})

    for curve in plan.get('curves', []):
        path, keys = curve.get('path'), []
        if (not isinstance(path, list) or not path or any(not isinstance(k, str)
                or k in ('__proto__', 'constructor', 'prototype') for k in path)):
            raise ValueError('invalid camera binding')
        for segment in curve['segments']:
            for t, *rest in segment['keys']:
                at = rounded(pos(segment.get('origin_s'), path) + pos(t, path))
                if keys and keys[-1][0] > at:
                    raise ValueError(f'descending camera keys {path}')
                keys.append([at, *rest])
        if not keys:
            raise ValueError('invalid camera binding')
        target = spec
        for name in path[:-1]:
            if not isinstance(target, dict) or name not in target:
                raise ValueError(f'missing camera binding {path}')
            target = target[name]
        if not isinstance(target, dict) or path[-1] in target:
            raise ValueError(f'two owners for camera curve {path}')
        target[path[-1]] = keys

    def route(a, b):
        # Shortest path by number of motions. Plan order breaks ties.
        if a is None or a == b:
            return []
        queue, seen = [(a, [])], {a}
        for here, path in queue:
            for edge in graph.get(here, []):
                to = edge['to']
                if to == b:
                    return [*path, edge]
                if to not in seen:
                    seen.add(to)
                    queue.append((to, [*path, edge]))
        raise ValueError(f'no camera route from {a} to {b}')

    pose = last = before = None
    pulses, events = plan.get('pulses', {}), {}
    for mount in units:
        source, anchors = mount['source'], {}

        def place(beat, shot, silent):
            nonlocal pose, last, before
            bid, name, timing = beat['id'], shot.get('rig'), beat.get('timing')
            rig = rigs.get(name)
            reverse = shot.get('reverse', False)
            endpoints = (shot.get('from'), shot.get('to'))
            if (not rig or not isinstance(timing, dict) or timing.keys() & {'src', 'reverse', 'blend_s'}
                    or not poses.issuperset(endpoints) or not pos(shot.get('duration_s'), bid)
                    or pos(shot.get('at_s'), bid) + shot['duration_s'] > rig['duration_s'] + 1e-8
                    or (reverse and not silent)
                    or endpoints != ((rig['to'], rig['from']) if reverse else (rig['from'], rig['to']))):
                raise ValueError(f'{bid}: invalid shot or endpoints for {name}')
            travel = rig.get('route')
            if (not silent and shot['from'] != shot['to'] and travel
                    and (shot['at_s'] > travel['at_s'] + 1e-8
                         or shot['at_s'] + shot['duration_s'] < travel['at_s'] + travel['duration_s'] - 1e-8)):
                raise ValueError(f'{bid}: motion cut short. Cover the full camera route.')
            start = rounded(rig['origin_s'] + shot['at_s'])
            end = rounded(start + shot['duration_s'])
            timing['src'] = [start, end]
            if reverse:
                timing['reverse'] = True
            if last is not None and abs(last - (end if reverse else start)) > 1e-7 and plan.get('blend_s'):
                timing['blend_s'] = pos(plan['blend_s'], bid)
            if not reverse:
                anchors.setdefault(name, bid)
            if silent:
                beat['bridge'] = {k: shot[k] for k in ('rig', 'from', 'to')}
            else:
                if shot['from'] != shot['to']:
                    required_motion[bid] = shot['duration_s']
                del beat['visual']['shot']
            pose, last, before = shot['to'], (start if reverse else end), bid
            return beat

        def bridges(next_id, want):
            return [place({'id': f'~bridge-{before}-{next_id}-{i}', 'timing': {}}, edge, True)
                    for i, edge in enumerate(route(pose, want))]

        for scene in source['scenes']:
            if not scene.get('beats'):
                raise ValueError(f'{scene["id"]}: empty scene')
            beats = []
            held_frame = None
            for beat in scene['beats']:
                for name, hit in beat.pop('hits', {}).items():
                    if name not in pulses:
                        raise ValueError(f'{beat["id"]}: unknown pulse {name}')
                    events.setdefault(name, []).append({**hit, 'beat': beat['id']})
                vis = beat.get('visual') or {}
                changes = vis.get('adjust') or {}
                for key, props in list(changes.items()):
                    links = list(plan.get('attachments', {}).get(key, []))
                    links.extend(n.get('id') for n in vis.get('nodes', []) if n.get('relative_to') == key)
                    for other in links:
                        if not other or key == other or other in ('__proto__', 'constructor', 'prototype'):
                            raise ValueError(f"{beat['id']}: invalid attachment {other}")
                        for prop in ('x', 'y', 'opacity'):
                            if prop in props:
                                target = changes.setdefault(other, {})
                                if prop in target:
                                    raise ValueError(f"{beat['id']}: conflicting attachment {other}")
                                target[prop] = props[prop]
                shot = beat.get('visual', {}).get('shot')
                if shot is not None:
                    beats.extend(bridges(beat['id'], shot.get('from')))
                    place(beat, shot, False)
                    step = min(1e-6, shot['duration_s'])
                    held_frame = rounded(last + (step if shot.get('reverse') else -step))
                else:
                    tm = beat.get('timing') or {}
                    if (plan.get('hold_previous') and held_frame is not None and 'hold_s' in tm
                            and 'visual' not in beat and not beat.get('clips')
                            and not set(tm) - {'hold_s', 'pause_after_s'}):
                        tm.update(src=[held_frame, held_frame], dur_s=pos(tm.pop('hold_s'), beat['id']))
                    else:
                        held_frame = None
                beats.append(beat)
            scene['beats'] = beats
        if mount is units[-1] and plan.get('exit'):
            tail = bridges('exit', plan['exit'])
            if tail:
                # The authored unit pause stays on its beat before automatic exit motion.
                _hold(source['scenes'][-1]['beats'][-1], mount.pop('hold_after_s', 0))
                source['scenes'].append({'id': '~exit-' + source['unit']['id'], 'beats': tail})

        def anchor(value):
            if isinstance(value, list):
                if value and isinstance(value[0], str) and value[0].startswith('@motion/'):
                    name = value[0][8:]
                    if name not in rigs:
                        raise ValueError(f'unknown motion {name}')
                    return ['@' + anchors[name], *value[1:]] if name in anchors else 0
                return [anchor(x) for x in value]
            if isinstance(value, dict):
                return {k: anchor(x) for k, x in value.items()}
            return value

        if 'visual' in source['unit']:
            source['unit']['visual'] = anchor(source['unit']['visual'])

    for name, pulse in pulses.items():
        signals = spec.setdefault('signals', {})
        if name in signals or name == '__proto__':
            raise ValueError(f'duplicate pulse {name}')
        signals[name] = {**pulse, 'at': events.get(name, [])}
    return plan.get('resources', [])


def compose(spec):
    """Lower once, removing the composition so prepared scenes can be loaded again."""
    composition = spec['composition']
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

    trimmed_words = set()
    required_motion = {}
    resources = prepare_shots(spec, required_motion)
    del spec['composition']

    def collect(source, owner):
        for key in ('assets', 'cues', 'signals', 'tracks', 'spaces'):
            merge(key, source.get(key))
        for name, nodes in source.get('nodes', {}).items():
            if (owner, name) in slots:
                raise ValueError(f'duplicate slot {owner}/{name}')
            slots[owner, name] = nodes

    stage_ids = set()
    for resource in resources:
        owner = resource.get('id')
        if not owner or owner in stage_ids:
            raise ValueError(f'duplicate or unnamed stage {owner}')
        stage_ids.add(owner)
        collect(resource, owner)

    sources = [entry['source'] for entry in composition['units']]
    for source in sources:
        append('units', source['unit'])
        collect(source, source['unit']['id'])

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
                nodes = beat.get('visual', {}).get('nodes') or []
                for node in nodes:
                    if 'relative_to' not in node:
                        continue
                    matches = [p for p in nodes if p.get('id') == node['relative_to']]
                    if (len(matches) != 1 or 'relative_to' in matches[0]
                            or any('relative_to' in p and p['relative_to'] == node.get('id') for p in nodes)
                            or not all(isinstance(p.get('box'), list) and len(p['box']) == 4
                                       and all(_finite(x) for x in p['box']) for p in [matches[0], node])):
                        raise ValueError(f"{beat['id']}: invalid local box anchor {node['relative_to']}")
                    for i in (0, 1):
                        node['box'][i] += matches[0]['box'][i]
                    del node['relative_to']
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
                    _check_markers(spec, beat, clip, trimmed_words)
                    for word in clip.pop('markers', []):
                        key = (beat['id'], 'word_id', word['id'])
                        if not word['id'] or key in clocks:
                            raise ValueError(f'missing or duplicate word {key}')
                        word['onset_s'] = _seconds(_number(clip.get('at')) + _number(word.pop('offset_s', None)))
                        _take_onsets(spec, beat, clip, word)
                        clocks[key] = word['onset_s']
                        words.append(word)
                if words:
                    beat['words'] = words
                owned = beat.pop('signals', {})
                _check_pulses(beat['id'], owned, clocks, local=True)
                merge('signals', owned)
                _follow(spec, beat, clips)
                # A hold freezes a completed move. It cannot repair a truncated one.
                duration = beat['timing'].get('dur_s')
                if duration is not None and duration + 1e-8 < required_motion.get(beat['id'], 0):
                    raise ValueError(f"{beat['id']}: motion cut short")
            _check_pulses(scene['id'], signals, clocks)
            merge('signals', signals)
            if 'visual' in scene:
                scene['visual'] = _anchors(scene['visual'], clocks, beats, trimmed_words)
            _hold(beats[-1], scene.pop('hold_after_s', 0))
            scene['beats'] = [beats[0]['id'], beats[-1]['id']]
        _hold(arrays['beats'][-1], entry.get('hold_after_s', 0))
        unit['beats'] = [scenes[0]['beats'][0], scenes[-1]['beats'][1]]
        if 'visual' in unit:
            unit['visual'] = _unit_boundaries(unit['visual'], *unit['beats'])
    for key, rows in arrays.items():
        spec[key] = rows + spec.get(key, [])
    _mount(spec.get('root'), slots, seen['units'], set())
    _check_stage(spec, spec.get('root'), seen)
    _check_adjustments(spec, arrays)
    if trimmed_words:
        for name, signal in spec.get('signals', {}).items():
            if signal.get('type') != 'pulse':
                continue
            at = signal.get('at')
            for ref in (at if isinstance(at, list) else [at]):
                if isinstance(ref, dict) and (ref.get('beat'), ref.get('word_id')) in trimmed_words:
                    raise ValueError(f"pulse {name}: {ref['word_id']} outside narration trim")
    if slots:
        raise ValueError(f'unused slots: {sorted(slots)}')
    return spec
