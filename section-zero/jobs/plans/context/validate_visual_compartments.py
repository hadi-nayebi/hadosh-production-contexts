#!/usr/bin/env python3
"""Validator for the VISUAL layer compartments (visual-compartments/1).

Spec + rationale: plans/context/VISUAL_COMPARTMENTS.md (Hadi 2026-12-14 13:13 EST:
compartmentalize the visual layer the way the audio layer was compartmentalized).

Same principle as tools/validate_compartments.py (audio/timing, red-team classes 1-32):
the wrong state must be unwritable or refused by a deterministic ERROR, proven by a
planted bad case. This file checks the visual block of each unit/beat compartment:

  unit.visual  = grammar/material/camera-rig defaults, asset registry, carry_in/carry_out
                 contract with the neighbouring units, cross-beat spans (anchored to beats)
  beat.visual  = exactly one background, camera with beat-local keys, ordered layers
                 (background -> environment -> element -> motion -> pulse), choreography
                 metadata, A/B variants with end_state, src on everything

Inputs it derives (never reads from the document): beat duration and the beat's word table,
both from the audio layer (plans/context/audio/onsets/<beat>.json: beat_end-beat_start, word ids).

Usage:
  python3 plans/context/validate_visual_compartments.py <visual.json> [...]   # exit 1 on ERROR
  python3 plans/context/validate_visual_compartments.py --selftest
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ONSETS = os.path.join(HERE, 'audio', 'onsets')

ROLE_RANK = {'background': 0, 'environment': 1, 'element': 2, 'motion': 3, 'pulse': 4}
MATERIALS = {'sticker', 'solid3d', 'glass', 'wire'}            # MATERIAL_PROGRESSION.md
MOVES = {'push', 'pull', 'orbit', 'hold', 'ride', 'pan', 'tilt', 'rise', 'drop', 'cut'}
ENTRY = {'fade', 'grow', 'draw', 'extract', 'slide', 'pop', 'morph', 'carry', 'cut'}
# any of these keys inside a visual block = an absolute/stored time (classes 2/21/25)
ABS_KEYS = {'start', 'end', 'start_s', 'end_s', 'film_s', 'at_s', 't_film', 'time_s',
            'duration_s', 'length_s', 'dur_s', 'offset', 'time_shift', 'timeShift', 'clock'}


def load_beat_audio(beat):
    """Derived inputs from the audio layer: (duration, word ids) or (None, None)."""
    p = os.path.join(ONSETS, beat + '.json')
    if not os.path.exists(p):
        return None, None
    d = json.load(open(p))
    dur = d['beat_end_film_s'] - d['beat_start_film_s']
    words = set()
    for c in d.get('clips', []):
        for v in (c.get('voices') or {}).values():
            for w in v.get('words', []) or []:
                words.add(w['id'])
    return dur, words


class Ctx:
    def __init__(self, beat_audio):
        self.E, self.W = [], []
        self.beat_audio = beat_audio  # beat -> (dur, words)


def is_time_value(v, dur, words, ctx, where):
    """A time is beat-local seconds in [0,dur], or {"word": id, "off": s}, or {"voice_end": s}."""
    if isinstance(v, bool):
        ctx.E.append(f'{where}: time value {v!r} is not a time')
        return
    if isinstance(v, (int, float)):
        if dur is not None and not (-0.001 <= v <= dur + 0.001):
            ctx.E.append(f'{where}: time {v} outside the beat [0, {dur:.3f}] '
                         f'(absolute film seconds or bleed; anchor across beats at unit level)')
        return
    if isinstance(v, dict) and 'word' in v:
        if words is None:
            ctx.E.append(f'{where}: word anchor {v["word"]} but the beat has no word table (silent beat)')
        elif v['word'] not in words:
            ctx.E.append(f'{where}: word anchor {v["word"]} not in this beat\'s word table')
        return
    if isinstance(v, dict) and 'voice_end' in v:
        if words is None:
            ctx.E.append(f'{where}: voice_end anchor in a beat with no voice')
        return
    ctx.E.append(f'{where}: time {v!r} is not beat-local seconds / word anchor / voice_end anchor')


def scan_abs(o, where, ctx):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ABS_KEYS:
                ctx.E.append(f'{where}: "{k}" is a stored/absolute time key (film time is derived only)')
            if k in ('variants',):
                continue  # variants scanned per option
            scan_abs(v, f'{where}.{k}', ctx)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            scan_abs(v, f'{where}[{i}]', ctx)


def check_beat_visual(u, b, vis, registry, carry_ok, ctx, label):
    bid = b['id']
    dur, words = ctx.beat_audio.get(bid, (None, None))
    where = f'{label}'
    if not vis.get('src'):
        ctx.E.append(f'{where}: visual has no src (PDF panel + narration line)')
    scan_abs({k: v for k, v in vis.items() if k != 'variants'}, where, ctx)
    # background: exactly one, first layer
    bg = vis.get('background')
    bg_layers = [l for l in vis.get('layers', []) or [] if l.get('role') == 'background']
    if isinstance(bg, list):
        ctx.E.append(f'{where}: background must be ONE object, got a list of {len(bg)}')
    elif bg is None and not bg_layers:
        ctx.E.append(f'{where}: no background (void first; every beat names its base scene)')
    if bg is not None and bg_layers or len(bg_layers) > 1:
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
            ctx.E.append(f'{where}.camera: no beat-local keys (a camera move is keys at local time/word anchors)')
        for i, k in enumerate(keys or []):
            if 'at' not in k:
                ctx.E.append(f'{where}.camera.keys[{i}]: no "at" (beat-local time or word anchor)')
            else:
                is_time_value(k['at'], dur, words, ctx, f'{where}.camera.keys[{i}].at')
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
                ctx.E.append(f'{lw}: role {role} listed after a higher layer (order background->environment->element->motion->pulse)')
            last_rank = max(last_rank, ROLE_RANK[role])
        if not l.get('src'):
            ctx.E.append(f'{lw}: no src')
        if l.get('asset') is not None and l['asset'] not in registry:
            ctx.E.append(f'{lw}: unknown asset id {l["asset"]!r} (not in unit/global registry)')
        t = l.get('time')
        if not (isinstance(t, list) and len(t) == 2):
            ctx.E.append(f'{lw}: time must be [in, out] beat-local (explicit end; no endless layers)')
        else:
            is_time_value(t[0], dur, words, ctx, f'{lw}.time[0]')
            if t[1] == 'carry':
                if l['id'] not in carry_ok:
                    ctx.E.append(f'{lw}: outlives its beat ("carry") but is not declared in unit.visual.carry')
            else:
                if isinstance(t[1], (int, float)) and not isinstance(t[1], bool) and dur is not None \
                        and t[1] > dur + 0.001:
                    ctx.E.append(f'{lw}: element outlives its beat ({t[1]} > {dur:.3f}); end it in-beat or '
                                 f'mark time[1] "carry" + declare it in unit.visual.carry')
                    continue
                is_time_value(t[1], dur, words, ctx, f'{lw}.time[1]')
        for ek in ('entry', 'exit'):
            e = l.get(ek)
            if e is not None and e.get('kind') not in ENTRY:
                ctx.E.append(f'{lw}.{ek}: kind {e.get("kind")!r} not in {sorted(ENTRY)}')
        at = l.get('at')
        if role == 'pulse' and not (isinstance(at, dict) and 'word' in at):
            ctx.E.append(f'{lw}: pulse must anchor to a word id ("at": {{"word": ...}})')
        elif role == 'pulse':
            is_time_value(l['at'], dur, words, ctx, f'{lw}.at')
        if role in ('element', 'motion') and not l.get('why'):
            ctx.W.append(f'{lw}: no "why" (choreography rationale)')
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
            check_beat_visual(u, b, sub, registry, carry_ok, ctx, f'{where}.variants.{vn}')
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


def validate(doc, beat_audio=None, global_assets=None):
    """doc = {"schema": "visual-compartments/1", "units": [{id, visual, beats:[{id, visual}]}]}"""
    beat_audio = dict(beat_audio or {})
    ctx = Ctx(beat_audio)
    if doc.get('schema') != 'visual-compartments/1':
        ctx.E.append('root: schema must be "visual-compartments/1"')
    scan_abs({k: v for k, v in doc.items() if k not in ('units',)}, 'root', ctx)
    prev_out = None
    all_ids = []
    for u in doc.get('units', []):
        uv = u.get('visual') or {}
        uw = f'unit {u.get("id")}'
        for b in u.get('beats', []):
            if b['id'] not in beat_audio:
                beat_audio[b['id']] = load_beat_audio(b['id'])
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
        # carry contract with the neighbour unit
        cin = {c['node']: c.get('state') for c in uv.get('carry_in', []) or []}
        if prev_out is not None and cin != prev_out:
            ctx.E.append(f'{uw}: carry_in {sorted(cin)} != previous unit carry_out {sorted(prev_out)} '
                         f'(objects must arrive in the state the last unit left them)')
        prev_out = {c['node']: c.get('state') for c in uv.get('carry_out', []) or []}
        for c in uv.get('carry_out', []) or []:
            if 'state' not in c:
                ctx.E.append(f'{uw}.carry_out {c.get("node")}: no state (end_state contract)')
        # cross-beat carries inside the unit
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
        for b in u.get('beats', []):
            vis = b.get('visual')
            if vis is None:
                ctx.E.append(f'{uw} beat {b["id"]}: no visual compartment')
                continue
            check_beat_visual(u, b, vis, registry, carry_ok, ctx, f'{uw} beat {b["id"]}')
    dup = {x for x in all_ids if all_ids.count(x) > 1}
    if dup:
        ctx.E.append(f'root: beat ids defined twice {sorted(dup)}')
    return ctx.E, ctx.W


# ---------------------------------------------------------------- selftest
def good_doc():
    return {
        "schema": "visual-compartments/1",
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
                {"id": "B049", "visual": {
                    "src": "unit-05 PDF v7 P101 + VISUAL_NARRATION_v7 B049",
                    "background": {"asset": "computer-void", "src": "LAYER1_BACKGROUND.md unit 5"},
                    "camera": {"move": "push", "src": "unit-05 PDF v7 P101",
                               "keys": [{"at": 0.0, "pose": "top-down"},
                                        {"at": {"word": "B049.w03", "off": -0.02}, "pose": "low-oblique"}]},
                    "choreography": {"idea": "first print's arrows come out", "why": "object turns into its abstraction",
                                     "src": "VISUAL_GRAMMAR_STANDARD.md"},
                    "layers": [
                        {"id": "arrow-set-boats", "role": "element", "asset": "arrow-set-boats",
                         "time": [1.7, "carry"], "entry": {"kind": "extract"}, "why": "arrows lifted from the photo",
                         "src": "unit-05 PDF v7 P101"},
                        {"id": "pulse-canoe", "role": "pulse", "at": {"word": "B049.w05", "off": -0.02},
                         "time": [{"word": "B049.w05"}, 7.0], "src": "pulse rule"}],
                    "active_variant": "A",
                    "variants": {"A": {"end_state": {"camera": "low-oblique"}},
                                 "B": {"inherits": "A", "camera": {"move": "orbit", "src": "alt",
                                       "keys": [{"at": 0.5, "pose": "3/4"}]},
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


PLANTS = [
    plant('absolute film time in a layer', lambda d: b(d, 1)['layers'][0].update(time=[346.3, 352.0])),
    plant('stored start key in a layer', lambda d: b(d, 1)['layers'][0].update(start=346.3)),
    plant('missing src on a layer', lambda d: b(d, 1)['layers'][0].pop('src')),
    plant('missing src on the beat visual', lambda d: b(d, 1).pop('src')),
    plant('element outlives its beat without carry_over', lambda d: b(d, 1)['layers'][0].update(time=[0.0, 9.5])),
    plant('"carry" layer not declared in unit carry', lambda d: u5(d)['visual'].update(carry=[])),
    plant('unknown asset id', lambda d: b(d, 1)['layers'][0].update(asset='arrow-set-houses')),
    plant('variant without end_state', lambda d: b(d, 0)['variants']['B'].pop('end_state')),
    plant('variant end_state differs (rejoin pop)', lambda d: b(d, 0)['variants']['B'].update(end_state={"camera": "wide"})),
    plant('variant inherits unknown', lambda d: b(d, 0)['variants']['B'].update(inherits='Z')),
    plant('word id not in this beat\'s onset table', lambda d: b(d, 0)['camera']['keys'][1].update(at={"word": "B050.w03"})),
    plant('camera without beat-local keys', lambda d: b(d, 0)['camera'].update(keys=[])),
    plant('camera key in film seconds', lambda d: b(d, 0)['camera']['keys'].__setitem__(0, {"at": 335.0, "pose": "x"})),
    plant('two backgrounds in one beat', lambda d: b(d, 1)['layers'].insert(0, {"id": "bg2", "role": "background",
                                                                                "asset": "computer-void", "time": [0, 6], "src": "x"})),
    plant('no background', lambda d: b(d, 1).pop('background')),
    plant('layer order broken (pulse before element)', lambda d: b(d, 0)['layers'].reverse()),
    plant('pulse on bare seconds', lambda d: b(d, 0)['layers'][1].update(at=3.0)),
    plant('carry_in != previous carry_out', lambda d: d['units'].insert(0, {
        "id": "unit-04", "visual": {"src": "x", "material": "solid3d", "carry_out": [{"node": "kept-photos",
                                    "state": {"visible": False}}]}, "beats": []})),
    plant('unit span anchored in seconds', lambda d: u5(d)['visual']['nodes'][0].update(time=[340.0, 345.0])),
    plant('wrapper offset in a beat', lambda d: b(d, 1).update(offset=16.0)),
    plant('asset without sha256', lambda d: u5(d)['visual']['assets']['computer-void'].pop('sha256')),
    plant('carry until-beat never ends the node', lambda d: b(d, 1)['layers'][0].update(id='other')),
    plant('material not in progression', lambda d: u5(d)['visual'].update(material='plastic')),
]


def selftest():
    ok = True
    e, w = validate(good_doc(), TEST_AUDIO)
    print(f'{"PASSED " if not e else "FAILED "} good unit-05 sample: {len(e)} errors {e[:3]}')
    ok &= not e
    for name, d in PLANTS:
        e, _ = validate(d, TEST_AUDIO)
        print(f'{"REFUSED" if e else "MISSED "} {name}: {e[0] if e else "-"}')
        ok &= bool(e)
    print(f'{"OK" if ok else "FAIL"}: good sample passes, {sum(1 for _, d in PLANTS if validate(d, TEST_AUDIO)[0])}'
          f'/{len(PLANTS)} planted bad samples refused')
    return 0 if ok else 1


def main(argv):
    if not argv or argv[0] == '--selftest':
        return selftest()
    bad = 0
    for p in argv:
        e, w = validate(json.load(open(p)))
        print(f'{p}: {len(e)} errors, {len(w)} warnings')
        for x in e:
            print('  ERROR', x)
        for x in w[:20]:
            print('  WARN ', x)
        bad |= bool(e)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
