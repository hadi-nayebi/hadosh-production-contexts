#!/usr/bin/env python3
"""Beat-compartment validator (generic; plans/context/JSON_COMPARTMENTS.md, red-team classes 1-32).

Runs on the RAW files (root + fragments) plus the resolved film. The wrong states are mostly
unwritable by schema; this module ERRORs on every one that can still be typed:

  stored film time     beat/unit/clip/variant/music start|end|time|at_s|duration_s below root (2,3,5,25,30)
  one onset            variants carry no time; resolved speech onset identical in every mode (3)
  overlap              narration speech spans, per voice mode, never overlap; speech inside its beat (1)
  beat start / end cut a narration clip never starts before its NAMED beat (the clip names its beat;
                       assigning it to the beat containing its start hid 8 early clips, AUDIO-BASE-100
                       row 24842/33258); speech past the clip window is an ERROR, a silent tail past
                       the window is a WARN (speech_s = audible span, tools/audio_meta.py)
  anchors              every ["Bxxx", off] / "@Bxxx" / music anchor names an existing beat (5,7,9,20)
  layers               beat/unit visual.nodes: windows inside the compartment, explicit end,
                       no offset/time_shift wrapper (7,20,21); word_id events exist in the word table (26,29)
  pulses               at = {beat, word_id, offset_s} resolves in the beat word table (planted typo
                       ERRORs); a pulse for a beat WITH a word table storing absolute seconds or a
                       say-* cue ERRORs; legacy pulses on beats without a word table are INFO-counted;
                       a beat-level pulse word_index outside the beat's words ERRORs (15)
  locked line          beat line_id, when present, is the beat's own id (23: wrong/missing locked
                       line ERRORs); root runtime_s/total_s is stored derived time (24: ERROR);
                       standalone unit-*.json compartment sets get the same beat contract
  identity             duplicate beat ids, fragment included twice, unit order/ranges tile the film (9,10,11)
  assets               referenced ids + files exist; dur_s/speech_s/sha256 match the file (4,12,30)
  silent / sfx         hold_s > 0 and no voice; voice beat has a take; sfx only from the approved list (13,14)
  pauses               pause_after_s >= 0; declared unit pause bounds honoured (27)
  variants             fork/rejoin/default/state contract, each option valid (8,31) [when present]:
                       option beats are compartments (timing form, hold_s > 0), every option's
                       end_state lands in the variant rejoin_state;
                       scope "unit": fork/rejoin are the unit's first/last beats, inline = the
                       whole unit, each other option a full unit container (src on every
                       beat/layer, beat-local audio/captions, no stored seconds)
  root cache           duration == derived total; playUntil is a beat id (2,16)
  manifest             hash over unit compartments + root decisions (32): manifest_hash()

The legacy picture tree (root/cues/tracks/cameras/warps/signals/grade/spaces) is a SOURCE composition
on its own timecode, reached per beat via timing.src; its internal times are source time, never film
time, and are reported as INFO (counted), not errors. New picture goes in beat/unit visual.nodes.

check(root_path) -> (errors, warnings, info). CLI: validate_compartments.py ROOT [--manifest]
"""
import hashlib, json, os, sys, wave

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'system', 'capture'))


def _refs(v, out):
    if isinstance(v, list):
        for e in v:
            _refs(e, out)
    elif isinstance(v, dict):
        if '$include' in v:
            r = v['$include']
            out.extend(r if isinstance(r, list) else [r])
        for k, x in v.items():
            if k != '$include':
                _refs(x, out)
    return out


def manifest_hash(root_path):
    """Class 32: live is a manifest of unit compartments + root decisions. Any pause/default/anchor
    change changes the hash, so it cannot pass as the same film."""
    import scene_include
    base = os.path.dirname(os.path.abspath(root_path))
    root = json.load(open(root_path))
    parts = []
    for f in scene_include.fragment_files(root_path):
        rel = os.path.relpath(f, base)
        parts.append([rel, hashlib.sha256(open(f, 'rb').read()).hexdigest()])
    dec = {'units': [u.get('id') or u.get('$include') for u in root.get('units', [])],
           'playUntil': (root.get('integration') or {}).get('playUntil'),
           'music_plan': (root.get('music') or {}).get('plan'),
           'voice_modes': root.get('voice_modes'),
           'sequence': root.get('sequence')}
    return hashlib.sha256(json.dumps([parts, dec], sort_keys=True).encode()).hexdigest()


_sha_cache = {}


def _beat_contract_errors(b, where):
    """One beat compartment's own contract: timing form (exactly one of src/hold_s/lead_s,
    hold_s > 0, no negative lead/tail/pause, no unknown timing keys), locked line_id (23),
    pulse word_index/word_id resolves (15/26). Shared by film beats, variant option beats
    (8), and standalone unit-*.json compartment sets not yet in the film."""
    E = []
    tm = b.get('timing')
    if not tm:
        return [f'{where}: no timing']
    kinds = [k for k in ('src', 'hold_s', 'lead_s') if k in tm]
    if len(kinds) != 1:
        E.append(f'{where}: timing must have exactly one of src/hold_s/lead_s, has {kinds}')
    if 'hold_s' in tm and not tm['hold_s'] > 0:
        E.append(f'{where}: hold_s must be > 0')
    if 'src' in tm and not tm['src'][1] > tm['src'][0]:
        E.append(f'{where}: timing.src out <= in')
    for k in ('lead_s', 'tail_s', 'pause_after_s'):
        if tm.get(k, 0) < 0:
            E.append(f'{where}: timing.{k} negative')
    for k in tm:
        if k not in ('src', 'hold_s', 'lead_s', 'tail_s', 'pause_after_s', 'dur_s'):
            E.append(f'{where}: timing.{k} is not in the schema')
    if 'dur_s' in tm and ('src' not in tm or not tm['dur_s'] > 0):
        E.append(f'{where}: timing.dur_s only with src, and > 0 (overlap: next beat starts early)')
    # class 23: line_id points into TRANSCRIPT_LOCKED; the locked line for a beat is its own id
    if 'line_id' in b and b['line_id'] != b.get('id'):
        E.append(f'{where}: line_id {b["line_id"]!r} is not this beat\'s locked line '
                 f'(expected {b.get("id")!r}; wording drift / wrong locked line)')
    # class 15: a beat-level pulse word_index must name a word of this beat (word_id, class 26,
    # is the stable form; a bare index that falls off the line is never valid)
    for p in b.get('pulses') or []:
        if not isinstance(p, dict):
            E.append(f'{where}: pulse {p!r} is not an object'); continue
        words = b.get('words') or []
        n_words = len(words) or len(((b.get('written') or {}).get('narration') or '').split())
        if 'word_index' in p:
            wi = p['word_index']
            if not isinstance(wi, int) or isinstance(wi, bool) or not 0 <= wi < n_words:
                E.append(f'{where}: pulse word_index {wi!r} out of range (beat has {n_words} words)')
        if 'word_id' in p and words and p['word_id'] not in {w.get('id') for w in words}:
            E.append(f'{where}: pulse word_id {p["word_id"]} not in the beat word table')
    return E


def check(root_path):
    import scene_include
    E, W = [], []
    base = os.path.dirname(os.path.abspath(root_path))
    root = json.load(open(root_path))
    if not root.get('sequence'):
        return ['root: no "sequence" (not a beat-compartment film)'], W, {}
    frag_files = scene_include.fragment_files(root_path)
    frags = {os.path.abspath(str(f)): json.load(open(f)) for f in frag_files}
    # class 11: same fragment+pointer included twice (assets object-merge includes are per-pointer)
    refs = _refs(root, [])
    for r in set(refs):
        if refs.count(r) > 1:
            E.append(f'include {r}: included {refs.count(r)} times')
    # ---- raw beats / clips / units -----------------------------------------------------
    beats, clips, assets = [], [], {}
    for f, d in frags.items():
        if f == os.path.abspath(root_path):
            continue
        beats += [b for b in d.get('beats', []) if isinstance(b, dict) and 'id' in b]
        for run in (d.get('audio_runs') or {}).values():
            clips += [c for c in run if isinstance(c, dict) and 'id' in c]
        for aid, a in (d.get('assets') or {}).items():
            if aid in assets and assets[aid] != a:
                E.append(f'asset {aid}: defined differently in two fragments')
            assets[aid] = a
    for aid, a in (root.get('assets') or {}).items():
        if isinstance(a, dict) and 'src' in a:
            assets.setdefault(aid, a)
    ids = []
    for e in root.get('beats', []):
        if isinstance(e, dict) and '$include' in e:
            f = os.path.abspath(os.path.join(base, e['$include'].split('#')[0]))
            ids += [b['id'] for b in frags.get(f, {}).get('beats', []) if isinstance(b, dict) and 'id' in b]
    if len(ids) != len(beats):
        ids = [b['id'] for b in beats]
    for i in set(ids):
        if ids.count(i) > 1:
            E.append(f'beat {i}: defined {ids.count(i)} times')
    bid = {b['id']: b for b in beats}
    approved_sfx = set((root.get('sequence') or {}).get('sfx_approved') or [])
    for b in beats:
        for k in ('start', 'end', 'duration_s', 'length_s', 'dur', 'time'):
            if k in b:
                E.append(f'beat {b["id"]}: stores "{k}" (film time/duration is derived, never stored)')
        E += _beat_contract_errors(b, f'beat {b["id"]}')
    # Standalone unit compartment sets (section-zero/unit-*.json) not yet included in the film:
    # their beats enter the film as compartments, so the same beat contract applies now --
    # a wrong line_id / pulse word_index there must not wait for integration to surface.
    import glob as _glob
    for f in sorted(_glob.glob(os.path.join(base, 'section-zero', 'unit-*.json'))):
        if os.path.abspath(f) in frags:
            continue
        try:
            d = json.load(open(f))
        except Exception as ex:
            E.append(f'{os.path.relpath(f, base)}: unreadable ({ex})'); continue
        for b in d.get('beats', []) or []:
            if isinstance(b, dict) and 'id' in b:
                E += _beat_contract_errors(
                    b, f'{os.path.relpath(f, base)} beat {b["id"]}')
    unit_of = {}
    for b in beats:
        unit_of[b['id']] = b.get('unit')
    units_raw = []
    for u in root.get('units', []):
        if '$include' in u:
            f = os.path.join(base, u['$include'].split('#')[0])
            units_raw += frags.get(os.path.abspath(f), {}).get('units', [])
        else:
            units_raw.append(u)
    for u in units_raw:
        for k in ('start', 'end'):
            if k in u:
                E.append(f'unit {u.get("id")}: stores "{k}" (derived)')
    # unit ranges tile the beat order, in root order (9,10)
    covered = []
    for u in units_raw:
        bb = u.get('beats') or []
        if len(bb) != 2:
            E.append(f'unit {u.get("id")}: beats must be [first, last]'); continue
        if bb[0] not in bid or bb[1] not in bid:
            E.append(f'unit {u["id"]}: beat range {bb} not found'); continue
        i0, i1 = ids.index(bb[0]), ids.index(bb[1])
        if i1 < i0:
            E.append(f'unit {u["id"]}: range {bb} runs backwards'); continue
        covered += ids[i0:i1 + 1]
        for x in ids[i0:i1 + 1]:
            if bid[x].get('unit') != u['id']:
                E.append(f'beat {x}: unit field {bid[x].get("unit")} but lies in unit {u["id"]} range')
    if covered != ids:
        E.append(f'units do not tile the film in order: covered {len(covered)} of {len(ids)} beats'
                 + ('' if len(covered) == len(ids) else ' (missing/duplicate beats)'))
    src_complete = {u['id'] for u in units_raw if u.get('src_complete')}
    for b in beats:                      # North Star: every compartment points at its decision
        if not b.get('src'):
            msg = f'beat {b["id"]}: no src (decision link: transcript line / PDF panel / context row)'
            (E if b.get('unit') in src_complete else W).append(msg)
    # clips raw
    for c in clips:
        nar = c.get('voices') is not None
        if 'time' in c or 'start' in c or 'end' in c:
            E.append(f'clip {c.get("id")}: stores film time (beat + at only)')
        if c.get('rate', 1) != 1 or c.get('playbackRate', 1) != 1:
            E.append(f'clip {c.get("id")}: rate != 1 (takes are never stretched)')
        b = bid.get(c.get('beat'))
        if b is None:
            E.append(f'clip {c.get("id")}: beat {c.get("beat")} does not exist'); continue
        tm = b.get('timing') or {}
        if nar and 'lead_s' in tm and 'at' in c:
            E.append(f'clip {c["id"]}: stores at, but beat {b["id"]} derives it from lead_s')
        if nar and 'hold_s' in tm:
            E.append(f'clip {c["id"]}: narration in silent beat {b["id"]}')
        if not nar and c.get('asset') not in approved_sfx:
            E.append(f'clip {c["id"]}: sfx asset {c.get("asset")} not in sequence.sfx_approved')
        if c.get('asset') not in assets:
            E.append(f'clip {c["id"]}: asset {c.get("asset")} missing')
        for k, v in (c.get('voices') or {}).items():
            if not v:
                continue
            o = {'asset': v} if isinstance(v, str) else v
            for kk in ('time', 'start', 'end'):
                if kk in o:
                    E.append(f'clip {c["id"]} voices.{k}: stores "{kk}" (one onset for all modes; asset id only)')
            if o.get('asset') not in assets:
                E.append(f'clip {c["id"]} voices.{k}: asset {o.get("asset")} missing')
    for b in beats:
        tm = b.get('timing') or {}
        if 'lead_s' in tm and not any(c.get('beat') == b['id'] and c.get('voices') is not None for c in clips):
            E.append(f'beat {b["id"]}: lead/tail timing but no narration clip')
    # music raw (5,28)
    mus = root.get('music') or {}
    for i, e in enumerate(mus.get('edits', [])):
        at = e.get('at')
        if not (isinstance(at, list) and len(at) == 2 and isinstance(at[0], str)):
            E.append(f'music.edits[{i}].at {at!r}: must be a beat anchor ["Bxxx", offset], never seconds')
        elif at[0] not in bid:
            E.append(f'music.edits[{i}].at: beat {at[0]} does not exist')
        cue = e.get('cue') or {}
        if isinstance(cue.get('out_from'), (int, float)):
            E.append(f'music.edits[{i}].cue.out_from: film seconds (anchor to a beat)')
        elif isinstance(cue.get('out_from'), list) and cue['out_from'][0] not in bid:
            E.append(f'music.edits[{i}].cue.out_from: beat {cue["out_from"][0]} does not exist')
    for t, _g in mus.get('gainKeys') or []:
        if isinstance(t, (int, float)):
            E.append('music.gainKeys: film seconds (anchor each key to a beat)'); break
        if isinstance(t, list) and t[0] not in bid:
            E.append(f'music.gainKeys: beat {t[0]} does not exist'); break
    for a in (mus.get('plan') or {}).get('anchors', []):
        if 'at_s' in a:
            E.append(f'music anchor bar {a.get("bar")}: at_s is film seconds (anchor to a beat)')
        if 'beat' in a and a['beat'] not in bid:
            E.append(f'music anchor: beat {a["beat"]} does not exist')
        if isinstance(a.get('at'), list) and a['at'][0] not in bid:
            E.append(f'music anchor: beat {a["at"][0]} does not exist')
        if 'beat' not in a and 'at' not in a:
            E.append(f'music anchor bar {a.get("bar")}: no beat/phase anchor')
    if (mus.get('generated') or {}).get('end_s') is not None:
        E.append('music.generated.end_s: stored derived time')
    if (root.get('audio_layer') or {}).get('start') is not None:
        E.append('audio_layer.start: stored film time (derived from the beats)')
    pu = (root.get('integration') or {}).get('playUntil')
    if pu is not None and not ((isinstance(pu, str) and pu in bid) or
                               (isinstance(pu, list) and len(pu) == 2 and pu[0] in bid
                                and isinstance(pu[1], (int, float)) and pu[1] >= 0)):
        E.append(f'integration.playUntil {pu!r}: must be a beat id or [beat id, beat-local offset]')
    # ---- asset file properties (4,12,30) ------------------------------------------------
    used = set()
    for c in clips:
        used.add(c.get('asset'))
        for v in (c.get('voices') or {}).values():
            if v:
                used.add(v if isinstance(v, str) else v['asset'])
    for aid in sorted(x for x in used if x):
        a = assets.get(aid)
        if not a:
            continue
        p = os.path.join(base, a['src'])
        if not os.path.exists(p):
            E.append(f'asset {aid}: file missing {a["src"]}'); continue
        if 'dur_s' not in a or 'speech_s' not in a or 'sha256' not in a:
            E.append(f'asset {aid}: no dur_s/speech_s/sha256 (run tools/audio_meta.py --write)'); continue
        st = os.stat(p)
        key = (st.st_ino, st.st_size, st.st_mtime_ns)
        h = _sha_cache.get(key)
        if h is None:
            h = _sha_cache[key] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        if h != a['sha256']:
            E.append(f'asset {aid}: file changed since measurement (sha256 mismatch; re-run tools/audio_meta.py --write)')
        try:
            with wave.open(p) as w:
                d = w.getnframes() / w.getframerate()
            if abs(d - a['dur_s']) > 0.002:
                E.append(f'asset {aid}: dur_s {a["dur_s"]} but file is {d:.6f} s')
        except Exception:
            pass
        sp = a['speech_s']
        if not sp or not (0 <= sp[0] < sp[1] <= a['dur_s'] + 0.001):
            E.append(f'asset {aid}: speech_s {sp} outside the file')
    # ---- resolved film ------------------------------------------------------------------
    try:
        s = scene_include.load(root_path)
    except Exception as ex:
        E.append(f'resolve: {ex}')
        return E, W, {}
    rb = {b['id']: b for b in s['beats']}
    if abs((root.get('duration') or 0) - s['duration']) > 0.001:
        E.append(f'root duration cache {root.get("duration")} != derived {s["duration"]} '
                 f'(run tools/sequence_cache.py --write)')
    # class 24: runtime is derived, never stored (the duration cache above is the one root cache)
    for k in ('runtime_s', 'total_s'):
        if k in root:
            E.append(f'root: stores "{k}" {root[k]!r} (runtime is derived, never stored; '
                     f'derived runtime {s["duration"]:.3f} s)')
    # narration per mode: speech spans, one onset, inside beat (1,3); clip start vs its named
    # beat + speech past window (row 33258: src beats got lo=start-1.0, so a clip starting before
    # its own beat passed; the end-cut was WARN only even when speech was cut)
    vm = s.get('voice_modes') or {}
    modes = vm.get('modes') or {'single': {'order': []}}
    _seen_anchor = set()
    for mk, M in modes.items():
        spans = []
        for c in s.get('audio', []):
            if c.get('voices') is None:
                continue
            o = c; key = 'clip'
            if c.get('voices'):
                key = next((k for k in (M.get('order') or []) if c['voices'].get(k)), None)
                if key is None:
                    continue
                o = dict(c); o.update(c['voices'][key])
            a = assets[o['asset']]
            ss = float(o.get('sourceStart', 0))
            on = o['time'][0] + a['speech_s'][0] - ss
            off = o['time'][0] + min(a['speech_s'][1], ss + (o['time'][1] - o['time'][0])) - ss
            spans.append((on, off, c['id'], c['beat']))
            b = rb[c['beat']]
            strict = 'lead_s' in (b.get('timing') or {})
            lo, hi = (b['start'] - 0.001, b['end'] + 0.001) if strict else (b['start'] - 1.0, b['end'] + 2.0)
            if on < lo or off > hi or on >= b['end']:
                E.append(f'narration {c["id"]} [{mk}]: speech {on:.3f}-{off:.3f} outside beat {c["beat"]} '
                         f'{b["start"]:.3f}-{b["end"]:.3f}')
            if (c['id'], key) not in _seen_anchor:      # same take picked by two modes: report once
                _seen_anchor.add((c['id'], key))
                rel = o['time'][0] - b['start']
                if rel < -0.001:
                    E.append(f'narration {c["id"]} [{key}]: clip starts {-rel:.3f}s before its named beat {c["beat"]}')
                past = (a['speech_s'][1] - ss) - (o['time'][1] - o['time'][0])
                if past > 0.05:
                    E.append(f'narration {c["id"]} [{key}]: {past:.3f}s of speech past window (cut) in beat {c["beat"]}')
                elif (a['dur_s'] - ss) - (o['time'][1] - o['time'][0]) > 0.15:
                    W.append(f'narration {c["id"]} [{key}]: {(a["dur_s"] - ss) - (o["time"][1] - o["time"][0]):.3f}s silent tail past window in beat {c["beat"]}')
        spans.sort()
        for (a0, a1, ai, _), (b0, b1, bi, _) in zip(spans, spans[1:]):
            if b0 < a1 - 0.0005:
                E.append(f'narration overlap [{mk}]: {ai} speech ends {a1:.3f} but {bi} starts {b0:.3f} '
                         f'({(a1 - b0) * 1000:.0f} ms)')
    # held takes (voice key in no mode, e.g. hadi_held/previous): never play, so early-start /
    # speech-cut is a WARN naming the defect a restore would ship (B022/B023/B031 in row 33258)
    playable = {k for M in modes.values() for k in (M.get('order') or [])}
    for c in s.get('audio', []):
        for k, o in (c.get('voices') or {}).items():
            if not o or k in playable or 'time' not in o:
                continue
            a = assets.get(o['asset']) or {}
            if not a.get('speech_s'):
                continue
            b = rb[c['beat']]; ss = float(o.get('sourceStart', c.get('sourceStart', 0)))
            rel = o['time'][0] - b['start']
            if rel < -0.001:
                W.append(f'narration {c["id"]} [{k}]: held take starts {-rel:.3f}s before its named beat {c["beat"]} (not in any voice mode)')
            past = (a['speech_s'][1] - ss) - (o['time'][1] - o['time'][0])
            if past > 0.05:
                W.append(f'narration {c["id"]} [{k}]: held take {past:.3f}s of speech past window (cut) in beat {c["beat"]} (not in any voice mode)')
    # sfx inside beat (14); clip windows inside beat
    for c in s.get('audio', []):
        b = rb[c['beat']]
        strict = 'lead_s' in (b.get('timing') or {})
        lo, hi = (b['start'] - 0.001, b['end'] + 0.001) if strict else (b['start'] - 1.0, b['end'] + 2.0)
        if c['time'][0] < lo or c['time'][1] > hi:
            E.append(f'clip {c["id"]}: window {c["time"][0]:.3f}-{c["time"][1]:.3f} outside beat '
                     f'{c["beat"]} {b["start"]:.3f}-{b["end"]:.3f}')
    # layers (7,20,21,26,29) + captions (6)
    def walk_layers(nodes, dur, where, unit_beats=None, words=None, strict_src=False):
        def rec(n, path):
            if not isinstance(n, dict):
                return
            if not n.get('src'):
                msg = f'{where}{path}: layer has no src (decision link)'
                (E if strict_src else W).append(msg)
            for k in ('offset', 'time_shift', 'timeShift'):
                if k in n:
                    E.append(f'{where}{path}: "{k}" wrapper offset (nothing is absolute; anchor to a beat)')
            t = n.get('time')
            if t is not None:
                if not (isinstance(t, list) and len(t) == 2):
                    E.append(f'{where}{path}: layer time must be [start, end] local seconds')
                else:
                    for v in t:
                        if isinstance(v, list) and v and isinstance(v[0], str) and v[0].startswith('@'):
                            if v[0][1:] not in bid:
                                E.append(f'{where}{path}: anchor {v[0]} beat does not exist')
                            elif unit_beats is not None and v[0][1:] not in unit_beats:
                                E.append(f'{where}{path}: anchor {v[0]} is outside its unit')
                        elif isinstance(v, (int, float)) and not (-0.001 <= v <= dur + 0.001):
                            E.append(f'{where}{path}: layer time {v} outside its compartment [0, {dur:.3f}]')
                    if isinstance(t[1], (int, float)) and t[1] >= 1e8:
                        E.append(f'{where}{path}: layer has no end (leftover visuals bleed past their beat)')
            if 'word_id' in n and words is not None and n['word_id'] not in words:
                E.append(f'{where}{path}: word_id {n["word_id"]} not in the beat word table')
            for k, v in (n.get('tracks') or {}).items():
                keys = v.get('base') if isinstance(v, dict) else v
                if isinstance(keys, list):
                    for key in keys:
                        if isinstance(key, list) and key and isinstance(key[0], (int, float)) \
                                and not (-0.001 <= key[0] <= dur + 0.001):
                            E.append(f'{where}{path}.{k}: key at local {key[0]} outside [0, {dur:.3f}]')
            for ch in n.get('children', []) or []:
                rec(ch, path + '/' + str(ch.get('id')))
        for n in nodes or []:
            rec(n, '/' + str(n.get('id')))
    for b in s['beats']:
        dur = b['end'] - b['start']
        words = {w.get('id') for w in (b.get('words') or [])} or None
        walk_layers((b.get('visual') or {}).get('nodes'), dur, f'beat {b["id"]} ', words=words,
                    strict_src=b.get('unit') in src_complete)
        for cap in b.get('captions', []) or []:
            if not (0 <= cap.get('at', -1) <= dur):
                E.append(f'beat {b["id"]}: caption at local {cap.get("at")} outside the beat')
        for ev in b.get('events', []) or []:
            if 'word_id' in ev:
                if words is None or ev['word_id'] not in words:
                    E.append(f'beat {b["id"]}: event word_id {ev["word_id"]} not in the word table')
            elif ev.get('speech_coupled'):
                E.append(f'beat {b["id"]}: speech-coupled event with bare local seconds (anchor to word_id)')
    for u in s.get('units', []):
        if u.get('beats') and 'start' in u:
            i0, i1 = ids.index(u['beats'][0]), ids.index(u['beats'][-1])
            walk_layers((u.get('visual') or {}).get('nodes'), u['end'] - u['start'],
                        f'unit {u["id"]} ', unit_beats=set(ids[i0:i1 + 1]),
                        strict_src=u['id'] in src_complete)
            bounds = u.get('pause_bounds')
            if bounds:
                pauses = [float((bid[x].get('timing') or {}).get('pause_after_s', 0)) for x in ids[i0:i1 + 1]]
                speech = (u['end'] - u['start']) - sum(pauses)
                if bounds.get('max_pause_s') is not None and pauses and max(pauses) > bounds['max_pause_s']:
                    E.append(f'unit {u["id"]}: pause {max(pauses)} > declared max {bounds["max_pause_s"]}')
                if bounds.get('max_density') is not None and speech > 0 and sum(pauses) / speech > bounds['max_density']:
                    E.append(f'unit {u["id"]}: pause density {sum(pauses) / speech:.3f} > declared {bounds["max_density"]}')
    # variants (8,31) when present. Two shapes: root list [{id, fork, rejoin, options:{name:opt}}]
    # and the A/B dict {group: {fork_beat, rejoin_beat, options:[opt]}} (alt-*.json fragments).
    # Stored fork/rejoin/length SECONDS are errors either way: beats name the fork, the resolver
    # derives the seconds, an option's length is the sum of its beats' hold_s.
    var_groups = []
    rv = root.get('variants')
    if isinstance(rv, list):
        var_groups = [(v.get('id'), v) for v in rv if isinstance(v, dict)]
    else:
        for d in frags.values():
            for gid, g in (d.get('variants') or {}).items():
                if isinstance(g, dict):
                    var_groups.append((gid, g))
    for gid, v in var_groups:
        fork = v.get('fork_beat') or v.get('fork')
        rejoin = v.get('rejoin_beat') or v.get('rejoin')
        for kk in ('fork', 'rejoin'):
            if isinstance(v.get(kk), (int, float)):
                E.append(f'variant {gid}: stores {kk} seconds (fork_beat/rejoin_beat name the beats)')
        if v.get('dormant'):
            continue    # fork beat retired from the sequence; seconds already refused above
        if fork not in bid or rejoin not in bid or ids.index(fork) > ids.index(rejoin):
            E.append(f'variant {gid}: fork/rejoin {fork}/{rejoin} missing or unordered')
        opts = v.get('options') or []
        if isinstance(opts, dict):
            opts = [dict(o, id=o.get('id') or name) for name, o in opts.items()]
        if v.get('default') not in [o.get('id') for o in opts]:
            E.append(f'variant {gid}: default {v.get("default")} is not an option')
        if v.get('scope') not in (None, 'beat', 'unit'):
            E.append(f'variant {gid}: scope {v.get("scope")!r} (only "beat" or "unit")')
        if v.get('scope') == 'unit':
            # A whole-unit A/B: fork at the unit's first beat, rejoin at its LAST beat's end
            # (the next unit's hinge). fork_beat/rejoin_beat name those beats; seconds derived.
            unit = next((u for u in units_raw if u.get('id') == v.get('unit')), None)
            if unit is None or len(unit.get('beats') or []) != 2:
                E.append(f'variant {gid}: scope unit names no unit {v.get("unit")!r}')
            else:
                first, last = unit['beats']
                unit_ids = ids[ids.index(first):ids.index(last) + 1] if first in bid and last in bid else []
                if fork != first:
                    E.append(f'variant {gid}: fork_beat {fork} is not unit {unit["id"]} first beat {first} (scope unit forks at the unit start)')
                if rejoin != last:
                    E.append(f'variant {gid}: rejoin_beat {rejoin} is outside unit {unit["id"]} (scope unit rejoins at its last beat {last} end, the next hinge)')
                if v.get('decided') is not None and v.get('decided') not in [o.get('id') for o in opts]:
                    E.append(f'variant {gid}: decided {v.get("decided")} is not an option')
                inline = [o for o in opts if o.get('inline')]
                if len(inline) != 1:
                    E.append(f'variant {gid}: scope unit needs exactly one inline option, has {len(inline)}')
                elif inline[0].get('beats') != unit_ids:
                    E.append(f'variant {gid}: inline beats {inline[0].get("beats")} != unit {unit["id"]} beats {unit_ids}')
                for o in opts:
                    if o.get('inline'):
                        continue
                    obeats = [b for b in o.get('beats') or [] if isinstance(b, dict)]
                    if not obeats or len(obeats) != len(o.get('beats') or []):
                        E.append(f'variant {gid} option {o.get("id")}: scope unit option must be a full unit container of beat compartments')
                        continue
                    obid = {}
                    for b in obeats:
                        if b.get('id') in obid:
                            E.append(f'variant {gid} option {o.get("id")} beat {b.get("id")}: defined twice in this option')
                        obid[b.get('id')] = b
                        if not b.get('src'):
                            E.append(f'variant {gid} option {o.get("id")} beat {b.get("id")}: no src (decision link)')
                        tm = b.get('timing') or {}
                        kinds = [k for k in ('src', 'hold_s', 'lead_s') if k in tm]
                        if len(kinds) != 1:
                            E.append(f'variant {gid} option {o.get("id")} beat {b.get("id")}: timing must have exactly one of src/hold_s/lead_s, has {kinds}')
                        for k in tm:
                            if k not in ('src', 'hold_s', 'lead_s', 'tail_s', 'pause_after_s', 'dur_s'):
                                E.append(f'variant {gid} option {o.get("id")} beat {b.get("id")}: timing.{k} is not in the schema')
                        for n in (b.get('visual') or {}).get('nodes') or []:
                            if not n.get('src'):
                                E.append(f'variant {gid} option {o.get("id")} beat {b.get("id")} layer {n.get("id")}: no src (decision link)')
                    # derived option length (mirrors player resolveSequence) for window checks
                    olen, odur = 0.0, {}
                    for b in obeats:
                        tm = b.get('timing') or {}
                        if 'src' in tm:
                            d = tm['src'][1] - tm['src'][0]
                        elif 'hold_s' in tm:
                            d = tm['hold_s']
                        elif 'lead_s' in tm:
                            nar = [c for c in o.get('audio') or [] if c.get('beat') == b.get('id') and c.get('voices') is not None]
                            if len(nar) != 1:
                                E.append(f'variant {gid} option {o.get("id")} beat {b.get("id")}: lead/tail timing needs exactly one narration clip, has {len(nar)}')
                                d = tm['lead_s'] + (tm.get('tail_s') or 0)
                            else:
                                c = nar[0]
                                take = 0.0
                                for aid in [c.get('asset')] + [(x if isinstance(x, str) else (x or {}).get('asset')) for x in (c.get('voices') or {}).values() if x]:
                                    a = assets.get(aid) or {}
                                    if a.get('dur_s') is not None:
                                        take = max(take, a['dur_s'])
                                d = tm['lead_s'] + take + (tm.get('tail_s') or 0)
                        else:
                            d = 0.0
                        d += tm.get('pause_after_s') or 0
                        odur[b.get('id')] = d
                        olen += d
                        for cap in b.get('captions') or []:
                            if not (0 <= cap.get('at', -1) <= d):
                                E.append(f'variant {gid} option {o.get("id")} beat {b.get("id")}: caption at local {cap.get("at")} outside the beat')
                    for c in o.get('audio') or []:
                        ob = obid.get(c.get('beat'))
                        if ob is None:
                            E.append(f'variant {gid} option {o.get("id")} clip {c.get("id")}: beat {c.get("beat")} is not a beat of this option')
                            continue
                        if c.get('asset') not in assets:
                            E.append(f'variant {gid} option {o.get("id")} clip {c.get("id")}: asset {c.get("asset")} missing')
                        nar = c.get('voices') is not None
                        if nar and 'lead_s' in (ob.get('timing') or {}) and 'at' in c:
                            E.append(f'variant {gid} option {o.get("id")} clip {c.get("id")}: stores at, but beat {c.get("beat")} derives it from lead_s')
                        if 'at' in c and not (0 <= c['at'] <= odur.get(c.get('beat'), 0)):
                            E.append(f'variant {gid} option {o.get("id")} clip {c.get("id")}: at {c["at"]} is not beat-local (outside beat {c.get("beat")})')
                    for n in list(o.get('nodes') or []) + list((o.get('visual') or {}).get('nodes') or []):
                        if not n.get('src'):
                            E.append(f'variant {gid} option {o.get("id")} layer {n.get("id")}: no src (decision link)')
                        t = n.get('time')
                        if isinstance(t, list) and len(t) == 2 and all(isinstance(x, (int, float)) for x in t):
                            if not (0 <= t[0] < t[1] <= olen + 1e-6):
                                E.append(f'variant {gid} option {o.get("id")} layer {n.get("id")}: time {t} outside the option container (derived length {olen:.3f})')
        # class 31: every option must land in the state the film rejoins in
        if v.get('rejoin_state') is not None:
            for o in opts:
                if o.get('end_state') != v['rejoin_state']:
                    E.append(f'variant {gid} option {o.get("id")}: end_state {o.get("end_state")!r} '
                             f'!= rejoin_state {v["rejoin_state"]!r} '
                             f'(every option lands in the rejoin state)')
        else:
            states = [o['end_state'] for o in opts if 'end_state' in o]
            if states and any(st != states[0] for st in states[1:]):
                E.append(f'variant {gid}: option end_state values disagree {states!r} '
                         f'(options must land in one rejoin_state)')
        for o in opts:
            if 'length' in o and any(isinstance(b, dict) for b in o.get('beats') or []):
                E.append(f'variant {gid} option {o.get("id")}: stores length (derived from its beats)')
            for b in o.get('beats') or []:
                if not isinstance(b, dict):
                    continue
                if 'start' in b or 'end' in b or not b.get('timing'):
                    E.append(f'variant {gid} option {o.get("id")} beat {b.get("id")}: not a compartment')
                # class 8: an option beat is a compartment like any beat -- same contract
                if b.get('timing'):
                    E += _beat_contract_errors(
                        b, f'variant {gid} option {o.get("id")} beat {b.get("id")}')
                for k in ('duration_s', 'length_s', 'time'):
                    if k in b:
                        E.append(f'variant {gid} option {o.get("id")} beat {b.get("id")}: stores "{k}" '
                                 f'(derived, never stored)')
            for c in o.get('audio') or []:
                if 'time' in c or 'start' in c or 'end' in c:
                    E.append(f'variant {gid} option {o.get("id")} clip {c.get("id")}: stores time (beat + at only)')
                for k2, v2 in (c.get('voices') or {}).items():
                    if isinstance(v2, dict) and 'time' in v2:
                        E.append(f'variant {gid} option {o.get("id")} clip {c.get("id")} voices.{k2}: stores time')
    # word-anchored pulses (row 33211): {beat, word_id, offset_s}, peak = word onset + offset_s
    import re as _re
    legacy_pulses = anchored_pulses = 0
    for d in frags.values():
        for name, sg in (d.get('signals') or {}).items():
            if not isinstance(sg, dict) or sg.get('type') != 'pulse':
                continue
            at = sg.get('at')
            entries = at if isinstance(at, list) and at and all(isinstance(a, dict) for a in at) else [at]
            if all(isinstance(a, dict) for a in entries):
                anchored_pulses += 1
                for a in entries:
                    if set(a) != {'beat', 'word_id', 'offset_s'}:
                        E.append(f'pulse {name}: anchor keys {sorted(a)} != beat/word_id/offset_s')
                        continue
                    b = bid.get(a['beat'])
                    if b is None:
                        E.append(f'pulse {name}: beat {a["beat"]} does not exist'); continue
                    w = next((x for x in (b.get('words') or []) if x.get('id') == a['word_id']), None)
                    if w is None:
                        E.append(f'pulse {name}: word_id {a["word_id"]} not in beat {a["beat"]} word table')
                    elif not isinstance(w.get('onset_s'), (int, float)):
                        E.append(f'pulse {name}: word {a["word_id"]} has no onset_s')
                    if not isinstance(a['offset_s'], (int, float)) or abs(a['offset_s']) > 2:
                        E.append(f'pulse {name}: offset_s {a["offset_s"]!r} not a small peak offset')
            else:
                legacy_pulses += 1
                m = _re.search(r'-b(\d+(?:\.\d+)?)$', name)
                tb = 'B' + m.group(1).zfill(3) if m else None
                if tb and (bid.get(tb) or {}).get('words'):
                    E.append(f'pulse {name}: stores absolute seconds / say-* cue for beat {tb} '
                             f'with a word table (anchor to word_id {{beat, word_id, offset_s}})')
    # legacy picture INFO: source-timecode composition, counted not errored
    clocks = [0]
    def count_clocks(n):
        if isinstance(n, dict):
            if 'clock' in n:
                clocks[0] += 1
            for x in n.values():
                count_clocks(x)
        elif isinstance(n, list):
            for x in n:
                count_clocks(x)
    count_clocks(root.get('root'))
    info = {'beats': len(ids), 'clips': len(clips), 'duration': s['duration'],
            'legacy_clock_wrappers': clocks[0], 'anchored_pulses': anchored_pulses,
            'legacy_pulses': legacy_pulses, 'manifest': manifest_hash(root_path)}
    return E, W, info


if __name__ == '__main__':
    if '--manifest' in sys.argv:
        print(manifest_hash(sys.argv[1])); sys.exit(0)
    errs, warns, info = check(sys.argv[1])
    for e in errs:
        print('ERROR  ', e)
    for w in warns:
        print('WARN   ', w)
    print('INFO   ', info)
    print(f'COMPARTMENTS {len(errs)} errors, {len(warns)} warnings')
    sys.exit(1 if errs else 0)
