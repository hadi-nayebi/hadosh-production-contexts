#!/usr/bin/env python3
"""Validator for the VISUAL layer compartments (visual-compartments/2; /1 still accepted with a warning).

Spec + rationale: plans/context/VISUAL_COMPARTMENTS.md.
  v1  Hadi 2026-12-14 13:13 EST: compartmentalize the visual layer like the audio layer.
  v2  Hadi 2026-12-14 13:34-13:35 EST: TIMING CHAIN. The only stored time source is the audio.
      A beat's audio subcompartment carries its take + transcript + word-by-word timings (+ take
      sha). Every visual event is {anchor, offset}: anchor = a word in THIS beat's audio, the beat
      opening, the voice end, or ANOTHER visual event; offset = a number or a NAMED STANDARD
      ("std:<name>", plans/context/standards/TIMING_STANDARDS.json). The compiler resolves the
      chain from the beat opening, so an audio swap re-times every visual by calculation.

Same principle as tools/validate_compartments.py (audio/timing): the wrong state must be refused by
a deterministic ERROR, proven by a planted bad case.

  unit.visual  = grammar/material/camera-rig defaults, asset registry, carry_in/carry_out contract,
                 cross-beat carries and spans (anchored to beats)
  beat.audio   = THE TIME SOURCE: take, take_sha256, take_dur_s, lead_s, tail_s, [pause_after_s],
                 transcript, words {take_sha256, method, items:[{id, w, t0, t1}]} (take-local s)
                 (or words_ref: a file carrying the same table incl. take_sha256);
                 silent beat: {silent_s} (alias hold_s)
  beat.visual  = exactly one background, camera with keys, ordered layers
                 (background -> environment -> element -> motion -> pulse), choreography, A/B
                 variants with end_state, src on everything; every time is a time expression:
                   n                                     beat-local s (= beat open + n)
                   {"word": "Bxxx.wNN", "off": o, "edge": "onset"|"end"}
                   {"voice_end": true, "off": o}         (v1 {"voice_end": s} still read)
                   {"ref": "<node>.<start|end|peak|key:n>", "off": o}
                 o = number or "std:<name>"

Resolver (generic, deterministic; VC-PLAYER-MAP row 51645 implements the same in the player):
  open(beat_0) = 0; open(beat_i+1) = open(beat_i) + dur(beat_i) + pause_after_s(beat_i)
  dur = lead_s + take_dur_s + tail_s (silent beat: silent_s); voice_end = lead_s + last word t1
  word = open + lead_s + t0 (edge end: t1) + off; ref = resolved point of that node + off
  points resolve by depth-first memoised evaluation (= topological order); revisiting a point on
  the current path = CYCLE; a missing node/point = DANGLING; a chain ending in "carry" = NO TERMINATION.

Usage:
  python3 plans/context/validate_visual_compartments.py <visual.json> [...]     # exit 1 on ERROR
  python3 plans/context/validate_visual_compartments.py --resolve <visual.json>  # + resolved times
  python3 plans/context/validate_visual_compartments.py --selftest

src RESOLUTION (row 51605 VC-SRC-RESOLVE): presence is not traceability. Every src is resolved:
  "unit-05 PDF v7 P101-P103, P107"  -> panels exist in units/unit-05/desc_v7.json
  "plans/context/.../CHOREOGRAPHY_v7.md" / "LAYER1_BACKGROUND.md unit 5" -> the file exists
  "VISUAL_NARRATION_v7.md#B049" / "CHOREOGRAPHY_v7 B049" -> file exists AND anchor B049 is in it
  "CHOREOGRAPHY_v7 persist: ..."    -> bare stem resolves to CHOREOGRAPHY_v7.md in the unit dir
A reference that does not resolve (typo'd path, missing panel/anchor/desc version) is an ERROR.
A src with no resolvable reference at all (prose only, e.g. "pulse rule") is a WARNING.
"""
import copy
import hashlib
import json
import os
import re
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
# src resolution corpus (units/ desc panels + decision .md files). Default: beside this file
# (plans/context). When this validator is copied into staging tools/ (row 51565), point
# VC_CONTEXT_ROOT at the plans/context checkout; staging itself carries no plans/.
CONTEXT_ROOT = os.environ.get('VC_CONTEXT_ROOT', HERE)
ONSETS = os.path.join(HERE, 'audio', 'onsets')
STD_PATH = os.path.join(HERE, 'standards', 'TIMING_STANDARDS.json')
# where take paths resolve (scene assets root); override with VC_TAKE_ROOT
TAKE_ROOT = os.environ.get('VC_TAKE_ROOT', os.path.normpath(os.path.join(
    HERE, '..', '..', 'work', 'ag46314-live', 'system', 'scenes')))

SCHEMAS = {'visual-compartments/1', 'visual-compartments/2'}
ROLE_RANK = {'background': 0, 'environment': 1, 'element': 2, 'motion': 3, 'pulse': 4}
MATERIALS = {'sticker', 'solid3d', 'glass', 'wire'}            # MATERIAL_PROGRESSION.md
MOVES = {'push', 'pull', 'orbit', 'hold', 'ride', 'pan', 'tilt', 'rise', 'drop', 'cut'}
ENTRY = {'fade', 'grow', 'draw', 'extract', 'slide', 'pop', 'morph', 'carry', 'cut'}
# any of these keys inside a visual block = an absolute/stored time
ABS_KEYS = {'start', 'end', 'start_s', 'end_s', 'film_s', 'at_s', 't_film', 'time_s',
            'duration_s', 'length_s', 'dur_s', 'offset', 'time_shift', 'timeShift', 'clock'}
POINT_RE = re.compile(r'^(start|end|peak|key:\d+)$')
EPS = 0.001


def load_standards(path=STD_PATH):
    try:
        return {k: v['off_s'] for k, v in json.load(open(path))['standards'].items()}
    except Exception:
        return {}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def wav_dur(p):
    try:
        w = wave.open(p)
        return w.getnframes() / float(w.getframerate())
    except Exception:
        return None


# ---------------------------------------------------------------- audio = the time source
class Audio:
    """Per-beat derived timing: dur, words {id: (onset, end)} beat-local, voice_end, pause_after."""
    def __init__(self, dur, words, voice_end=None, pause_after=0.0, origin='?'):
        self.dur, self.words, self.voice_end = dur, words, voice_end
        self.pause_after, self.origin = pause_after or 0.0, origin


def audio_from_tuple(t):
    """Test form (dur, set_of_word_ids): synthetic onsets 0.3 s apart from 0.25."""
    dur, ids = t
    if ids is None:
        return Audio(dur, None, None, 0.0, 'test')
    words = {}
    for wid in sorted(ids):
        n = int(wid.rsplit('.w', 1)[1])
        words[wid] = (0.3 * (n - 1) + 0.25, 0.3 * (n - 1) + 0.5)
    return Audio(dur, words, max(e for _, e in words.values()) if words else None, 0.0, 'test')


def audio_from_onsets(bid):
    """v1 path: external onset table (no take sha). Legacy only; v2 docs get a warning."""
    p = os.path.join(ONSETS, bid + '.json')
    if not os.path.exists(p):
        return None
    d = json.load(open(p))
    dur = d['beat_end_film_s'] - d['beat_start_film_s']
    words = {}
    for c in d.get('clips', []):
        for v in list((c.get('voices') or {}).values())[:1]:
            for w in v.get('words', []) or []:
                words[w['id']] = (w['onset_beat_local_s'], w['end_beat_local_s'])
    ve = max((e for _, e in words.values()), default=None)
    return Audio(dur, words or None, ve, 0.0, 'onsets')


def audio_from_block(bid, blk, ctx, where, take_root=None):
    """v2: the beat's own audio subcompartment. Refuses a word table not made from this take."""
    take_root = TAKE_ROOT if take_root is None else take_root
    sil = blk.get('silent_s', blk.get('hold_s'))
    if sil is not None:
        return Audio(float(sil), None, None, blk.get('pause_after_s', 0.0), 'audio-block')
    for k in ('take', 'take_sha256', 'take_dur_s', 'lead_s', 'tail_s'):
        if k not in blk:
            ctx.E.append(f'{where}: audio subcompartment missing "{k}" (take + its sha are the time source)')
            return None
    tbl = blk.get('words')
    if tbl is None and blk.get('words_ref'):
        rp = blk['words_ref'] if os.path.isabs(blk['words_ref']) else os.path.join(HERE, '..', '..', blk['words_ref'])
        if not os.path.exists(rp):
            ctx.E.append(f'{where}: words_ref {blk["words_ref"]} does not exist')
            return None
        tbl = json.load(open(rp))
    if not tbl:
        ctx.E.append(f'{where}: audio subcompartment has no word table (words or words_ref)')
        return None
    if tbl.get('take_sha256') != blk['take_sha256']:
        ctx.E.append(f'{where}: word table take_sha256 {str(tbl.get("take_sha256"))[:12]} != take '
                     f'{str(blk["take_sha256"])[:12]} (timings were made from a different take; regenerate '
                     f'the word table from this take)')
    tp = os.path.join(take_root, blk['take'])
    if os.path.exists(tp):
        real = sha256_file(tp)
        if real != blk['take_sha256']:
            ctx.E.append(f'{where}: take_sha256 does not match the file {blk["take"]} (file sha {real[:12]})')
        d = wav_dur(tp)
        if d is not None and abs(d - float(blk['take_dur_s'])) > 0.002:
            ctx.E.append(f'{where}: take_dur_s {blk["take_dur_s"]} != measured {d:.4f}')
    lead, td = float(blk['lead_s']), float(blk['take_dur_s'])
    words = {}
    for i, w in enumerate(tbl.get('items', [])):
        wid = w.get('id', '')
        if not wid.startswith(bid + '.w'):
            ctx.E.append(f'{where}.words[{i}]: id {wid!r} is not a word of {bid}')
            continue
        if not (-EPS <= w['t0'] <= td + EPS) or w['t1'] < w['t0']:
            ctx.E.append(f'{where}.words[{i}] {wid}: onset t0 {w["t0"]} (t1 {w["t1"]}) outside the take '
                         f'[0, {td}] (word table not true to this take)')
        elif w['t1'] > td + EPS:
            ctx.W.append(f'{where}.words[{i}] {wid}: end t1 {w["t1"]} past the take end {td}; resolver clamps it')
        words[wid] = (lead + w['t0'], lead + min(w['t1'], td))
    ve = max((e for _, e in words.values()), default=lead + td)
    return Audio(lead + td + float(blk['tail_s']), words or None, ve, blk.get('pause_after_s', 0.0),
                 'audio-block')


class Ctx:
    def __init__(self, stds):
        self.E, self.W = [], []
        self.stds = stds


# ---------------------------------------------------------------- time expressions
def off_value(v, ctx, where, word_linked=False):
    o = v.get('off', 0.0) if isinstance(v, dict) else 0.0
    if isinstance(o, str):
        if not o.startswith('std:') or o[4:] not in ctx.stds:
            ctx.E.append(f'{where}: offset {o!r} is not a named standard in standards/TIMING_STANDARDS.json')
            return 0.0
        return ctx.stds[o[4:]]
    if isinstance(o, bool) or not isinstance(o, (int, float)):
        ctx.E.append(f'{where}: offset {o!r} must be a number or "std:<name>"')
        return 0.0
    if word_linked:
        ctx.W.append(f'{where}: word-linked event with a bare offset {o}; name its standard ("off": "std:...")')
    return float(o)


def check_expr(v, A, ctx, where):
    """Syntax + local existence of one time expression. Returns 'carry' | 'ok' | 'bad'."""
    if v == 'carry':
        return 'carry'
    if isinstance(v, bool):
        ctx.E.append(f'{where}: time value {v!r} is not a time')
        return 'bad'
    if isinstance(v, (int, float)):
        if A is not None and A.dur is not None and not (-EPS <= v <= A.dur + EPS):
            ctx.E.append(f'{where}: time {v} outside the beat [0, {A.dur:.3f}] '
                         f'(absolute film seconds or bleed; anchor across beats at unit level)')
            return 'bad'
        return 'ok'
    if isinstance(v, dict) and 'word' in v:
        if A is None or A.words is None:
            ctx.E.append(f'{where}: word anchor {v["word"]} but the beat has no word table (silent beat)')
            return 'bad'
        if v['word'] not in A.words:
            ctx.E.append(f'{where}: word anchor {v["word"]} not in this beat\'s word table')
            return 'bad'
        if v.get('edge', 'onset') not in ('onset', 'end'):
            ctx.E.append(f'{where}: edge {v.get("edge")!r} must be onset|end')
        if 'off' not in v:
            ctx.W.append(f'{where}: word-linked event without a named standard offset ("off": "std:...")')
        else:
            off_value(v, ctx, where, word_linked=True)
        return 'ok'
    if isinstance(v, dict) and 'voice_end' in v:
        if A is None or A.words is None:
            ctx.E.append(f'{where}: voice_end anchor in a beat with no voice')
            return 'bad'
        if 'off' in v:
            off_value(v, ctx, where)
        return 'ok'
    if isinstance(v, dict) and 'ref' in v:
        r = v['ref']
        if not isinstance(r, str) or '.' not in r or not POINT_RE.match(r.rsplit('.', 1)[1]):
            ctx.E.append(f'{where}: ref {r!r} must be "<node>.<start|end|peak|key:n>"')
            return 'bad'
        off_value(v, ctx, where)
        return 'ok'
    ctx.E.append(f'{where}: time {v!r} is not beat-local seconds / word / voice_end / ref anchor')
    return 'bad'


def beat_points(vis):
    """Event points a beat visual exposes for refs: {node: {point: expr}}."""
    pts = {}
    for l in vis.get('layers', []) or []:
        p = {}
        t = l.get('time')
        if isinstance(t, list) and len(t) == 2:
            p['start'], p['end'] = t[0], t[1]
        if 'at' in l:
            p['peak'] = l['at']
        if l.get('id') is not None:
            pts[l['id']] = p
    cam = vis.get('camera')
    if isinstance(cam, dict):
        pts['camera'] = {f'key:{i}': k.get('at') for i, k in enumerate(cam.get('keys') or []) if 'at' in k}
    return pts


class Cycle(Exception):
    pass


class Dangling(Exception):
    pass


class NoTerm(Exception):
    pass


class OtherBeat(Exception):
    pass


class UnitResolver:
    """Generic resolver of one unit: beat opens from audio, event points by memoised DFS."""
    def __init__(self, unit, audio, stds, carry):
        self.ids = [b['id'] for b in unit.get('beats', [])]
        self.audio, self.stds, self.carry = audio, stds, carry
        self.open, t = {}, 0.0
        for bid in self.ids:
            self.open[bid] = t
            A = audio.get(bid)
            t += ((A.dur or 0.0) + (A.pause_after or 0.0)) if A else 0.0
        self.points = {b['id']: beat_points(b.get('visual') or {}) for b in unit.get('beats', [])}
        self.memo, self.path = {}, []

    def set_beat(self, bid, vis):
        self.points[bid] = beat_points(vis)
        self.memo = {}

    def off(self, v):
        o = v.get('off', 0.0) if isinstance(v, dict) else 0.0
        if isinstance(o, str):
            return self.stds.get(o[4:], 0.0)
        return float(o) if isinstance(o, (int, float)) and not isinstance(o, bool) else 0.0

    def owner_beat(self, bid, node):
        """Beat whose definition a ref to `node` made from `bid` resolves to (own beat or carry span)."""
        if node in self.points.get(bid, {}):
            return bid
        i = self.ids.index(bid)
        for c in self.carry:
            if c.get('node') == node and c.get('from') in self.ids and c.get('until') in self.ids:
                fi, ui = self.ids.index(c['from']), self.ids.index(c['until'])
                if fi <= i <= ui and node in self.points.get(c['from'], {}):
                    return c['from']
        if any(node in self.points.get(o, {}) for o in self.ids):
            raise OtherBeat(node)
        raise Dangling(node)

    def expr(self, bid, v):
        A, o = self.audio.get(bid), self.open[bid]
        if v == 'carry' or v is None:
            raise NoTerm(v)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return o + v
        if 'word' in v:
            on, en = A.words[v['word']]
            return o + (en if v.get('edge') == 'end' else on) + self.off(v)
        if 'voice_end' in v:
            base = o + (A.voice_end or 0.0)
            if 'off' in v:
                return base + self.off(v)
            ve = v['voice_end']
            return base + (ve if isinstance(ve, (int, float)) and not isinstance(ve, bool) else 0.0)
        if 'ref' in v:
            node, pt = v['ref'].rsplit('.', 1)
            return self.point(self.owner_beat(bid, node), node, pt) + self.off(v)
        raise NoTerm(v)

    def point(self, bid, node, pt):
        key = (bid, node, pt)
        if key in self.memo:
            return self.memo[key]
        if key in self.path:
            loop = self.path[self.path.index(key):] + [key]
            raise Cycle(' -> '.join(f'{n}.{p}' for _, n, p in loop))
        pts = self.points.get(bid, {}).get(node)
        if pts is None or pt not in pts:
            raise Dangling(f'{node}.{pt}')
        self.path.append(key)
        try:
            val = self.expr(bid, pts[pt])
        finally:
            self.path.pop()
        self.memo[key] = val
        return val


def resolve_beat(R, bid, vis, ctx, where):
    """Resolve every event point of one (possibly variant-merged) beat visual; report chain faults."""
    R.set_beat(bid, vis)
    out = {}
    A = R.audio.get(bid)
    for node, pts in R.points[bid].items():
        for pt, v in pts.items():
            if v == 'carry':
                continue
            w = f'{where}: {node}.{pt}'
            R.path = []
            try:
                t = R.point(bid, node, pt)
            except Cycle as e:
                ctx.E.append(f'{w}: timing chain CYCLE {e}')
                continue
            except OtherBeat as e:
                ctx.E.append(f'{w}: ref to {e} in ANOTHER beat (refs stay inside the beat or a declared '
                             f'unit carry span)')
                continue
            except Dangling as e:
                ctx.E.append(f'{w}: DANGLING ref {e} (no such node/point in this beat or its carry)')
                continue
            except NoTerm:
                ctx.E.append(f'{w}: chain does not terminate at an audio word / beat open / voice end '
                             f'(it ends in "carry" or nothing)')
                continue
            except (KeyError, TypeError, AttributeError):
                continue   # malformed expression; already reported by check_expr
            local = t - R.open[bid]
            out[f'{node}.{pt}'] = round(local, 4)
            if isinstance(v, dict) and A is not None and A.dur is not None \
                    and not (-EPS <= local <= A.dur + EPS):
                ctx.E.append(f'{w}: resolves to {local:.3f}, outside the beat [0, {A.dur:.3f}]')
    return out


def scan_abs(o, where, ctx):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ABS_KEYS:
                ctx.E.append(f'{where}: "{k}" is a stored/absolute time key (film time is derived only)')
            if k == 'variants':
                continue  # variants scanned per option
            scan_abs(v, f'{where}.{k}', ctx)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            scan_abs(v, f'{where}[{i}]', ctx)


def check_beat_visual(u, b, vis, registry, carry_ok, ctx, label, R, resolved):
    bid = b['id']
    A = R.audio.get(bid)
    where = label
    if not vis.get('src'):
        ctx.E.append(f'{where}: visual has no src (PDF panel + narration line)')
    scan_abs({k: v for k, v in vis.items() if k != 'variants'}, where, ctx)
    # background: exactly one
    bg = vis.get('background')
    bg_layers = [l for l in vis.get('layers', []) or [] if l.get('role') == 'background']
    if isinstance(bg, list):
        ctx.E.append(f'{where}: background must be ONE object, got a list of {len(bg)}')
    elif bg is None and not bg_layers:
        ctx.E.append(f'{where}: no background (void first; every beat names its base scene)')
    if (bg is not None and bg_layers) or len(bg_layers) > 1:
        ctx.E.append(f'{where}: two backgrounds in one beat')
    if isinstance(bg, dict):
        if not bg.get('src'):
            ctx.E.append(f'{where}.background: no src')
        if bg.get('asset') not in registry:
            ctx.E.append(f'{where}.background: unknown asset id {bg.get("asset")!r}')
    # camera
    cam = vis.get('camera')
    if cam is not None:
        keys = cam.get('keys')
        if not cam.get('src'):
            ctx.E.append(f'{where}.camera: no src')
        if not keys:
            ctx.E.append(f'{where}.camera: no beat-local keys (a camera move is keys at anchored times)')
        for i, k in enumerate(keys or []):
            if 'at' not in k:
                ctx.E.append(f'{where}.camera.keys[{i}]: no "at" (time expression)')
            else:
                check_expr(k['at'], A, ctx, f'{where}.camera.keys[{i}].at')
        if cam.get('move') and cam['move'] not in MOVES:
            ctx.E.append(f'{where}.camera: move {cam["move"]!r} not in {sorted(MOVES)}')
    # layers
    last_rank = -1
    for i, l in enumerate(vis.get('layers', []) or []):
        lw = f'{where}.layers[{i}:{l.get("id")}]'
        role = l.get('role')
        if role not in ROLE_RANK:
            ctx.E.append(f'{lw}: role {role!r} not in {list(ROLE_RANK)}')
        else:
            if ROLE_RANK[role] < last_rank:
                ctx.E.append(f'{lw}: role {role} listed after a higher layer '
                             f'(order background->environment->element->motion->pulse)')
            last_rank = max(last_rank, ROLE_RANK[role])
        if not l.get('src'):
            ctx.E.append(f'{lw}: no src')
        if l.get('asset') is not None and l['asset'] not in registry:
            ctx.E.append(f'{lw}: unknown asset id {l["asset"]!r} (not in unit/global registry)')
        t = l.get('time')
        if not (isinstance(t, list) and len(t) == 2):
            ctx.E.append(f'{lw}: time must be [in, out] (explicit end; no endless layers)')
        else:
            check_expr(t[0], A, ctx, f'{lw}.time[0]')
            if t[1] == 'carry':
                if l.get('id') not in carry_ok:
                    ctx.E.append(f'{lw}: outlives its beat ("carry") but is not declared in unit.visual.carry')
            elif isinstance(t[1], (int, float)) and not isinstance(t[1], bool) and A is not None \
                    and A.dur is not None and t[1] > A.dur + EPS:
                ctx.E.append(f'{lw}: element outlives its beat ({t[1]} > {A.dur:.3f}); end it in-beat or '
                             f'mark time[1] "carry" + declare it in unit.visual.carry')
            else:
                check_expr(t[1], A, ctx, f'{lw}.time[1]')
        for ek in ('entry', 'exit'):
            e = l.get(ek)
            if e is not None and e.get('kind') not in ENTRY:
                ctx.E.append(f'{lw}.{ek}: kind {e.get("kind")!r} not in {sorted(ENTRY)}')
        at = l.get('at')
        if role == 'pulse' and not (isinstance(at, dict) and 'word' in at):
            ctx.E.append(f'{lw}: pulse must anchor to a word id ("at": {{"word": ...}})')
        elif 'at' in l:
            check_expr(l['at'], A, ctx, f'{lw}.at')
        if role in ('element', 'motion') and not l.get('why'):
            ctx.W.append(f'{lw}: no "why" (choreography rationale)')
    # resolve the timing chain of this beat (refs, cycles, termination, in-beat)
    resolved[label] = resolve_beat(R, bid, vis, ctx, where)
    # choreography metadata
    ch = vis.get('choreography')
    if ch is not None:
        if not ch.get('src'):
            ctx.E.append(f'{where}.choreography: no src')
        if not ch.get('why'):
            ctx.E.append(f'{where}.choreography: no why')
    # variants
    variants = vis.get('variants')
    if variants:
        if vis.get('active_variant') not in variants:
            ctx.E.append(f'{where}: active_variant {vis.get("active_variant")!r} not among variants')
        ends = {}
        for vn, opt in variants.items():
            if 'end_state' not in opt:
                ctx.E.append(f'{where}.variants.{vn}: no end_state (rejoin contract)')
            else:
                ends[vn] = opt['end_state']
            inh = opt.get('inherits')
            if inh is not None and inh not in variants:
                ctx.E.append(f'{where}.variants.{vn}: inherits unknown variant {inh!r}')
            merged = merge(variants, vn, set())
            if merged is None:
                ctx.E.append(f'{where}.variants.{vn}: inherits cycle')
                continue
            sub = {k: v for k, v in vis.items() if k not in ('variants', 'active_variant')}
            sub.update({k: v for k, v in merged.items() if k not in ('inherits', 'end_state', 'label')})
            sub.setdefault('src', vis.get('src'))
            check_beat_visual(u, b, sub, registry, carry_ok, ctx, f'{where}.variants.{vn}', R, resolved)
        R.set_beat(bid, vis)
        if len({json.dumps(e, sort_keys=True) for e in ends.values()}) > 1:
            ctx.E.append(f'{where}: variants end in different end_state (rejoin pop)')


def merge(variants, vn, seen):
    if vn in seen:
        return None
    seen.add(vn)
    opt = variants.get(vn, {})
    base = {}
    if opt.get('inherits') in variants:
        base = merge(variants, opt['inherits'], seen)
        if base is None:
            return None
    out = copy.deepcopy(base)
    out.update({k: v for k, v in opt.items()})   # replace per key (named, no array append)
    return out


def validate(doc, beat_audio=None, global_assets=None, stds=None, take_root=None, want_resolved=False):
    """doc = {"schema": "visual-compartments/2", "units": [{id, visual, beats:[{id, audio, visual}]}]}"""
    ctx = Ctx(load_standards() if stds is None else stds)
    resolved = {}
    schema = doc.get('schema')
    if schema not in SCHEMAS:
        ctx.E.append('root: schema must be "visual-compartments/2" (or legacy /1)')
    elif schema.endswith('/1'):
        ctx.W.append('root: visual-compartments/1; upgrade to /2 (audio subcompartment + std offsets)')
    scan_abs({k: v for k, v in doc.items() if k != 'units'}, 'root', ctx)
    prev_out = None
    all_ids = []
    for u in doc.get('units', []):
        uv = u.get('visual') or {}
        uw = f'unit {u.get("id")}'
        audio = {}
        for b in u.get('beats', []):
            bid = b['id']
            if b.get('audio') is not None:
                audio[bid] = audio_from_block(bid, b['audio'], ctx, f'{uw} beat {bid}.audio', take_root)
            elif beat_audio and bid in beat_audio:
                t = beat_audio[bid]
                audio[bid] = t if isinstance(t, Audio) else audio_from_tuple(t)
            else:
                audio[bid] = audio_from_onsets(bid)
                if schema == 'visual-compartments/2' and audio[bid] is not None:
                    ctx.W.append(f'{uw} beat {bid}: no audio subcompartment; word table read from the external '
                                 f'onset file (no take sha); add beat.audio')
        ids = [b['id'] for b in u.get('beats', [])]
        all_ids += ids
        if not uv.get('src'):
            ctx.E.append(f'{uw}.visual: no src')
        if uv.get('material') not in MATERIALS:
            ctx.E.append(f'{uw}.visual: material {uv.get("material")!r} not in {sorted(MATERIALS)}')
        registry = set((global_assets or {}).keys()) | set((uv.get('assets') or {}).keys())
        for aid, a in (uv.get('assets') or {}).items():
            if not a.get('path') or not a.get('sha256'):
                ctx.E.append(f'{uw}.visual.assets.{aid}: needs path + sha256 (measured, never typed)')
        cin = {c['node']: c.get('state') for c in uv.get('carry_in', []) or []}
        if prev_out is not None and cin != prev_out:
            ctx.E.append(f'{uw}: carry_in {sorted(cin)} != previous unit carry_out {sorted(prev_out)} '
                         f'(objects must arrive in the state the last unit left them)')
        prev_out = {c['node']: c.get('state') for c in uv.get('carry_out', []) or []}
        for c in uv.get('carry_out', []) or []:
            if 'state' not in c:
                ctx.E.append(f'{uw}.carry_out {c.get("node")}: no state (end_state contract)')
        carry_ok = set()
        for c in uv.get('carry', []) or []:
            cw = f'{uw}.carry {c.get("node")}'
            fr, un = c.get('from'), c.get('until')
            if fr not in ids or un not in ids:
                ctx.E.append(f'{cw}: from/until must be beats of this unit ({fr}, {un})')
            elif ids.index(un) <= ids.index(fr):
                ctx.E.append(f'{cw}: until {un} is not after from {fr}')
            if not c.get('src'):
                ctx.E.append(f'{cw}: no src')
            carry_ok.add(c.get('node'))
            if un in ids:
                ub = u['beats'][ids.index(un)].get('visual') or {}
                if not any(l.get('id') == c.get('node') for l in ub.get('layers', []) or []):
                    ctx.E.append(f'{cw}: until beat {un} has no layer {c.get("node")} that ends it')
        for i, n in enumerate(uv.get('nodes', []) or []):
            nw = f'{uw}.nodes[{i}:{n.get("id")}]'
            t = n.get('time')
            if not n.get('src'):
                ctx.E.append(f'{nw}: no src')
            if not (isinstance(t, list) and len(t) == 2 and all(
                    isinstance(x, list) and len(x) == 2 and isinstance(x[0], str) and x[0].startswith('@')
                    for x in t)):
                ctx.E.append(f'{nw}: unit-level span must be [["@Bxxx", off], ["@Byyy", off]]')
            else:
                for x in t:
                    if x[0][1:] not in ids:
                        ctx.E.append(f'{nw}: anchor {x[0]} not a beat of this unit')
        scan_abs({k: v for k, v in uv.items() if k not in ('assets', 'nodes')}, f'{uw}.visual', ctx)
        R = UnitResolver(u, audio, ctx.stds, uv.get('carry', []) or [])
        for b in u.get('beats', []):
            vis = b.get('visual')
            if vis is None:
                ctx.E.append(f'{uw} beat {b["id"]}: no visual compartment')
                continue
            check_beat_visual(u, b, vis, registry, carry_ok, ctx, f'{uw} beat {b["id"]}', R, resolved)
    resolve_srcs(doc, ctx)
    dup = {x for x in all_ids if all_ids.count(x) > 1}
    if dup:
        ctx.E.append(f'root: beat ids defined twice {sorted(dup)}')
    if want_resolved:
        return ctx.E, ctx.W, resolved
    return ctx.E, ctx.W


# ---------------------------------------------------------------- src resolution (51605)
PDF_RE = re.compile(r'(?:(unit-\d+)\s+)?PDF\s+v(\d+[a-z]?)\s+'
                    r'((?:P\d+(?:\s*-\s*P?\d+)?)(?:\s*,\s*P\d+(?:\s*-\s*P?\d+)?)*)')
FILE_RE = re.compile(r'([\w./-]+\.(?:md|json|py|txt))(?:#([\w.-]+))?')
STEM_RE = re.compile(r'\b([A-Z][A-Z0-9_]*_v\d+[a-z]?)\b')
ANCHOR_AFTER_RE = re.compile(r'^\s*:?\s*(B\d{3}(?:\.\d+)?)\b')
_file_text, _desc_panels = {}, {}


def _find_file(ref, unit_id):
    """Resolve a src file reference to a real path, or None. Paths are repo-relative
    (plans/...) or bare basenames searched in the context dirs (unit dir first)."""
    roots = [os.path.join(CONTEXT_ROOT, '..', '..'), os.path.join(CONTEXT_ROOT, '..'), CONTEXT_ROOT]
    if '/' in ref:
        for r in roots:
            cand = os.path.normpath(os.path.join(r, ref))
            if os.path.isfile(cand):
                return cand
        return None
    dirs = [os.path.join(CONTEXT_ROOT, 'units', unit_id or ''), CONTEXT_ROOT,
            os.path.join(CONTEXT_ROOT, 'units'), os.path.join(CONTEXT_ROOT, '..'),
            os.path.join(CONTEXT_ROOT, '..', 'knowledge'),
            os.path.join(CONTEXT_ROOT, '..', 'playbooks'), os.path.join(CONTEXT_ROOT, '..', 'hq')]
    for d in dirs:
        cand = os.path.join(d, ref)
        if os.path.isfile(cand):
            return cand
    units = os.path.join(CONTEXT_ROOT, 'units')  # split-beat src may point at the next unit
    if os.path.isdir(units):
        for sub in sorted(os.listdir(units)):
            cand = os.path.join(units, sub, ref)
            if os.path.isfile(cand):
                return cand
    return None


def _anchor_in(path, anchor):
    if path not in _file_text:
        try:
            _file_text[path] = open(path, encoding='utf-8', errors='replace').read()
        except OSError:
            _file_text[path] = ''
    return re.search(r'\b' + re.escape(anchor) + r'\b', _file_text[path]) is not None


def _panels(unit_id, ver):
    key = (unit_id, ver)
    if key not in _desc_panels:
        p = os.path.join(CONTEXT_ROOT, 'units', unit_id or '', f'desc_v{ver}.json')
        if not os.path.isfile(p):
            _desc_panels[key] = None
        else:
            try:
                _desc_panels[key] = {int(x['panel']) for x in json.load(open(p)).get('panels', [])}
            except Exception:
                _desc_panels[key] = None
    return _desc_panels[key]


def resolve_one_src(src, unit_id):
    """-> (errors, n_refs). Copies the live src formats of visual/unit-05.visual.json (L-802)."""
    errs, refs, covered = [], 0, []
    for m in PDF_RE.finditer(src):
        refs += 1
        covered.append(m.span())
        unit, ver = m.group(1) or unit_id, m.group(2)
        panels = _panels(unit, ver)
        if panels is None:
            errs.append(f'src {src!r}: no desc_v{ver}.json for {unit} '
                        f'(plans/context/units/{unit}/desc_v{ver}.json does not exist)')
            continue
        for part in m.group(3).split(','):
            nums = [int(x) for x in re.findall(r'\d+', part)]
            want = range(nums[0], nums[1] + 1) if len(nums) == 2 else nums
            for n in want:
                if n not in panels:
                    errs.append(f'src {src!r}: panel P{n} not in {unit} desc_v{ver}.json '
                                f'({len(panels)} panels)')
    for m in FILE_RE.finditer(src):
        refs += 1
        covered.append(m.span())
        ref, anchor = m.group(1), m.group(2)
        if anchor is None:
            am = ANCHOR_AFTER_RE.match(src[m.end():])
            anchor = am.group(1) if am else None
        path = _find_file(ref, unit_id)
        if path is None:
            errs.append(f'src {src!r}: file {ref} does not exist')
        elif anchor and not _anchor_in(path, anchor):
            errs.append(f'src {src!r}: anchor {anchor} not in {ref}')
    for m in STEM_RE.finditer(src):
        if any(a <= m.start() < b for a, b in covered):
            continue
        refs += 1
        ref = m.group(1) + '.md'
        am = ANCHOR_AFTER_RE.match(src[m.end():])
        anchor = am.group(1) if am else None
        path = _find_file(ref, unit_id)
        if path is None:
            errs.append(f'src {src!r}: file {ref} does not exist')
        elif anchor and not _anchor_in(path, anchor):
            errs.append(f'src {src!r}: anchor {anchor} not in {ref}')
    return errs, refs


def resolve_srcs(doc, ctx):
    """Walk every src in the doc once; identical broken srcs report once with a count."""
    found = {}

    def walk(o, where, unit_id):
        if isinstance(o, dict):
            uid = o.get('id') if isinstance(o.get('id'), str) and o['id'].startswith('unit-') else unit_id
            for k, v in o.items():
                if k == 'src' and isinstance(v, str) and v:
                    errs, refs = resolve_one_src(v, uid)
                    if refs == 0:
                        ctx.W.append(f'{where}.src: {v!r} has no resolvable reference '
                                     f'(prose only; cite a file, #anchor or PDF panel)')
                    for e in errs:
                        found.setdefault(e, []).append(where)
                else:
                    walk(v, f'{where}.{k}', uid)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                label = v.get('id') if isinstance(v, dict) and v.get('id') else i
                walk(v, f'{where}[{label}]', unit_id)

    walk(doc, 'root', None)
    for e, wheres in found.items():
        extra = f' (x{len(wheres)})' if len(wheres) > 1 else ''
        ctx.E.append(f'{wheres[0]}: {e}{extra}')


# ---------------------------------------------------------------- selftest
TEST_SHA = 'a' * 64
TEST_STDS = {'pulse-peak-lead': -0.02, 'land-on-word': -0.02, 'cut-on-word': 0.0,
             'anticipate-lead': -0.25, 'follow-through-gap': 0.3, 'camera-settle-before-word': -0.1}


def b049_audio():
    """Audio subcompartment = the time source: take + sha + word table generated from that take."""
    return {"take": "assets/audio/voice/test/B049_ravi.wav", "take_sha256": TEST_SHA, "take_dur_s": 8.55,
            "lead_s": 0.25, "tail_s": 0.2, "pause_after_s": 0.0,
            "transcript": "Remember this photograph? ...",
            "words": {"take_sha256": TEST_SHA, "method": "faster-whisper word timestamps",
                      "items": [{"id": f"B049.w{i:02d}", "w": f"w{i}", "t0": round(0.3 * (i - 1), 3),
                                 "t1": round(0.3 * (i - 1) + 0.25, 3)} for i in range(1, 20)]}}


def good_doc():
    return {
        "schema": "visual-compartments/2",
        "units": [{
            "id": "unit-05",
            "visual": {
                "src": "plans/context/units/unit-05/CHOREOGRAPHY_v7.md",
                "grammar": "plans/context/units/VISUAL_GRAMMAR_STANDARD.md",
                "material": "wire",
                "camera_rig": {"lens_mm": 35, "default_move": "push"},
                "assets": {
                    "computer-void": {"path": "assets/computer/void.png", "sha256": "afc5c7a8"},
                    "arrow-set-boats": {"path": "assets/computer/arrows-boats.glb", "sha256": "0000aaaa"}},
                "carry_in": [{"node": "kept-photos", "state": {"visible": True}}],
                "carry": [{"node": "arrow-set-boats", "from": "B049", "until": "B050",
                           "src": "unit-05 CHOREOGRAPHY_v7 persist: same arrow set B049-B056"}],
                "carry_out": [{"node": "marker", "state": {"visible": True}}],
                "nodes": [{"id": "boatness-tag", "time": [["@B049", 1.0], ["@B050", 2.0]],
                           "src": "unit-05 PDF v7 P134"}]},
            "beats": [
                {"id": "B049", "audio": b049_audio(), "visual": {
                    "src": "unit-05 PDF v7 P101 + VISUAL_NARRATION_v7 B049",
                    "background": {"asset": "computer-void", "src": "LAYER1_BACKGROUND.md unit 5"},
                    "camera": {"move": "push", "src": "unit-05 PDF v7 P101",
                               "keys": [{"at": 0.0, "pose": "top-down"},
                                        {"at": {"word": "B049.w03", "off": "std:camera-settle-before-word"},
                                         "pose": "low-oblique"}]},
                    "choreography": {"idea": "first print's arrows come out",
                                     "why": "object turns into its abstraction",
                                     "src": "VISUAL_GRAMMAR_STANDARD.md"},
                    "layers": [
                        {"id": "arrow-set-boats", "role": "element", "asset": "arrow-set-boats",
                         "time": [{"word": "B049.w05", "off": "std:anticipate-lead"}, "carry"],
                         "entry": {"kind": "extract"}, "why": "arrows lifted from the photo",
                         "src": "unit-05 PDF v7 P101"},
                        {"id": "flip-glow", "role": "motion",
                         "time": [{"ref": "camera.key:1", "off": "std:follow-through-gap"},
                                  {"word": "B049.w09", "off": "std:land-on-word"}],
                         "why": "glow follows the camera settling (event-to-event chain)",
                         "src": "unit-05 PDF v7 P101"},
                        {"id": "pulse-canoe", "role": "pulse",
                         "at": {"word": "B049.w05", "off": "std:pulse-peak-lead"},
                         "time": [{"word": "B049.w05", "off": "std:pulse-peak-lead"}, 7.0], "src": "pulse rule"}],
                    "active_variant": "A",
                    "variants": {"A": {"end_state": {"camera": "low-oblique"}},
                                 "B": {"inherits": "A", "camera": {"move": "orbit", "src": "alt",
                                       "keys": [{"at": 0.5, "pose": "3/4"}, {"at": 1.4, "pose": "low-oblique"}]},
                                       "end_state": {"camera": "low-oblique"}}}}},
                {"id": "B050", "visual": {
                    "src": "unit-05 PDF v7 P108",
                    "background": {"asset": "computer-void", "src": "LAYER1_BACKGROUND.md unit 5"},
                    "layers": [{"id": "arrow-set-boats", "role": "element", "asset": "arrow-set-boats",
                                "time": [0.0, 6.0], "exit": {"kind": "fade"}, "why": "ends here",
                                "src": "unit-05 PDF v7 P108"}]}}]}]}


TEST_AUDIO = {"B049": (9.0, {f"B049.w{i:02d}" for i in range(1, 20)}),
              "B050": (6.6, {f"B050.w{i:02d}" for i in range(1, 20)})}


def plant(name, fn):
    d = good_doc()
    fn(d)
    return name, d


def u5(d): return d['units'][0]
def b(d, i): return d['units'][0]['beats'][i]['visual']
def a(d, i): return d['units'][0]['beats'][i]['audio']


def _late_tag(d):
    b(d, 1)['layers'].append({"id": "late-tag", "role": "motion", "why": "x", "src": "x",
                              "time": [{"ref": "pulse-canoe.peak", "off": 0.1}, 5.0]})


PLANTS = [
    # ---- v1 (23)
    plant('absolute film time in a layer', lambda d: b(d, 1)['layers'][0].update(time=[346.3, 352.0])),
    plant('stored start key in a layer', lambda d: b(d, 1)['layers'][0].update(start=346.3)),
    plant('missing src on a layer', lambda d: b(d, 1)['layers'][0].pop('src')),
    plant('missing src on the beat visual', lambda d: b(d, 1).pop('src')),
    plant('element outlives its beat without carry_over', lambda d: b(d, 1)['layers'][0].update(time=[0.0, 9.5])),
    plant('"carry" layer not declared in unit carry', lambda d: u5(d)['visual'].update(carry=[])),
    plant('unknown asset id', lambda d: b(d, 1)['layers'][0].update(asset='arrow-set-houses')),
    plant('variant without end_state', lambda d: b(d, 0)['variants']['B'].pop('end_state')),
    plant('variant end_state differs (rejoin pop)',
          lambda d: b(d, 0)['variants']['B'].update(end_state={"camera": "wide"})),
    plant('variant inherits unknown', lambda d: b(d, 0)['variants']['B'].update(inherits='Z')),
    plant('word id not in this beat\'s word table',
          lambda d: b(d, 0)['camera']['keys'][1].update(at={"word": "B050.w03"})),
    plant('camera without beat-local keys', lambda d: b(d, 0)['camera'].update(keys=[])),
    plant('camera key in film seconds',
          lambda d: b(d, 0)['camera']['keys'].__setitem__(0, {"at": 335.0, "pose": "x"})),
    plant('two backgrounds in one beat', lambda d: b(d, 1)['layers'].insert(0, {
        "id": "bg2", "role": "background", "asset": "computer-void", "time": [0, 6], "src": "x"})),
    plant('no background', lambda d: b(d, 1).pop('background')),
    plant('layer order broken (pulse before element)', lambda d: b(d, 0)['layers'].reverse()),
    plant('pulse on bare seconds', lambda d: b(d, 0)['layers'][2].update(at=3.0)),
    plant('carry_in != previous carry_out', lambda d: d['units'].insert(0, {
        "id": "unit-04", "visual": {"src": "x", "material": "solid3d", "carry_out": [
            {"node": "kept-photos", "state": {"visible": False}}]}, "beats": []})),
    plant('unit span anchored in seconds', lambda d: u5(d)['visual']['nodes'][0].update(time=[340.0, 345.0])),
    plant('wrapper offset in a beat', lambda d: b(d, 1).update(offset=16.0)),
    plant('asset without sha256', lambda d: u5(d)['visual']['assets']['computer-void'].pop('sha256')),
    plant('carry until-beat never ends the node', lambda d: b(d, 1)['layers'][0].update(id='other')),
    plant('material not in progression', lambda d: u5(d)['visual'].update(material='plastic')),
    # ---- v2 timing chain (Hadi 2026-12-14 13:34)
    plant('timing chain cycle (flip-glow.start <-> pulse-canoe.start)', lambda d: (
        b(d, 0)['layers'][1].update(time=[{"ref": "pulse-canoe.start", "off": 0.1}, 5.0]),
        b(d, 0)['layers'][2].update(time=[{"ref": "flip-glow.start", "off": 0.1}, 7.0]))),
    plant('dangling ref (node does not exist)', lambda d: b(d, 0)['layers'][1].update(
        time=[{"ref": "ghost-node.end", "off": "std:follow-through-gap"}, 5.0])),
    plant('ref to a node in another beat (not carried)', _late_tag),
    plant('word table made from a different take (sha mismatch)',
          lambda d: a(d, 0)['words'].update(take_sha256='b' * 64)),
    plant('unknown named standard', lambda d: b(d, 0)['layers'][2]['at'].update(off='std:pulse-peak-lead-typo')),
    plant('chain does not reach audio (ends in "carry")', lambda d: b(d, 0)['layers'][1].update(
        time=[{"ref": "arrow-set-boats.end", "off": 0.3}, 5.0])),
    plant('audio subcompartment without take sha', lambda d: a(d, 0).pop('take_sha256')),
    plant('ref chain resolves outside the beat', lambda d: b(d, 0)['layers'][1].update(
        time=[{"ref": "camera.key:1", "off": 30.0}, {"word": "B049.w09", "off": "std:land-on-word"}])),
    # ---- src resolution (51605; formats copied from live visual/unit-05.visual.json, L-802)
    plant('src typo\'d path', lambda d: u5(d)['visual'].update(
        src='plans/context/units/unit-05/CHOREOGRAPY_v7.md')),
    plant('src missing PDF panel', lambda d: b(d, 0)['layers'][0].update(
        src='unit-05 PDF v7 P999 + CHOREOGRAPHY_v7 B049')),
    plant('src missing panel in a range/list', lambda d: b(d, 0).update(
        src='unit-05 PDF v7 P101-P103, P999 + CHOREOGRAPHY_v7 B049')),
    plant('src PDF version with no desc file', lambda d: b(d, 1).update(src='unit-05 PDF v9 P108')),
    plant('src missing #Bxxx anchor', lambda d: b(d, 0).update(
        src='unit-05 PDF v7 P101 + VISUAL_NARRATION_v7.md#B999')),
    plant('src missing bare-stem anchor', lambda d: b(d, 0)['camera'].update(src='CHOREOGRAPHY_v7 B999')),
    plant('src typo\'d bare filename', lambda d: b(d, 0)['background'].update(
        src='LAYER1_BACKGROUNDD.md unit 5 (B049-B056 computer void)')),
]


def selftest():
    ok = True
    kw = dict(stds=TEST_STDS, take_root='/nonexistent', want_resolved=True)
    e, w, res = validate(good_doc(), TEST_AUDIO, **kw)
    print(f'{"PASSED " if not e else "FAILED "} good unit-05 sample: {len(e)} errors {e[:3]}')
    ok &= not e
    r = res.get('unit unit-05 beat B049', {})
    # camera.key:1 = w03 (0.25 + 0.6) - 0.1 = 0.75; flip-glow.start = 0.75 + 0.3 = 1.05; pulse = 1.45 - 0.02
    chain_ok = abs(r.get('flip-glow.start', -9) - 1.05) < 1e-6 and abs(r.get('pulse-canoe.peak', -9) - 1.43) < 1e-6
    print(f'{"PASSED " if chain_ok else "FAILED "} chain resolution: camera.key:1={r.get("camera.key:1")} '
          f'flip-glow.start={r.get("flip-glow.start")} pulse-canoe.peak={r.get("pulse-canoe.peak")}')
    ok &= chain_ok
    d2 = good_doc()
    for it in a(d2, 0)['words']['items']:
        it['t0'] = round(it['t0'] + 0.5, 3)
        it['t1'] = round(it['t1'] + 0.5, 3)
    e2, _, res2 = validate(d2, TEST_AUDIO, **kw)
    r2 = res2.get('unit unit-05 beat B049', {})
    swap_ok = not e2 and abs(r2.get('flip-glow.start', -9) - r.get('flip-glow.start', 0) - 0.5) < 1e-6
    print(f'{"PASSED " if swap_ok else "FAILED "} audio swap re-times chained visuals: flip-glow.start '
          f'{r.get("flip-glow.start")} -> {r2.get("flip-glow.start")} (word table +0.5 s, no visual edit)')
    ok &= swap_ok
    kw3 = dict(kw, stds=dict(TEST_STDS, **{'pulse-peak-lead': -0.05}))
    _, _, res3 = validate(good_doc(), TEST_AUDIO, **kw3)
    p3 = res3['unit unit-05 beat B049']['pulse-canoe.peak']
    std_ok = abs(p3 - (r['pulse-canoe.peak'] - 0.03)) < 1e-6
    print(f'{"PASSED " if std_ok else "FAILED "} one standard edit re-times its events: pulse-canoe.peak '
          f'{r.get("pulse-canoe.peak")} -> {p3}')
    ok &= std_ok
    refused = 0
    for name, d in PLANTS:
        e, _ = validate(d, TEST_AUDIO, stds=TEST_STDS, take_root='/nonexistent')
        print(f'{"REFUSED" if e else "MISSED "} {name}: {e[0] if e else "-"}')
        ok &= bool(e)
        refused += bool(e)
    print(f'{"OK" if ok else "FAIL"}: good sample passes, chain/swap/std checks pass, '
          f'{refused}/{len(PLANTS)} planted bad samples refused')
    return 0 if ok else 1


def main(argv):
    if not argv or argv[0] == '--selftest':
        return selftest()
    show = argv[0] == '--resolve'
    if show:
        argv = argv[1:]
    bad = 0
    for p in argv:
        e, w, res = validate(json.load(open(p)), want_resolved=True)
        print(f'{p}: {len(e)} errors, {len(w)} warnings')
        for x in e:
            print('  ERROR', x)
        for x in w[:20]:
            print('  WARN ', x)
        if show:
            for k, v in res.items():
                print(f'  {k}: {json.dumps(v)}')
        bad |= bool(e)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
