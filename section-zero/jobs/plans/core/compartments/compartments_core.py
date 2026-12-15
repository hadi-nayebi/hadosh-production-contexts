#!/usr/bin/env python3
"""compartments_core — GENERIC schema checker + resolver for layered video compartments (compartments/3).

Video-agnostic: it knows only containers (video -> unit -> beat), timed elements (speech take + words,
SFX, visual layers, camera keys, unit spans), pointers and named standards. No episode names, beat ids or
paths are hard-coded; an episode supplies a small config (paths, unit list, standards file) to check_all.py.
Location (reusable by any episode): plans/core/compartments/  — README.md there.

INTERNAL-CONSISTENCY RULE (Hadi 2026-12-14 14:12 EST). Every time value is exactly one of:
  (a) a NUMBER relative to its own container (beat element -> beat open; unit element -> unit open) that
      fits inside that container's duration;
  (b) a POINTER to a timed element inside the SAME unit file:
        {"word": "<word id>", "edge": "onset"|"end", "off": o}     a word of a speech take
        {"take": "<beat id>", "edge": "start"|"end", "off": o}     a take's start or end
        {"open": "<beat id>", "off": o}   (alias ["@<beat id>", o])  a beat's opening
        {"voice_end": true, "off": o}                               own beat's last word end
        {"ref": "<element id>.<start|end|at|peak|key:n>", "off": o} another visual / SFX / camera event
      o = number or "std:<name>" (named standard, one place to change).
Nothing else. Film time is never stored; it is derived:
  beat dur = dur_s if declared, else lead_s + take_dur_s + tail_s (silent beat: silent_s)
  open(beat 0) = 0; open(next) = open + dur + pause_after_s; unit dur = last open + last dur
  units are laid end to end in root order.

Unit file:  {"schema": "compartments/3", "unit": {"id", "visual": {"background", ...}, "sfx": [...],
             "nodes"?: [...], "beats": [{"id", "audio": {...words inline...}, "sfx": [...],
             "visual": {"background"? (override only), "camera": {"keys"}, "layers": [...]},
             "choreo": [{"target", "kind": "motion"|"pulse", "anchor": {"word", "off"}, "duration"}]}}]}}
Root:       {"schema": "compartments/3", "video": {"units": [{"id", "include"}], "music": {...}, ...}}

Every finding is one JSON object: {"unit", "beat", "element", "check", "value", "expected"}.
CLI:
  python3 compartments_core.py check <unit.json> [--standards F] [--take-root D]   exit 0 clean / 1 findings
  python3 compartments_core.py --selftest     synthetic 2-unit video, one planted test per check
"""
import hashlib
import json
import os
import re
import sys
import wave

SCHEMA = 'compartments/3'
EPS = 0.001

# ---- CHECK CATALOGUE (id -> what it refuses). Each has a planted test in selftest_synthetic.py.
CHECKS = {
    'C01': 'take-exceeds-beat: lead + take (+ tail) longer than the beat container, or negative lead/tail',
    'C02': 'word-onset-past-take-end: word t0 outside [0, take_dur]',
    'C03': 'word-end-past-take-end: word t1 > take_dur',
    'C04': 'word-order: word t0 > t1, or a word starts before the previous word',
    'C05': 'speech-overlap-in-beat: a word starts before the previous word ends',
    'C06': 'speech-overlap-adjacent-beats: next beat take starts before the previous take ends',
    'C07': 'number-outside-container: a numeric time outside [0, container duration]',
    'C08': 'pointer-missing: pointer target does not exist in this unit',
    'C09': 'pointer-wrong-type: pointer kind does not match its target (word/take/open/ref point)',
    'C10': 'pointer-outside-unit: pointer target lives in another unit file',
    'C11': 'pointer-cycle: a chain of pointers loops',
    'C12': 'chain-no-source: a chain never reaches a timed source (word/take/open/number)',
    'C13': 'resolved-outside-container: a resolved time falls outside its element\'s container',
    'C14': 'unknown-standard: off "std:<name>" not in the standards file',
    'C15': 'duplicate-id: an element/beat/word id defined twice in the unit',
    'C16': 'music-not-video-level: music in a unit file, or root music not ONE track',
    'C17': 'background-not-unit-level: no unit background, beat repeats it, or two backgrounds in a beat',
    'C18': 'audio-placement: word table outside its beat audio block, or a duplicated audio block',
    'C19': 'take-identity: word table sha != take sha, or take sha / duration != the file',
    'C20': 'not-a-time-value: stored absolute time key, or a time that is neither number nor pointer',
    'C21': 'root-structure: unit included twice, inline unit, or beats at video level',
    'C22': 'music-anchor: music anchored to anything but a unit/beat opening, or stored ducking keys',
    'C23': 'carry-contract: unit carry_in != previous unit carry_out',
    'C24': 'beat-without-audio: a beat has no audio block (speech take or {"silent_s": n})',
    'C25': 'unit-file-structure: wrong schema, or more than one unit in a unit file',
    'C26': 'word-zero-duration: a word item with t1 <= t0 (no span to point at)',
    'C27': 'word-transcript-mismatch: normalized word tokens != normalized transcript tokens '
           '(lowercase, punctuation stripped, hyphens split)',
    'C28': 'asset-kind: a registered asset (an "assets" registry entry) without a "kind" in '
           'audio|video|image|background|3d|sfx|music',
    'C29': 'choreo: beat choreo[] item malformed, kind not motion|pulse (camera is scene depth), '
           'target not a visual.layers id on the beat, anchor word not in the beat, off/duration '
           'not a number or std:<name>, pulse not on a stressed onset / repeated / closer than '
           'std pulse_min_spacing_s / longer than std pulse_duration_s',
}

# Asset registry: any "assets" dict maps asset id -> entry; every entry declares its kind so
# review jobs can route approval by kind (ASSET-KIND-FIELD-1922). The registry is a catalogue,
# not placement: kind music/sfx/audio in a registry does not trip C16/C18 (placement keys do).
ASSET_KINDS = {'audio', 'video', 'image', 'background', '3d', 'sfx', 'music'}


def asset_kind_checks(assets, F, beat, prefix):
    if not isinstance(assets, dict):
        F.add('C28', beat, prefix, type(assets).__name__, 'assets registry {asset id: {kind, ...}}')
        return
    for aid, entry in assets.items():
        kind = entry.get('kind') if isinstance(entry, dict) else None
        if kind not in ASSET_KINDS:
            F.add('C28', beat, f'{prefix}.{aid}', kind,
                  'kind in ' + '|'.join(sorted(ASSET_KINDS)))

ABS_KEYS = {'start', 'end', 'start_s', 'end_s', 'film_s', 'at_s', 't_film', 'time_s', 'offset',
            'film_start_s', 'beat_start_film_s', 'beat_end_film_s'}
MUSIC_KEYS = {'music', 'music_bed'}
DUCK_KEYS = {'duck_keys', 'ducking_keys', 'gain_keys', 'duck_gain_keys'}
WORD_TABLE_KEYS = {'words', 'words_ref', 'onsets', 'word_table', 'onset_file'}


def load_standards(path):
    if not path:
        return {}
    d = json.load(open(path))
    s = d.get('standards', d)
    return {k: (v['off_s'] if isinstance(v, dict) else v) for k, v in s.items()
            if isinstance(v, (int, float)) or (isinstance(v, dict) and 'off_s' in v)}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def wav_dur(p):
    try:
        with wave.open(p) as w:
            return w.getnframes() / float(w.getframerate())
    except Exception:
        return None


class Findings:
    def __init__(self, unit):
        self.unit, self.items = unit, []

    def add(self, check, beat, element, value, expected):
        self.items.append({'unit': self.unit, 'beat': beat, 'element': element, 'check': check,
                           'value': value, 'expected': expected})


def _r(x):
    return round(x, 6) if isinstance(x, float) else x


def _walk(o, path=()):
    if isinstance(o, dict):
        for k, v in o.items():
            yield path, k, v
            yield from _walk(v, path + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _walk(v, path + (i,))


def _pstr(path):
    return ''.join(f'[{p}]' if isinstance(p, int) else f'.{p}' for p in path).lstrip('.')


# ------------------------------------------------------------------ audio = the time source
def norm_tokens(s):
    """Tokens for C27: lowercase, hyphens split, punctuation stripped.

    'three-dimensional' (transcript) and items 'three' + '-dimensional' both give
    ['three', 'dimensional']; case and punctuation never count as a mismatch.
    """
    if not isinstance(s, str):
        return []
    s = re.sub(r'[-\u2010-\u2015]', ' ', s.lower())
    return re.sub(r'[^\w]+', ' ', s.replace('_', ' ')).split()


def beat_audio(b, F, take_root):
    """-> dict(dur, lead, take_dur, words{id:(t0,t1) beat-local}, voice_end) and audio findings."""
    bid, blk = b.get('id'), b.get('audio')
    if not isinstance(blk, dict):
        F.add('C24', bid, f'{bid}.audio', None, 'audio block {take, take_sha256, take_dur_s, lead_s, tail_s, '
                                              'words} or {"silent_s": n}')
        return {'dur': float(b.get('dur_s', 0.0) or 0.0), 'lead': 0.0, 'take_dur': 0.0, 'words': {},
                'voice_end': None, 'pause': 0.0, 'silent': True}
    pause = float(blk.get('pause_after_s', 0.0) or 0.0)
    if 'silent_s' in blk:
        d = float(blk['silent_s'])
        return {'dur': float(b.get('dur_s', d)), 'lead': 0.0, 'take_dur': 0.0, 'words': {}, 'voice_end': None,
                'pause': pause, 'silent': True}
    lead, tail = float(blk.get('lead_s', 0.0)), float(blk.get('tail_s', 0.0))
    td = float(blk.get('take_dur_s', 0.0))
    if lead < 0 or tail < 0:
        F.add('C01', bid, f'{bid}.audio', {'lead_s': lead, 'tail_s': tail}, 'lead_s >= 0 and tail_s >= 0')
    natural = lead + td + tail
    dur = float(b['dur_s']) if 'dur_s' in b else natural
    if lead + td > dur + EPS:
        F.add('C01', bid, f'{bid}.audio.take', _r(lead + td), f'<= beat container {dur}')
    if blk.get('words_ref') is not None:
        F.add('C18', bid, f'{bid}.audio.words_ref', blk['words_ref'], 'words inline in beat.audio.words')
    tbl = blk.get('words') or {}
    if tbl and tbl.get('take_sha256') != blk.get('take_sha256'):
        F.add('C19', bid, f'{bid}.audio.words.take_sha256', str(tbl.get('take_sha256'))[:12],
              str(blk.get('take_sha256'))[:12])
    if take_root and blk.get('take'):
        tp = os.path.join(take_root, blk['take'])
        if os.path.exists(tp):
            real = sha256_file(tp)
            if real != blk.get('take_sha256'):
                F.add('C19', bid, f'{bid}.audio.take_sha256', str(blk.get('take_sha256'))[:12], real[:12])
            md = wav_dur(tp)
            if md is not None and abs(md - td) > 0.002:
                F.add('C19', bid, f'{bid}.audio.take_dur_s', td, round(md, 6))
    words, prev = {}, None
    items = tbl.get('items', []) or []
    for w in items:
        wid, t0, t1 = w.get('id'), float(w.get('t0', 0)), float(w.get('t1', 0))
        if not (-EPS <= t0 <= td + EPS):
            F.add('C02', bid, wid, t0, f'0 <= t0 <= take_dur {td}')
        elif t1 > td + EPS:
            F.add('C03', bid, wid, t1, f't1 <= take_dur {td}')
        if t1 <= t0:
            F.add('C26', bid, wid, {'w': w.get('w'), 't0': t0, 't1': t1}, 't1 > t0 (positive word span)')
        if t0 > t1 + EPS:
            F.add('C04', bid, wid, {'t0': t0, 't1': t1}, 't0 <= t1')
        if prev is not None:
            if t0 < prev[1] - EPS:
                F.add('C04', bid, wid, t0, f'>= previous word onset {prev[1]}')
            elif t0 < prev[2] - EPS:
                F.add('C05', bid, wid, t0, f'>= previous word end {prev[2]} ({prev[0]})')
        prev = (wid, t0, t1)
        words[wid] = (lead + t0, lead + min(t1, td))
    wt = [t for w in items for t in norm_tokens(w.get('w'))]
    tt = norm_tokens(blk.get('transcript'))
    if wt != tt:
        i = next((i for i, (x, y) in enumerate(zip(wt, tt)) if x != y), min(len(wt), len(tt)))
        F.add('C27', bid, f'{bid}.audio.words',
              {'first_diff': i, 'words': wt[max(0, i - 3):i + 3], 'n_words': len(wt)},
              {'transcript': tt[max(0, i - 3):i + 3], 'n_transcript': len(tt),
               'rule': 'normalized word tokens == normalized transcript tokens'})
    ve = max((e for _, e in words.values()), default=lead + td)
    return {'dur': dur, 'lead': lead, 'take_dur': td, 'words': words, 'voice_end': ve, 'pause': pause,
            'silent': False}


# ------------------------------------------------------------------ unit index + resolver
class Cycle(Exception):
    pass


class NoSource(Exception):
    pass


class Bad(Exception):
    """Pointer fault already classified: args = (check, value, expected)."""


def _points(el, kind):
    p = {}
    if kind in ('visual', 'node'):
        t = el.get('time')
        if isinstance(t, list) and len(t) == 2:
            p['start'], p['end'] = t[0], t[1]
        if 'at' in el:
            p['peak'] = p['at'] = el['at']
    elif kind == 'sfx':
        if 'at' in el:
            p['at'] = p['start'] = el['at']
        if 'end' in el.get('span', {}):
            p['end'] = el['span']['end']
    elif kind == 'camera':
        for i, k in enumerate(el.get('keys') or []):
            if 'at' in k:
                p[f'key:{i}'] = k['at']
    return p


class Unit:
    def __init__(self, doc, F, stds, take_root=None, foreign_ids=None):
        self.F, self.stds, self.foreign = F, stds, set(foreign_ids or ())
        u = doc.get('unit') if isinstance(doc.get('unit'), dict) else {}
        self.u, self.uid = u, u.get('id')
        self.beats = u.get('beats', []) or []
        self.bids = [b.get('id') for b in self.beats]
        self.audio = {b.get('id'): beat_audio(b, F, take_root) for b in self.beats}
        self.open, t = {}, 0.0
        for bid in self.bids:
            self.open[bid] = t
            A = self.audio[bid]
            t += A['dur'] + A['pause']
        self.dur = t
        self.words = {}
        for bid in self.bids:
            for wid in self.audio[bid]['words']:
                self.words[wid] = bid
        # elements: key -> (kind, beat or None, element dict, points)
        self.el, ids = {}, []
        for b in self.beats:
            bid = b.get('id')
            vis = b.get('visual') or {}
            for l in vis.get('layers', []) or []:
                self._add(l.get('id'), 'visual', bid, l, ids)
            for s in b.get('sfx', []) or []:
                self._add(s.get('id'), 'sfx', bid, s, ids)
            if isinstance(vis.get('camera'), dict):
                self._add(f'{bid}.camera', 'camera', bid, vis['camera'], ids)
        for n in (u.get('visual') or {}).get('nodes', []) or []:
            self._add(n.get('id'), 'node', None, n, ids)
        for n in u.get('nodes', []) or []:
            self._add(n.get('id'), 'node', None, n, ids)
        for s in u.get('sfx', []) or []:
            self._add(s.get('id'), 'sfx', None, s, ids)
        pairs = [(eid, bid) for eid, bid in ids] + [(x, x) for x in self.bids]
        pairs += [(w.get('id'), b.get('id')) for b in self.beats
                  for w in (((b.get('audio') or {}).get('words') or {}).get('items') or [])]
        seen = set()
        for x, bid in pairs:
            if x in seen:
                self.F.add('C15', bid, x, x, 'unique id within the unit file')
            seen.add(x)
        self.memo, self.path = {}, []

    def _add(self, eid, kind, bid, el, ids):
        ids.append((eid, bid))
        if eid not in self.el:
            self.el[eid] = (kind, bid, el, _points(el, kind))

    # -- offsets
    def off(self, v, bid, eid):
        o = v.get('off', 0.0) if isinstance(v, dict) else (v[1] if isinstance(v, list) else 0.0)
        if isinstance(o, str):
            if o.startswith('std:') and o[4:] in self.stds:
                return float(self.stds[o[4:]])
            self.F.add('C14', bid, eid, o, 'std:<name> from the standards file')
            return 0.0
        if isinstance(o, bool) or not isinstance(o, (int, float)):
            self.F.add('C20', bid, eid, o, 'offset = number or "std:<name>"')
            return 0.0
        return float(o)

    def _target_kind(self, x):
        if x in self.words:
            return 'word'
        if x in self.open:
            return 'beat'
        if x in self.el:
            return 'element'
        return None

    def _miss(self, x, want):
        k = self._target_kind(x)
        if k is not None:
            raise Bad('C09', x, f'a {want} (target is a {k})')
        if x in self.foreign or (isinstance(x, str) and ':' in x):
            raise Bad('C10', x, f'a {want} inside unit {self.uid}')
        raise Bad('C08', x, f'an existing {want} in unit {self.uid}')

    # -- expressions (unit-relative seconds)
    def expr(self, v, bid, eid):
        base = self.open.get(bid, 0.0) if bid else 0.0
        if isinstance(v, bool) or v is None or isinstance(v, str):
            raise NoSource(v)
        if isinstance(v, (int, float)):
            return base + float(v)
        if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0].startswith('@'):
            v = {'open': v[0][1:], 'off': v[1]}
        if not isinstance(v, dict):
            raise Bad('C20', v, 'number or pointer')
        if 'unit' in v:
            raise Bad('C10', v.get('unit'), f'pointer inside unit {self.uid}')
        if 'word' in v:
            w = v['word']
            if w not in self.words:
                self._miss(w, 'word')
            wb = self.words[w]
            on, en = self.audio[wb]['words'][w]
            if v.get('edge', 'onset') not in ('onset', 'end'):
                raise Bad('C09', v.get('edge'), 'edge onset|end')
            return self.open[wb] + (en if v.get('edge') == 'end' else on) + self.off(v, bid, eid)
        if 'take' in v or 'open' in v:
            key = 'take' if 'take' in v else 'open'
            x = v[key]
            if x not in self.open:
                self._miss(x, 'beat')
            A = self.audio[x]
            if key == 'open':
                return self.open[x] + self.off(v, bid, eid)
            if A['silent']:
                raise Bad('C09', x, 'a beat with a speech take')
            edge = v.get('edge', 'start')
            if edge not in ('start', 'end'):
                raise Bad('C09', edge, 'edge start|end')
            t = A['lead'] + (A['take_dur'] if edge == 'end' else 0.0)
            return self.open[x] + t + self.off(v, bid, eid)
        if 'voice_end' in v:
            if not bid or self.audio[bid]['silent']:
                raise Bad('C09', 'voice_end', 'used in a beat with a speech take')
            return self.open[bid] + self.audio[bid]['voice_end'] + self.off(v, bid, eid)
        if 'ref' in v:
            r = v['ref']
            if not isinstance(r, str) or '.' not in r:
                raise Bad('C20', r, '"<element id>.<point>"')
            node, pt = r.rsplit('.', 1)
            if bid and f'{bid}.{node}' in self.el:
                node = f'{bid}.{node}'           # beat-local shorthand (camera)
            if node not in self.el:
                if node in self.words or node in self.open:
                    raise Bad('C09', r, 'ref targets a visual/SFX/camera event (use word/take/open for audio)')
                self._miss(node, 'element')
            if pt not in self.el[node][3]:
                raise Bad('C09', r, f'a point of {node}: {sorted(self.el[node][3])}')
            return self.point(node, pt) + self.off(v, bid, eid)
        raise Bad('C20', v, 'number or pointer (word/take/open/voice_end/ref)')

    def point(self, eid, pt):
        key = (eid, pt)
        if key in self.memo:
            return self.memo[key]
        if key in self.path:
            loop = self.path[self.path.index(key):] + [key]
            raise Cycle(' -> '.join(f'{e}.{p}' for e, p in loop))
        kind, bid, el, pts = self.el[eid]
        self.path.append(key)
        try:
            val = self.expr(pts[pt], bid, eid)
        finally:
            self.path.pop()
        self.memo[key] = val
        return val

    def container(self, bid):
        return (self.open[bid], self.open[bid] + self.audio[bid]['dur']) if bid else (0.0, self.dur)

    def resolve_all(self):
        out = {}
        for eid, (kind, bid, el, pts) in self.el.items():
            lo, hi = self.container(bid)
            for pt, v in pts.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    if not (-EPS <= v <= hi - lo + EPS):
                        self.F.add('C07', bid, f'{eid}.{pt}', v, f'0 <= t <= container {round(hi - lo, 6)}')
                        continue
                self.path = []
                try:
                    t = self.point(eid, pt)
                except Cycle as e:
                    self.F.add('C11', bid, f'{eid}.{pt}', str(e), 'an acyclic chain')
                    continue
                except NoSource as e:
                    self.F.add('C12', bid, f'{eid}.{pt}', e.args[0] if e.args else None,
                               'chain ending at a word / take / beat open / number')
                    continue
                except Bad as e:
                    self.F.add(e.args[0], bid, f'{eid}.{pt}', e.args[1], e.args[2])
                    continue
                if not (lo - EPS <= t <= hi + EPS):
                    self.F.add('C13', bid, f'{eid}.{pt}', round(t - lo, 4),
                               f'0 <= t <= container {round(hi - lo, 6)}')
                out[f'{eid}.{pt}'] = round(t, 6)
        return out


# ------------------------------------------------------------------ placement checks
def placement_checks(doc, F):
    u = doc.get('unit') if isinstance(doc.get('unit'), dict) else {}
    if doc.get('schema') != SCHEMA:
        F.add('C25', None, 'schema', doc.get('schema'), SCHEMA)
    if 'units' in doc or not isinstance(doc.get('unit'), dict):
        F.add('C25', None, 'unit', 'units list' if 'units' in doc else None, 'exactly one "unit" object')
    takes = {}
    for path, k, v in _walk(u, ()):
        beat = u['beats'][path[1]].get('id') if len(path) >= 2 and path[0] == 'beats' and isinstance(path[1], int) \
            and path[1] < len(u.get('beats', [])) else None
        el = _pstr(path + (k,))
        if k == 'assets':
            asset_kind_checks(v, F, beat, el)
        if k in MUSIC_KEYS or (k in ('kind', 'role', 'category') and v == 'music'
                               and 'assets' not in path):
            F.add('C16', beat, el, k, 'music at video level (root video.music), one continuous track')
        in_audio = len(path) == 3 and path[0] == 'beats' and path[2] == 'audio'
        if k in WORD_TABLE_KEYS and not (in_audio and k in ('words', 'words_ref')):
            F.add('C18', beat, el, k, 'word table inline in beat.audio.words')
        if k in ('audio_runs', 'voices'):
            F.add('C18', beat, el, k, 'speech once, in beat.audio')
        elif k == 'audio' and not (len(path) == 2 and path[0] == 'beats') and isinstance(v, dict) \
                and ('take' in v or 'words' in v or 'silent_s' in v):
            F.add('C18', beat, el, 'audio copy', 'speech once, in beat.audio')
        if k in ABS_KEYS and not (len(path) >= 1 and path[-1] == 'span'):
            F.add('C20', beat, el, v, 'no stored time: number relative to container or pointer')
    for b in u.get('beats', []) or []:
        blk = b.get('audio')
        if isinstance(blk, dict) and blk.get('take'):
            takes.setdefault(blk['take'], []).append(b.get('id'))
    for t, ids in takes.items():
        if len(ids) > 1:
            F.add('C18', ids[1], f'{ids[1]}.audio.take', t, f'one take per beat (also used by {ids[0]})')
    ubg = (u.get('visual') or {}).get('background')
    if isinstance(ubg, list):
        F.add('C17', None, 'unit.visual.background', f'list of {len(ubg)}', 'ONE unit background')
    for b in u.get('beats', []) or []:
        vis = b.get('visual') or {}
        bg = vis.get('background')
        bgl = [l for l in vis.get('layers', []) or [] if l.get('role') == 'background']
        if bg is None and not bgl and not ubg:
            F.add('C17', b.get('id'), f'{b.get("id")}.background', None, 'unit.visual.background (or an override)')
        if (bg is not None and bgl) or len(bgl) > 1 or isinstance(bg, list):
            F.add('C17', b.get('id'), f'{b.get("id")}.background', 'two backgrounds', 'at most one override')
        if isinstance(bg, dict) and isinstance(ubg, dict) and bg.get('asset') == ubg.get('asset'):
            F.add('C17', b.get('id'), f'{b.get("id")}.background', bg.get('asset'),
                  'override only when it differs from the unit background')


def choreo_checks(doc, U, F):
    """beat.choreo[] (Noema BEAT-CHOREO-ADD r2: choreo was a schema nothing
    read; ghost target + kind camera + banana off/duration sealed clean).
    Exact shape {target, kind: motion|pulse, anchor: {word, off}, duration};
    target is a visual.layers id on the SAME beat; anchor word is in the beat
    audio words; off/duration are numbers or "std:<name>"; a pulse sits on a
    stressed onset (word item stressed: true), once per target+word, pulses
    at least std pulse_min_spacing_s apart and at most std pulse_duration_s
    long. Missing pulse standards refuse (C14): a named standard or STOP."""
    pulses = []  # (unit-relative onset, beat id, target)
    for b in U.beats:
        bid = b.get('id')
        layers = {l.get('id') for l in (b.get('visual') or {}).get('layers', []) or []}
        items = (((b.get('audio') or {}).get('words') or {}).get('items') or [])
        wmap = {w.get('id'): w for w in items}
        choreo = b.get('choreo') or []
        if not isinstance(choreo, list):
            F.add('C29', bid, f'{bid}.choreo', type(choreo).__name__, 'choreo: list of items')
            continue
        seen_pulse = set()
        for i, c in enumerate(choreo):
            el = f'{bid}.choreo[{i}]'
            if not isinstance(c, dict) or set(c) != {'target', 'kind', 'anchor', 'duration'}:
                F.add('C29', bid, el, sorted(c) if isinstance(c, dict) else type(c).__name__,
                      'exact shape {target, kind, anchor, duration}')
                continue
            if c['kind'] not in ('motion', 'pulse'):
                F.add('C29', bid, el, c['kind'],
                      'kind motion|pulse (camera is scene depth, refused here)')
                continue
            if c['target'] not in layers:
                F.add('C29', bid, el, c['target'],
                      f'a visual.layers id on beat {bid}: {sorted(x for x in layers if x)}')
            anchor = c['anchor'] if isinstance(c['anchor'], dict) else {}
            word = anchor.get('word')
            if word not in wmap:
                F.add('C29', bid, el, word, f'an anchor word in beat {bid} audio words')
                continue
            def num(v, what):
                if isinstance(v, str) and v.startswith('std:'):
                    if v[4:] in U.stds:
                        return float(U.stds[v[4:]])
                    F.add('C14', bid, el, v, 'std:<name> from the standards file')
                    return None
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    F.add('C29', bid, el, v, f'{what} = number or "std:<name>"')
                    return None
                return float(v)
            off = num(anchor.get('off', 0.0), 'anchor.off')
            dur = num(c['duration'], 'duration')
            if dur is not None and dur <= 0:
                F.add('C29', bid, el, dur, 'duration > 0')
            if c['kind'] == 'pulse':
                if wmap[word].get('stressed') is not True:
                    F.add('C29', bid, el, word,
                          'pulse on a stressed onset (word item stressed: true)')
                if (c['target'], word) in seen_pulse:
                    F.add('C29', bid, el, (c['target'], word),
                          'pulse once per target and mention')
                seen_pulse.add((c['target'], word))
                for key in ('pulse_min_spacing_s', 'pulse_duration_s'):
                    if key not in U.stds:
                        F.add('C14', bid, el, f'std:{key}',
                              'pulse standards pulse_min_spacing_s + pulse_duration_s '
                              'in the standards file (missing standard = STOP)')
                if dur is not None and 'pulse_duration_s' in U.stds \
                        and dur > float(U.stds['pulse_duration_s']) + EPS:
                    F.add('C29', bid, el, dur,
                          f"pulse duration <= std pulse_duration_s {U.stds['pulse_duration_s']}")
                if off is not None:
                    pulses.append((U.open[bid] + U.audio[bid]['words'][word][0] + off, bid, c['target']))
    if 'pulse_min_spacing_s' in U.stds:
        pulses.sort()
        for (t1, b1, _), (t2, b2, _) in zip(pulses, pulses[1:]):
            if t2 - t1 < float(U.stds['pulse_min_spacing_s']) - EPS:
                F.add('C29', b2, f'{b2}.choreo', round(t2 - t1, 4),
                      f"pulses at least std pulse_min_spacing_s "
                      f"{U.stds['pulse_min_spacing_s']}s apart (previous pulse in {b1})")


def check_unit(doc, stds=None, take_root=None, foreign_ids=None, prev_carry_out=None, want_resolved=False):
    u = doc.get('unit') if isinstance(doc.get('unit'), dict) else {}
    F = Findings(u.get('id'))
    placement_checks(doc, F)
    U = Unit(doc, F, stds or {}, take_root, foreign_ids)
    # speech overlap between adjacent beats
    for a, b in zip(U.bids, U.bids[1:]):
        A, B = U.audio[a], U.audio[b]
        if A['silent'] or B['silent']:
            continue
        a_end = U.open[a] + A['lead'] + A['take_dur']
        b_start = U.open[b] + B['lead']
        if b_start < a_end - EPS:
            F.add('C06', b, f'{b}.audio.take', round(b_start, 6), f'>= previous take end {round(a_end, 6)} ({a})')
    choreo_checks(doc, U, F)
    res = U.resolve_all()
    if prev_carry_out is not None:
        cin = {c.get('node'): c.get('state') for c in (u.get('visual') or {}).get('carry_in', []) or []}
        pout = {c.get('node'): c.get('state') for c in prev_carry_out or []}
        if cin != pout:
            F.add('C23', None, 'unit.visual.carry_in', cin, pout)
    return (F.items, res, U) if want_resolved else F.items


def check_root(doc, units=None):
    """units = {unit_id: unit_doc} of the included files (optional)."""
    F = Findings(None)
    v = doc.get('video') if isinstance(doc.get('video'), dict) else {}
    if doc.get('schema') != SCHEMA:
        F.add('C25', None, 'root.schema', doc.get('schema'), SCHEMA)
    if 'beats' in doc or 'beats' in v:
        F.add('C21', None, 'root.beats', 'beats at video level', 'beats only in unit files')
    si, sf = set(), set()
    for i, u in enumerate(v.get('units', []) or []):
        if not isinstance(u, dict) or not u.get('id') or not u.get('include'):
            F.add('C21', None, f'root.video.units[{i}]', 'inline unit', '{"id", "include"}')
            continue
        if u['id'] in si or u['include'] in sf:
            F.add('C21', None, f'root.video.units[{i}]', u['id'], 'each unit included exactly once')
        si.add(u['id'])
        sf.add(u['include'])
    if 'assets' in v:
        asset_kind_checks(v['assets'], F, None, 'root.video.assets')
    m = v.get('music')
    if isinstance(m, list):
        F.add('C16', None, 'root.video.music', f'{len(m)} tracks', 'ONE continuous track')
    elif isinstance(m, dict):
        for path, k, val in _walk(m, ()):
            if k in DUCK_KEYS:
                F.add('C22', None, 'root.video.music.' + _pstr(path + (k,)), k, 'ducking derived from speech')
        openings = set(si)
        if units:
            for ud in units.values():
                openings |= {b.get('id') for b in (ud.get('unit') or {}).get('beats', [])}
        for j, a in enumerate(m.get('anchors', []) or []):
            at = a.get('at')
            if not (isinstance(at, str) and at.startswith('@')):
                F.add('C22', None, f'root.video.music.anchors[{j}]', at, 'a unit/beat opening "@<id>"')
            elif units is not None and at[1:] not in openings:
                F.add('C08', None, f'root.video.music.anchors[{j}]', at, 'an included unit or beat')
    if units:
        seen = {}
        for uid, ud in units.items():
            for b in (ud.get('unit') or {}).get('beats', []):
                if b.get('id') in seen:
                    F.add('C15', b.get('id'), b.get('id'), uid, f'beat id unique across units (also {seen[b["id"]]})')
                seen[b.get('id')] = uid
    return F.items


def ids_of(doc):
    """Every id a unit file defines (for pointer-outside-unit detection by check_all)."""
    u = doc.get('unit') if isinstance(doc.get('unit'), dict) else {}
    out = set()
    for b in u.get('beats', []) or []:
        out.add(b.get('id'))
        for w in (((b.get('audio') or {}).get('words') or {}).get('items') or []):
            out.add(w.get('id'))
        for l in (b.get('visual') or {}).get('layers', []) or []:
            out.add(l.get('id'))
        for s in b.get('sfx', []) or []:
            out.add(s.get('id'))
    for s in u.get('sfx', []) or []:
        out.add(s.get('id'))
    out.discard(None)
    return out


def main(argv):
    if not argv or argv[0] == '--selftest':
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import selftest_synthetic
        return selftest_synthetic.run()
    if argv[0] == 'check' and len(argv) >= 2:
        stds = take_root = None
        if '--standards' in argv:
            stds = load_standards(argv[argv.index('--standards') + 1])
        if '--take-root' in argv:
            take_root = argv[argv.index('--take-root') + 1]
        doc = json.load(open(argv[1]))
        f = check_root(doc) if 'video' in doc else check_unit(doc, stds, take_root)
        for x in f:
            print(json.dumps(x, ensure_ascii=False))
        return 1 if f else 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
