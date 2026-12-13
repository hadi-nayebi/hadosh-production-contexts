#!/usr/bin/env python3
"""Migrate a muse-scene/2 film with ABSOLUTE film seconds to BEAT COMPARTMENTS (JSON_COMPARTMENTS.md).

Film time is never stored below the root again: beats are an ordered sequence, each beat a closed box in
beat-local seconds, every voice mode shares one speech onset, cross-beat items anchor to beat IDs, pauses are
values. The migration is identity-preserving for everything that was already right:

  legacy beat (picture + voice)  timing.src = [old start, old end]   -> duration is DERIVED (src out - in);
                                 the legacy picture tree is a source composition on its own timecode,
                                 reached per beat; narration clip gets beat + at (beat-local speech onset,
                                 from the clip's primary take, the picture-aligned one).
  audio-layer beat               timing.lead_s/tail_s (or hold_s) from the old layout block; the layout block
                                 is deleted; beat length is derived from the take FILE, so a clone swap of a
                                 different length grows the beat instead of overlapping the next.
  voice variants                 per-mode `time` copies are DELETED; a variant now differs only by asset id
                                 (+ gain/fades/sourceStart/len). This is the 1:24 fix: B016-B031 Ravi takes
                                 carried stale absolute starts 6-8 s early; with no copy there is nothing to
                                 go stale. Variants are placed by speech onset, so every mode's first word
                                 lands on the same instant.
  music                          edits[].at and plan.anchors[].at_s become ["Bxxx", offset] anchors.
  root                           duration stays as a CACHE (validator compares with the derived total);
                                 integration.playUntil becomes the last beat id; audio_layer.start deleted;
                                 empty legacy unit entries deleted; unit start/end deleted (derived).

Assets used by audio clips gain dur_s / speech_s / sha256 (properties of the FILE, tools/audio_meta.py).

usage: compartments_migrate.py <tree> [--write]   (default: dry run, prints the report)
"""
import json, os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_meta

R6 = lambda x: round(float(x), 6)


def load(p):
    txt = open(p).read()
    ind = len(txt.split('\n')[1]) - len(txt.split('\n')[1].lstrip()) if '\n' in txt else 1
    return json.loads(txt), ind or 1, txt.endswith('\n')


def save(p, d, ind, nl):
    open(p, 'w').write(json.dumps(d, indent=ind, ensure_ascii=False) + ('\n' if nl else ''))


def main():
    tree = sys.argv[1].rstrip('/')
    write = '--write' in sys.argv
    SC = os.path.join(tree, 'system/scenes')
    root_p = os.path.join(SC, 'section-zero-b001-035.final.json')
    root, rind, rnl = load(root_p)
    if root.get('sequence'):
        print('already migrated'); return 1
    frags = {}
    for p in sorted(glob.glob(os.path.join(SC, 'section-zero/*.json'))):
        d, ind, nl = load(p)
        frags[p] = [d, ind, nl]
    # ---- resolved old film (absolute) -------------------------------------------------
    beats_old, clips_old, assets = [], [], {}
    for p in sorted(frags, key=lambda p: (0, p)):
        pass
    # order: root beats/audio include order
    def inc_order(key):
        out = []
        for e in root.get(key, []):
            if isinstance(e, dict) and '$include' in e:
                f, ptr = e['$include'].split('#')
                out.append((os.path.join(SC, f), ptr))
        return out
    for p, ptr in inc_order('beats'):
        beats_old += frags[p][0]['beats']
    for p, ptr in inc_order('audio'):
        run = ptr.rsplit('/', 1)[1]
        clips_old += frags[p][0]['audio_runs'][run]
    for p in frags:
        for aid, a in (frags[p][0].get('assets') or {}).items():
            assets.setdefault(aid, (p, a))
    for aid, a in (root.get('assets') or {}).items():
        if isinstance(a, dict) and 'src' in a:
            assets.setdefault(aid, (root_p, a))
    B = {b['id']: b for b in beats_old}
    WIN = {b['id']: (b['start'], b['end']) for b in beats_old}
    order = [b['id'] for b in beats_old]
    assert len(order) == len(set(order)), 'duplicate beat id'
    # ---- measure audio assets ---------------------------------------------------------
    used = []
    for c in clips_old:
        used.append(c['asset'])
        for v in (c.get('voices') or {}).values():
            if v:
                used.append(v if isinstance(v, str) else v['asset'])
    meta = {}
    for aid in sorted(set(used)):
        src = assets[aid][1]['src']
        meta[aid] = audio_meta.measure(os.path.join(SC, src))
    audio_meta.save()
    onset = lambda aid: meta[aid]['speech_s'][0]
    # ---- which beats are audio-layer (layout) beats -----------------------------------
    layout = {}          # beat id -> layout entry; unit pause
    for p in frags:
        L = frags[p][0].get('layout')
        if not L:
            continue
        for e in L['beats']:
            layout[e['id']] = (p, e)
        last = L['beats'][-1]['id']
        if L.get('pause_after_s'):
            layout[last] = (p, dict(layout[last][1], _pause=L['pause_after_s']))
    report = {'variant_onset_shift_ms': [], 'clip_window_trim': [], 'take_s_mismatch': []}
    # ---- beats ------------------------------------------------------------------------
    for p in frags:
        for b in frags[p][0].get('beats', []):
            if b['id'] in layout:
                e = layout[b['id']][1]
                if 'silent_s' in e:
                    tm = {'hold_s': R6(e['silent_s'])}
                else:
                    tm = {'lead_s': R6(e['lead_s']), 'tail_s': R6(e.get('tail_s', 0))}
                    d = meta[e['take']]['dur_s']
                    if abs(d - e['take_s']) > 0.002:
                        report['take_s_mismatch'].append((b['id'], e['take_s'], d))
                if e.get('_pause'):
                    tm['pause_after_s'] = R6(e['_pause'])
            else:
                tm = {'src': [R6(b['start']), R6(b['end'])]}
            b['timing'] = tm
            b.pop('start'); b.pop('end')
            # src: the decision that made this compartment (transcript line / PDF panel / context row)
            lay = b.get('layer') or {}
            if lay.get('source'):
                b['src'] = f"{lay['source']}#{b['id']}"
            elif str(b.get('unit', '')).startswith('U0'):
                un = 'unit-0' + str(b['unit'])[2:]
                fn = {'unit-01': 'transcript-beats.md', 'unit-02': 'TRANSCRIPT_v1.md'}.get(un, 'TRANSCRIPT_LOCKED.md')
                b['src'] = f"plans/context/units/{un}/{fn}#{b['id']}"
            else:
                b['src'] = f"plans/context/units/{b.get('unit')}/TRANSCRIPT_LOCKED.md#{b['id']}"
    # ---- clips ------------------------------------------------------------------------
    # beat of a legacy clip = beat containing its primary start (speech onset for narration)
    def beat_at(t):
        cand = None
        for bid in order:
            a, z = WIN[bid]
            if a - 1e-6 <= t < z - 1e-6:
                return bid
            if a <= t:
                cand = bid
        return cand
    clip_beat = {}; layout_beat = {}
    listed = {}
    for b in beats_old:                      # editorial ownership candidates: beat.audio.clips
        for cid in (b.get('audio') or {}).get('clips', []):
            listed.setdefault(cid, []).append(b['id'])
    for p in frags:
        for e in (frags[p][0].get('layout') or {}).get('beats', []):
            if 'clip' in e:
                layout_beat[e['clip']] = e['id']
            for s in e.get('sfx', []):
                layout_beat[s['clip']] = (e['id'], s['at_s'], s['dur_s'])
    for p in frags:
        for run in (frags[p][0].get('audio_runs') or {}).values():
            for c in run:
                nar = c.get('voices') is not None
                t0, t1 = c['time']
                ss = float(c.get('sourceStart', 0))
                if c['id'] in layout_beat and isinstance(layout_beat[c['id']], str):
                    bid = layout_beat[c['id']]          # audio-layer narration: at derived from lead_s
                    c['beat'] = bid
                elif c['id'] in layout_beat:
                    bid, at_s, dur_s = layout_beat[c['id']]
                    c['beat'] = bid; c['at'] = R6(at_s)
                    if abs(dur_s - (meta[c['asset']]['dur_s'] - ss)) > 0.0015:
                        c['len'] = R6(dur_s)
                else:
                    sp = t0 + (onset(c['asset']) - ss if nar else 0.0)
                    cand = listed.get(c['id'], [])
                    bid = next((x for x in cand if 0 < WIN[x][0] - sp <= 0.5), None) \
                        or next((x for x in cand if WIN[x][0] - 1e-6 <= sp < WIN[x][1]), None) \
                        or (cand[0] if cand else beat_at(sp if nar else t0))
                    S = WIN[bid][0]
                    c['beat'] = bid
                    c['at'] = R6(sp - S)
                    ln = t1 - t0
                    if abs(ln - (meta[c['asset']]['dur_s'] - ss)) > 0.0015:
                        c['len'] = R6(ln); report['clip_window_trim'].append((c['id'], R6(ln), meta[c['asset']]['dur_s']))
                # variants: delete the per-mode time copy; keep a trim as len
                if c.get('voices'):
                    for k, v in list(c['voices'].items()):
                        if not v:
                            continue
                        if isinstance(v, str):
                            vss = ss
                            at_local = c.get('at')
                            if at_local is None:
                                at_local = layout[c['beat']][1]['lead_s'] + onset(c['asset']) - ss
                            new_start = WIN[c['beat']][0] + at_local - (onset(v) - vss)
                            if new_start + (meta[v]['dur_s'] - vss) > t1 + 0.0015:
                                c['voices'][k] = {'asset': v, 'len': R6(t1 - new_start)}
                                report.setdefault('variant_window_capped', []).append((c['id'], k))
                            continue
                        vt = v.pop('time', None)
                        if vt:
                            vss = float(v.get('sourceStart', 0))
                            old_on = vt[0] + onset(v['asset']) - vss
                            new_on = WIN[c['beat']][0] + (c.get('at') if 'at' in c else
                                     layout[c['beat']][1]['lead_s'] + onset(c['asset']) - ss)
                            if abs(old_on - new_on) > 0.0015:
                                report['variant_onset_shift_ms'].append((c['id'], k, round((new_on - old_on) * 1000)))
                            vln = vt[1] - vt[0]
                            if abs(vln - (meta[v['asset']]['dur_s'] - vss)) > 0.0015:
                                v['len'] = R6(vln)
                            # speech alignment may push the file later; never let its window pass the
                            # old window/clip end (tail is silence; keeps narration windows disjoint)
                            cap = max(vt[1], t1)
                            at_local = c.get('at')
                            if at_local is None:
                                at_local = layout[c['beat']][1]['lead_s'] + onset(c['asset']) - ss
                            new_start = WIN[c['beat']][0] + at_local - (onset(v['asset']) - vss)
                            play = v.get('len', meta[v['asset']]['dur_s'] - vss)
                            if new_start + play > cap + 0.0015:
                                v['len'] = R6(cap - new_start)
                                report.setdefault('variant_window_capped', []).append((c['id'], k))
                if c.get('voices'):
                    for k, v in list(c['voices'].items()):
                        if not v or isinstance(v, str) or 'len' in v:
                            continue
                        vss = float(v.get('sourceStart', ss))
                        at_local = c.get('at')
                        if at_local is None:
                            at_local = layout[c['beat']][1]['lead_s'] + onset(c['asset']) - ss
                        new_start = WIN[c['beat']][0] + at_local - (onset(v['asset']) - vss)
                        if new_start + (meta[v['asset']]['dur_s'] - vss) > t1 + 0.0015:
                            v['len'] = R6(t1 - new_start)
                            report.setdefault('variant_window_capped', []).append((c['id'], k))
                c.pop('time')
    # post-pass: narration windows disjoint in every mode; nothing starts before the film.
    # (speech alignment can shift a variant file into its neighbour's silent tail: trim the tail)
    placed = []
    for p in frags:
        for run in (frags[p][0].get('audio_runs') or {}).values():
            for c in run:
                if c.get('voices') is None:
                    continue
                ss = float(c.get('sourceStart', 0))
                at_local = c.get('at')
                if at_local is None:
                    at_local = layout[c['beat']][1]['lead_s'] + onset(c['asset']) - ss
                S = WIN[c['beat']][0]
                vs = [('primary', None, c['asset'], ss, c.get('len'))]
                for k, v in (c.get('voices') or {}).items():
                    if v:
                        o = {'asset': v} if isinstance(v, str) else v
                        vs.append((k, v, o['asset'], float(o.get('sourceStart', ss)), o.get('len')))
                for k, v, aid, vss, vln in vs:
                    start = S + at_local - (onset(aid) - vss)
                    play = vln if vln is not None else meta[aid]['dur_s'] - vss
                    placed.append([start, start + play, c, k, v])
    placed.sort(key=lambda x: x[0])
    for i, (start, end, c, k, v) in enumerate(placed):
        cap = placed[i + 1][0] if i + 1 < len(placed) else None
        # only cap against a later clip's window, not another variant of the same clip
        j = i + 1
        while j < len(placed) and placed[j][2] is c:
            j += 1
        cap = placed[j][0] if j < len(placed) else None
        newlen = None
        if cap is not None and end > cap + 0.0005:
            newlen = R6(cap - start)
        if start < 0:                      # skip leading silence so the file starts at the film start
            skip = R6(-start)
            if k == 'primary':
                c['sourceStart'] = R6(float(c.get('sourceStart', 0)) + skip)
                if c.get('len') is not None:
                    c['len'] = R6(c['len'] - skip)
            else:
                if isinstance(v, str):
                    v = {'asset': v}; c['voices'][k] = v
                v['sourceStart'] = R6(float(v.get('sourceStart', c.get('sourceStart', 0))) + skip)
                if newlen is not None:
                    newlen = R6(newlen - skip)
            report.setdefault('film_start_skip', []).append((c['id'], k, skip))
        if newlen is not None and newlen > 0:
            if k == 'primary':
                c['len'] = newlen
            else:
                if isinstance(v, str):
                    v = {'asset': v}; c['voices'][k] = v
                v['len'] = newlen
            report.setdefault('window_disjoint_cap', []).append((c['id'], k))
    # ---- assets: file properties ------------------------------------------------------
    for aid, m in meta.items():
        a = assets[aid][1]
        a['dur_s'] = m['dur_s']; a['speech_s'] = m['speech_s']; a['sha256'] = m['sha256']
    # ---- compartments: drop layout, unit start/end ------------------------------------
    for p in frags:
        d = frags[p][0]
        d.pop('layout', None)
        for u in d.get('units', []):
            u.pop('start', None); u.pop('end', None)
            u['src_complete'] = True     # every beat/layer carries src; validator ERRORs if one is removed
    # ---- root -------------------------------------------------------------------------
    root['units'] = [u for u in root.get('units', [])
                     if '$include' in u or (u.get('beats') and len(u['beats']) == 2)]
    for u in root['units']:
        u.pop('start', None); u.pop('end', None)
        if 'id' in u:
            u['src_complete'] = True
    al = root.get('audio_layer') or {}
    al.pop('start', None)
    if al:
        al['why'] = ('Hadi 2026-12-13 14:04 EST: audio layer first. Every unit after the picture stretch is a '
                     'compartment of beats with their own takes and pause values (no picture yet), so the live '
                     'link plays the whole video at least as audio. Beat compartments (2026-12-13): no film '
                     'time is stored; the sequence is derived from the beats in order (JSON_COMPARTMENTS.md).')
    integ = root.get('integration') or {}
    integ['playUntil'] = order[-1]
    integ['playUntil_why'] = ('Live plays to the end of this beat id (derived time; follows pauses/inserts). '
                              'A beat id, never seconds. ?full=1 ignores it.')
    root['sequence'] = {
        'model': 'beat-compartments/1',
        'why': ('Hadi 2026-12-13 15:58: film time is never stored below the root. Beats are an ordered '
                'sequence of closed compartments in beat-local seconds; the compiler derives every start by '
                'summing durations. One speech onset per beat for every voice mode; cross-beat items anchor '
                'to beat ids; pauses are values. Schema: plans/context/JSON_COMPARTMENTS.md. Validator: '
                'tools/validate_scene.py.'),
        'legacy_picture': 'beats with timing.src show the root picture tree (its own source timecode) at src[0] + beat-local time, held at src[1]; beats without src show no legacy picture (background only, or their own visual.nodes)',
        'sfx_approved': ['camera-shutter'],
    }
    # music anchors
    mus = root.get('music') or {}
    def anchor(t):
        bid = beat_at(t)
        return [bid, R6(t - WIN[bid][0])]
    for e in mus.get('edits', []):
        if isinstance(e.get('at'), (int, float)):
            e['at'] = anchor(e['at'])
    for a in (mus.get('plan') or {}).get('anchors', []):
        if 'at_s' in a:
            a['at'] = anchor(a.pop('at_s'))
    gen = mus.get('generated') or {}
    gen.pop('end_s', None); gen.pop('closing_downbeat_s', None)
    if gen:
        gen['note'] = 'derived: end = last beat end; closing downbeat = last edit at + its bars (tools/music_fill.py)'
    if (mus.get('plan') or {}).get('rule'):
        mus['plan']['rule'] = ('Edits are GENERATED and anchored to beats: run tools/music_fill.py --write in the '
                               'same commit whenever a pause/take changes (validator fails on stale edits). '
                               'Never hand-edit music.edits; never write a film second.')
    # readme of fragments that mention generated times
    for p in frags:
        d = frags[p][0]
        if isinstance(d.get('_readme'), list):
            d['_readme'] = [x for x in d['_readme']]
    print(json.dumps(report, indent=1)[:4000])
    print('beats', len(order), 'clips', len(clips_old), 'assets measured', len(meta))
    if write:
        for p, (d, ind, nl) in frags.items():
            save(p, d, ind, nl)
        save(root_p, root, rind, rnl)
        print('WROTE')
    return 0


if __name__ == '__main__':
    sys.exit(main())
