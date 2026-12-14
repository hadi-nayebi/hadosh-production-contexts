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
  music       (top-level "music") asset exists; grid complete and consistent (bar_s = beats_per_bar * beat_s = 60/bpm *
              beats_per_bar, +-1 ms); every edit: whole bars, a <= b, inside the file; every join lands on a downbeat:
              segment k+1 starts (at) exactly where segment k's last bar ends on the timeline (+-1 ms), so segments
              never overlap except inside the centred crossfade (CUE EDIT edits[k].cue {out_from, in_s, clip?, onset_s?}
              instead: out_from is a downbeat of segment k-1, fade >= 1 beat, segment k-1 still playing at `at`, `at` on
              the clip's voice onset +-0.05 s, 0 < in_s <= 1 beat); the first segment covers t=0 (at - pre_s <= 0) and the
              segments cover the timeline (last end >= fadeOut end, or >= duration); fadeOut starts on a timeline
              downbeat; duck parameters present (depth_db < 0, attack/release/preroll >= 0)
  master      target / gain_db / limiter ceiling present; ceiling below the true-peak target
  voices      (compiler/v2/VOICE_MODES.md) voice_modes: default names a mode; every mode has an order of known keys;
              every clip variant asset exists (ERROR); a clip whose variants are all empty WARNs; per mode, clips that
              fall back to another key than the mode's `expect` are counted in ONE warning; speech past the clip
              window by >0.05 s ERRORs and a silent tail past it by >0.15 s WARNs (beat-compartment films: this
              check lives in validate_compartments.py, which also errors on a clip starting before its named
              beat, row 33258); a take more than 3 % shorter than its window (timeline mismatch) WARNs
  variants    (compiler/v2/VARIANTS.md) every group: fork_beat / rejoin_beat exist, rejoin_beat is the beat after the
              stretch, fork/rejoin = those beats' start times; options have unique ids; default names an option;
              decided is null or an option; exactly one inline option whose beats are the timeline beats from fork_beat
              up to rejoin_beat; every other option is self-contained: length > 0, beats contiguous 0..length with
              narration, every layer a node of the option, every node/audio asset in assets and on disk, every audio
              clip inside 0..length, node ids unique across the film. A decided non-inline option WARNs (needs an
              ALT-SELECT splice before the final render, which plays only inline content).
  runtime     (plans/context/RUNTIME_BUDGET.md, Hadi 2026-12-11 22:01) printed two ways: default-only, and with every
              group marked "sequence": true played in full (all its non-inline options added). Either past 17:00 (reserve
              line) WARNs, past 20:00 also only WARNs (Hadi 2026-12-13 15:18: 20:00 is not a hard limit;
              timing is adjusted at the very end, so runtime never blocks a build).
Anything marked "draft: needs Hadi" is counted and listed as INFO (not an error).
"""
import json, sys, os, argparse

KNOWN_SIGNALS = {'bounce', 'pulse'}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('scene'); ap.add_argument('--film-end', type=float)
    ap.add_argument('--no-smooth', action='store_true', help='skip the motion smoothness check (tools/scene_motion.py)')
    a = ap.parse_args()
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'system', 'capture'))
    import scene_include   # root + fragment scenes are validated as the joined film
    s = scene_include.load(a.scene); base = os.path.dirname(os.path.abspath(a.scene))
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

    pu = (s.get('integration') or {}).get('playUntil')   # live plays only the verified prefix (beat id or seconds)
    if pu is not None:
        if isinstance(pu, str):
            if pu not in bid: E(f'integration.playUntil: beat {pu} does not exist')
        elif isinstance(pu, (int, float)) and not isinstance(pu, bool):
            if not (0 < pu <= s.get('duration', 0) + 1e-6): E(f'integration.playUntil {pu} is outside 0..duration')
            elif not any(abs(b['end'] - pu) < 1e-3 for b in beats): Wn(f'integration.playUntil {pu} is not a beat end')
        elif isinstance(pu, list) and len(pu) == 2 and pu[0] in bid and isinstance(pu[1], (int, float)) and pu[1] >= 0:
            pass   # [beat id, beat-local offset] anchor (compartments)
        else: E('integration.playUntil: must be a beat id, a [beat, offset] anchor, or seconds')
    # P110 rough slates: a stretch whose real picture has landed must not keep its slates (tools/slate_drop.py <stretch>)
    _sl = os.path.join(base, 'section-zero', 'slates.json')
    if os.path.exists(_sl):
        _sd = json.load(open(_sl)); _built = set()
        for _f in os.listdir(os.path.join(base, 'section-zero')):
            if _f.startswith('b') and _f.endswith('.json'):
                if json.load(open(os.path.join(base, 'section-zero', _f))).get('nodes'): _built.add(_f[:-5])
        for _g in _sd.get('nodes', {}).get('slates', []):
            for _k in _g.get('children', []):
                if _k.get('stretch') in _built: E(f"{_k['id']}: stretch {_k['stretch']} is built but its slate is still there (run tools/slate_drop.py {_k['stretch']})")
    if beats and s.get('duration') is not None and beats[-1]['end'] > s['duration'] + 1e-3:
        E(f'beats end at {beats[-1]["end"]}, after the film duration {s["duration"]}')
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
        for a1 in (at if isinstance(at, list) and not (len(at) == 2 and isinstance(at[0], str) and isinstance(at[1], (int, float))) else [at]):
            if isinstance(a1, str) and a1 not in cues: E(f'signal {k}: cue {a1} missing')
        if sg.get('type') == 'pulse':
            # story/unit rule "emphasis = pulse on spoken mention": a pulse must say which mention it is
            if not sg.get('mention'): E(f'signal {k}: pulse without "mention" (emphasis = pulse on spoken mention)')
            if not (0.08 <= sg.get('amount', 0.15) <= 0.2): Wn(f'signal {k}: pulse amount {sg.get("amount")} outside 0.08-0.2')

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

    # ---- voice modes (generic; compiler/v2/VOICE_MODES.md)
    vm = s.get('voice_modes'); vclips = [c for c in s.get('audio', []) if c.get('voices')]
    if vclips and not (vm and vm.get('modes')): Wn('audio clips carry voices but there is no voice_modes: players use each clip asset')
    if vm and vm.get('modes'):
        modes = vm['modes']; keys = set()
        if vm.get('default') not in modes: E(f'voice_modes.default {vm.get("default")} is not a mode')
        for mk, M in modes.items():
            if not M.get('order'): E(f'voice_modes.{mk}: order missing')
            keys |= set(M.get('order') or [])
            if not M.get('label'): Wn(f'voice_modes.{mk}: no label')
        def wav_len(aid):
            try:
                import wave
                with wave.open(os.path.join(base, assets[aid]['src'])) as w: return w.getnframes() / w.getframerate()
            except Exception: return None
        for c in vclips:
            v = c['voices']
            for k in v:
                if k not in keys: Wn(f'audio {c.get("id")}: voice key {k} used by no mode')
            if not any(v.values()): Wn(f'audio {c.get("id")}: no voice variant at all (silent in every mode)')
            for k, x in v.items():
                if not x: continue
                o = {'asset': x} if isinstance(x, str) else x
                if o.get('asset') not in assets: E(f'audio {c.get("id")}: voices.{k} asset {o.get("asset")} missing'); continue
                t = o.get('time') or c.get('time'); L = wav_len(o['asset'])
                if L and t:
                    win = t[1] - t[0]
                    ss = o.get('sourceStart', c.get('sourceStart', 0) if o['asset'] == c.get('asset') else 0)
                    take = L - ss
                    sp = (assets[o['asset']] or {}).get('speech_s')
                    if s.get('sequence'):
                        pass    # beat-local form: validate_compartments.py owns early-start + end-cut
                    elif sp and (sp[1] - ss) - win > 0.05:
                        E(f'audio {c.get("id")}: voices.{k} {(sp[1] - ss) - win:.3f}s of speech past window (cut)')
                    elif take > win + 0.15: Wn(f'audio {c.get("id")}: voices.{k} take {take:.2f}s longer than its window {win:.2f}s (silent tail past window)')
                    elif take < win * 0.97: Wn(f'audio {c.get("id")}: voices.{k} take {take:.2f}s >3% shorter than window {win:.2f}s')
        for mk, M in modes.items():
            exp = M.get('expect')
            if not exp: continue
            fb = [c.get('id') for c in vclips if not c['voices'].get(exp)]
            if fb: Wn(f'voice mode {mk}: {len(fb)} clip(s) have no "{exp}" take yet and fall back ({", ".join(fb[:6])}{", ..." if len(fb) > 6 else ""})')

    m = s.get('music')
    if m:
        TOL = 0.001
        if m.get('asset') not in assets: E(f'music: asset {m.get("asset")} missing')
        g = m.get('grid') or {}
        for k in ('bpm', 'beats_per_bar', 'beat_s', 'bar_s', 'downbeat_s', 'measured_by'):
            if k not in g: E(f'music.grid.{k} missing')
        if all(k in g for k in ('bpm', 'beats_per_bar', 'beat_s', 'bar_s')):
            if abs(g['beat_s'] * g['beats_per_bar'] - g['bar_s']) > TOL or abs(60 / g['bpm'] - g['beat_s']) > TOL:
                E('music.grid: bpm / beat_s / bar_s inconsistent')
        flen = None
        try:
            import subprocess
            src = os.path.join(os.path.dirname(os.path.abspath(a.scene)), assets[m['asset']]['src'])
            flen = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))
        except Exception:
            pass
        E_ = m.get('edits') or []
        if not E_: E('music.edits empty')
        bar_t = lambda e, n: e['at'] + (n - e['bars'][0]) * g['bar_s']     # timeline time of bar n inside edit e
        downbeats = []
        for k, e in enumerate(E_):
            a_, b_ = e.get('bars', [0, 0])
            if not (isinstance(a_, int) and isinstance(b_, int) and 1 <= a_ <= b_): E(f'music.edits[{k}].bars {e.get("bars")}: whole bars, ascending')
            if flen and g.get('downbeat_s', 0) + b_ * g['bar_s'] > flen + TOL: E(f'music.edits[{k}]: bar {b_} ends past the file ({flen:.3f} s)')
            cq = e.get('cue') if k else None
            if cq:                                         # CUE EDIT: own grid at `at`; previous segment fades out from its downbeat out_from
                pv = E_[k - 1]; of = cq.get('out_from')
                if not isinstance(of, (int, float)): E(f'music.edits[{k}].cue.out_from missing')
                else:
                    if min(abs(of - bar_t(pv, n)) for n in range(pv['bars'][0], pv['bars'][1] + 2)) > TOL:
                        E(f'music.edits[{k}].cue.out_from {of} is not a downbeat of segment {k - 1}')
                    if e['at'] - of < g.get('beat_s', 0) - TOL: E(f'music.edits[{k}]: cue fade-out {e["at"] - of:.3f} s shorter than 1 beat')
                if bar_t(pv, pv['bars'][1] + 1) < e['at'] - TOL: E(f'music.edits[{k}]: segment {k - 1} ends ({bar_t(pv, pv["bars"][1] + 1):.3f}) before the cue at {e["at"]}')
                cl = {c.get('id'): c for c in s.get('audio', [])}.get(cq.get('clip'))
                if cq.get('clip') is not None:
                    if cl is None: E(f'music.edits[{k}].cue.clip {cq.get("clip")} not in audio')
                    elif abs(e['at'] - (cl['time'][0] + cq.get('onset_s', 0))) > 0.05:
                        E(f'music.edits[{k}]: cue at {e["at"]} is not on {cq["clip"]} onset ({cl["time"][0] + cq.get("onset_s", 0):.3f}) within 0.05 s')
                if not (0 < cq.get('in_s', 0.01) <= g.get('beat_s', 1)): E(f'music.edits[{k}].cue.in_s must be > 0 and <= 1 beat')
                downbeats[:] = [d for d in downbeats if d <= e['at'] + TOL]
            elif k and abs(e['at'] - bar_t(E_[k - 1], E_[k - 1]['bars'][1] + 1)) > TOL:
                E(f'music.edits[{k}]: join at {e["at"]} is not the downbeat ending segment {k - 1} ({bar_t(E_[k - 1], E_[k - 1]["bars"][1] + 1):.3f})')
            downbeats += [bar_t(e, n) for n in range(a_, b_ + 2)]
        if E_:
            e0 = E_[0]
            if e0['at'] - e0.get('pre_s', 0) > TOL: E('music: first segment starts after t=0 (timeline not covered)')
            if e0.get('pre_s', 0) > g.get('downbeat_s', 0) + (e0['bars'][0] - 1) * g.get('bar_s', 0) + TOL: E('music: pre_s reaches before the file start')
            end = bar_t(E_[-1], E_[-1]['bars'][1] + 1)
            fo = m.get('fadeOut')
            need = (fo['at'] + fo['dur']) if fo else s['duration']
            if end < need - TOL: E(f'music: segments end at {end:.3f} s, before {need:.3f} s')
            if fo and min(abs(fo['at'] - d) for d in downbeats) > TOL: E(f'music.fadeOut.at {fo["at"]} is not on a downbeat')
        d = m.get('duck')
        if d:
            if not d.get('depth_db', 0) < 0: E('music.duck.depth_db must be negative')
            for k in ('attack_s', 'release_s', 'preroll_s'):
                if not (isinstance(d.get(k), (int, float)) and d[k] >= 0): E(f'music.duck.{k} missing or negative')
        for k, e in enumerate(E_[1:], 1):
            if not e.get('cue') and e.get('xfade_beats', 1) < 1: E(f'music.edits[{k}]: crossfade {e.get("xfade_beats")} beat < 1 beat')
        gk = m.get('gainKeys')
        if gk is not None:
            if not (isinstance(gk, list) and gk and all(isinstance(k, list) and len(k) == 2 and all(isinstance(v, (int, float)) for v in k) and k[1] > 0 for k in gk)):
                E('music.gainKeys: list of [t, g>0] pairs')
            elif any(gk[i][0] >= gk[i + 1][0] for i in range(len(gk) - 1)): E('music.gainKeys: times not strictly increasing')
        if any(c.get('asset') == m.get('asset') for c in s.get('audio', [])): E('music asset also placed as a clip in "audio" (one continuous bed only)')
        gen = m.get('generated') or {}
        if m.get('plan'):                                  # edits are generated, never hand-written: stale = error
            if str(gen.get('times', '')).startswith('scene'):
                import subprocess
                r_ = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'music_fill.py'), a.scene, '--check'],
                                    capture_output=True, text=True)
                if r_.returncode: E('music.edits stale against the beat clock: run tools/music_fill.py ROOT --write')
            else:
                Wn(f'music.edits generated from {gen.get("times")} (not the scene beat clock): re-run tools/music_fill.py ROOT --write once beats are placed')
    ms = s.get('master')
    if ms:
        if 'gain_db' not in ms or 'target' not in ms: E('master: gain_db / target missing')
        L = ms.get('limiter')
        if L and ms.get('target') and L.get('ceiling_db', 0) > ms['target'].get('true_peak_dbtp', 0): E('master.limiter.ceiling_db above the true-peak target')

    def drafts(o, p):
        if isinstance(o, dict):
            for k, v in o.items(): drafts(v, p + '.' + k)
        elif isinstance(o, list):
            for i, v in enumerate(o): drafts(v, f'{p}[{i}]')
        elif isinstance(o, str) and 'needs Hadi' in o: info.append(p)
    for k in ('objective', 'story', 'units', 'beats'): drafts(s.get(k), k)

    # variants (A/B versions of one stretch, compiler/v2/VARIANTS.md)
    VG = s.get('variants') or {}
    if VG and not isinstance(VG, dict): E('variants: must be an object {group id: group}')
    else:
        bmap = {b['id']: b for b in beats}; border = [b['id'] for b in beats]
        film_ids = set(_all_ids(s.get('root', {}))) if s.get('root') else set()
        for gid, g in VG.items():
            if gid.startswith('_'): continue
            w = f'variants.{gid}'
            for k in ('fork_beat', 'rejoin_beat', 'default', 'options'):
                if not g.get(k): E(f'{w}: {k} missing')
            fb, rb = bmap.get(g.get('fork_beat')), bmap.get(g.get('rejoin_beat'))
            if g.get('fork_beat') and not fb: E(f'{w}: fork_beat {g.get("fork_beat")} does not exist')
            if g.get('rejoin_beat') and not rb: E(f'{w}: rejoin_beat {g.get("rejoin_beat")} (rejoin) does not exist')
            if fb and abs(g.get('fork', -1) - fb['start']) > 1e-3: E(f'{w}: fork {g.get("fork")} != {fb["id"]} start {fb["start"]}')
            if rb and abs(g.get('rejoin', -1) - rb['start']) > 1e-3: E(f'{w}: rejoin {g.get("rejoin")} != {rb["id"]} start {rb["start"]}')
            opts = g.get('options') or []; oids = [o.get('id') for o in opts]
            if len(set(oids)) != len(oids): E(f'{w}: option ids not unique')
            if len(opts) < 2: E(f'{w}: needs at least 2 options')
            if g.get('default') and g['default'] not in oids: E(f'{w}: default {g["default"]} is not an option')
            if g.get('decided') is not None and g['decided'] not in oids: E(f'{w}: decided {g["decided"]} is not an option')
            span = border[border.index(fb['id']):border.index(rb['id'])] if fb and rb and border.index(fb['id']) < border.index(rb['id']) else None
            if fb and rb and span is None: E(f'{w}: rejoin_beat must come after fork_beat')
            inl = [o for o in opts if o.get('inline')]
            if len(inl) != 1: E(f'{w}: exactly one inline option (the timeline as it is) required, found {len(inl)}')
            elif span is not None and inl[0].get('beats') != span: E(f'{w}: inline option {inl[0].get("id")} beats {inl[0].get("beats")} != timeline {span}')
            for o in opts:
                if o.get('inline'): continue
                ow = f'{w}.{o.get("id")}'; L = o.get('length') or 0
                if not L > 0: E(f'{ow}: length missing'); continue
                if o.get('picture', 'own') not in ('own', 'base'): E(f'{ow}: picture must be own or base')
                ob_ = o.get('beats') or []
                if not ob_: E(f'{ow}: no beats (an option is a complete container)')
                pe = 0.0
                for b in ob_:
                    if abs(b.get('start', -1) - pe) > 1e-3: E(f'{ow}: beat {b.get("id")} starts {b.get("start")}, expected {pe}')
                    pe = b.get('end', pe)
                    if not (b.get('written') or {}).get('narration'): E(f'{ow}: beat {b.get("id")} has no narration')
                if ob_ and abs(pe - L) > 1e-3: E(f'{ow}: beats end {pe}, length {L}')
                nids = set()
                for n in o.get('nodes') or []:
                    nids |= set(_all_ids(n))
                    walk(n, ow + '.nodes')
                    if n.get('id') in film_ids: E(f'{ow}: node id {n.get("id")} also in the film')
                    tm = n.get('time')
                    if tm and (tm[0] < -1e-6 or tm[1] > L + 1e-6): E(f'{ow}: node {n.get("id")} time {tm} outside 0..{L}')
                for b in ob_:
                    for Ly in (b.get('visual') or {}).get('layers', []):
                        if Ly.get('layer') not in nids: E(f'{ow}: beat layer {Ly.get("layer")} is not a node of the option')
                if not o.get('audio'): Wn(f'{ow}: no audio (the stretch would be silent)')
                for c in o.get('audio') or []:
                    if c.get('asset') not in assets: E(f'{ow}: audio {c.get("id")} asset {c.get("asset")} missing')
                    elif not os.path.exists(os.path.join(base, assets[c['asset']]['src'])): E(f'{ow}: audio {c.get("id")} file missing')
                    if c['time'][0] < -1e-3 or c['time'][1] > L + 1e-3: E(f'{ow}: audio {c.get("id")} time {c["time"]} outside 0..{L}')
            if g.get('decided') and g['decided'] not in [o.get('id') for o in inl]:
                Wn(f'{w}: decided {g["decided"]} is not inline yet: run its ALT-SELECT splice before the final render')

    # runtime budget (Hadi 2026-12-11 22:01, plans/context/RUNTIME_BUDGET.md): cap 20:00, reserve line 17:00.
    # Alternatives add no runtime (only the default plays); a group marked "sequence": true (ALT-SEQUENCE planned,
    # both versions one after the other) adds every non-inline option's full length.
    def mmss(x): return f'{int(x // 60)}:{x % 60:06.3f}'
    rt_def = max([s.get('duration') or 0] + [b['end'] for b in beats])
    seq_add = 0.0; seq_g = []
    if isinstance(VG, dict):
        for gid, g in VG.items():
            if gid.startswith('_') or not isinstance(g, dict) or not g.get('sequence'): continue
            add = sum((o.get('length') or 0) for o in g.get('options') or [] if not o.get('inline'))
            seq_add += add; seq_g.append(f'{gid} +{add:.3f}s')
    rt_seq = rt_def + seq_add
    for nm, v in (('default-only', rt_def), ('with ALT-SEQUENCE groups in full', rt_seq)):
        if v > 1200 + 1e-6: Wn(f'runtime {nm} {mmss(v)} is past 20:00 (not a hard limit, Hadi 2026-12-13 15:18; timing adjusted at the end)')
        elif v > 1020 + 1e-6: Wn(f'runtime {nm} {mmss(v)} is past the 17:00 reserve line (keep >=3:00 for serialized A/B, RUNTIME_BUDGET.md)')

    # motion smoothness (frame grid): stop-start at in-between keys, axes stopping while the other
    # moves (non-coinciding in-between keys), 1-frame back-steps and jumps, 0->1 opacity pops,
    # stage-grade steps. Every hit is an error: a move must be one continuous move.
    smooth_hits = None
    if not a.no_smooth and not errs:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from scene_motion import check as smooth_check
        smooth_hits = smooth_check(s)
        for kind, path, ch, f, T, msg in smooth_hits:
            E(f'smoothness {kind} frame {f} ({T:.3f}s) {path} [{ch}]: {msg}')
    if s.get('sequence'):                # beat compartments: schema + red-team checks (validate_compartments.py)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from validate_compartments import check as _comp_check
        _ce, _cw, _ci = _comp_check(a.scene)
        errs += _ce; warns += _cw
        print('INFO    compartments', _ci)
    for x in errs: print('ERROR  ', x)
    for x in warns: print('WARN   ', x)
    print(f'INFO    {len(info)} fields marked "draft: needs Hadi"')
    print(f'RUNTIME default-only {mmss(rt_def)} ({rt_def:.3f} s) | with ALT-SEQUENCE groups in full {mmss(rt_seq)} ({rt_seq:.3f} s)'
          + (f' [{", ".join(seq_g)}]' if seq_g else ' [no sequence groups]') + f' | cap 20:00, reserve line 17:00, reserve left {mmss(max(0, 1020 - rt_seq))}')
    print(f'SUMMARY {len(errs)} errors, {len(warns)} warnings; {len(beats)} beats, {len(units)} units, '
          f'{len(s.get("story", {}).get("motifs", []))} motifs, {len(root_ids)} root layers'
          + ('' if smooth_hits is None else f'; smoothness hits {len(smooth_hits)}'))
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
