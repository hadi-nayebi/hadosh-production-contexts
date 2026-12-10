#!/usr/bin/env python3
"""Final round integration (Beats 001-035): image assets + clean audio + B007 stretch / delta shift + snapshot.

  python3 tools/integrate_final.py [--skip-motion]

Deterministic and re-runnable. It first rebuilds the motion stage
(tools/final_round_fixes.py: batch-7 record -> section-zero-b001-035.final.json, never edits the batch-7 file),
then applies, as plain JSON edits:

  1. IMAGE ASSETS   scratch-final/assets/REPLACEMENTS.json: each asset id is repointed (src + sha256 + provenance
                    note) to its remade file in assets/opening/muse/final/. Ids that named a stand-in or the old
                    wording are renamed (upright-transformer -> upright-language-models, standin-label-* -> label-*),
                    and every node that used them follows. Label canvases that grew by 12 px a side get their new box;
                    nodes whose x/y tracks place them absolutely are shifted by the same amount, so the lettering
                    stays where it was on screen.
  2. AUDIO          scratch-final/audio/audio.final.json (new timeline): scene.audio replaced (voice = one clean
                    file per line, music = the real score only), its assets added, every voice clip -1 dB
                    (x0.891: the mix's true peak hit -0.2 dBFS), stand-in beds / sfx / dialogue stems removed from
                    assets when nothing references them, beats get their new windows and clip lists.
  3. B007 + DELTA   root "clock" (scene T -> film-local t): identity up to 29.4 s, then B007's still stretch
                    (sign up, lamp on, nothing moving) is held longer, then the CRT/Google/lamp-off part runs a little
                    slower so Google lands on the spoken "Google"; after B007 local = T - delta. Everything evaluated
                    in SCENE time (signals, grade keys, duration, story times) is moved by delta after 31.333 s;
                    say-* cues are re-read from word_times.json (new timeline).
  4. SNAPSHOT       if assets/opening/muse/final/snapshot-6322.webp exists (made by tools/snapshot_b031_035.py from
                    a render of THIS scene at frame 6322 = old 6258 + delta), print-photo uses it, and its node
                    grade becomes T_print . inv(G_stage): the stage grade the snapshot already carries is undone
                    exactly and the print keeps the tone measured on the cut (T_print, derived from the batch-7 file).
  5. B033           "Now, back to the tray." has no clean take: slot left free, noted; lines.json text corrected.
  6. MUSIC (F10)    Hadi 2026-12-10 13:55 / 13:58: the score becomes ONE continuous music track (top-level "music":
                    measured bar grid, edit list in bars, sidechain-style auto-duck computed by the player/capture from
                    the voice clips, no hand-typed volume keys); the 7 per-clip score pieces and their gainKeys are
                    removed from "audio" and from the beats' clip lists. Top-level "master": static gain to the
                    -14 LUFS (ITU-R BS.1770 / EBU R128) streaming target + oversampled true-peak limiter at -1 dBTP.
"""
import json, copy, hashlib, pathlib, subprocess, sys, argparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCENES = ROOT / 'system' / 'scenes'
BASE = SCENES / 'section-zero-b001-035.json'
FINAL = SCENES / 'section-zero-b001-035.final.json'
SCR = pathlib.Path.home() / 'workspace' / 'section-zero' / 'polish' / 'scratch-final'
REPL = SCR / 'assets' / 'REPLACEMENTS.json'
AUDIO = SCR / 'audio' / 'audio.final.json'
WORDS = SCR / 'audio' / 'word_times.json'
SNAP = 'assets/opening/muse/final/snapshot-6322.webp'
sys.path.insert(0, str(ROOT / 'tools'))
from scene_motion import sample  # same sampling rules as player.js

VOICE_TRIM = 0.891          # -1 dB on every voice clip
B007_OLD = (23.9, 31.333)
LOG = []


def log(step, path, what):
    LOG.append({'step': step, 'path': path, 'what': what})


def walk(n):
    yield n
    for c in n.get('children', []):
        yield from walk(c)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def refs(s):
    """asset ids referenced by nodes and audio."""
    out = set()
    for n in walk(s['root']):
        for k in ('asset', 'mask'):
            if n.get(k): out.add(n[k])
        for f in n.get('frames') or []: out.add(f[1])
        for v in n.get('views') or []: out.add(v[0])
    for a in s.get('audio', []): out.add(a['asset'])
    return out


# ------------------------------------------------------------------ 1. image assets
RENAME = {'upright-transformer': 'upright-language-models', 'upright-transformer-warm': 'upright-language-models-warm',
          'standin-label-size': 'label-size', 'standin-label-longer-history': 'label-longer-history',
          'standin-label-more-recent': 'label-more-recent'}


def step1(s):
    R = json.load(open(REPL))
    A = s['assets']
    for r in R['replacements']:
        aid = r['asset_id']
        if '(option)' in aid:
            log(1, 'assets', f'{r["new_src"]} kept on disk as the serif alternative of "anything" (unused; Hadi to decide)')
            continue
        f = SCENES / r['new_src']
        assert f.is_file(), f
        assert sha(f) == r['sha256'], f'sha mismatch {f}'
        new = RENAME.get(aid, aid)
        prov = r.get('provenance') or {}
        note = ('Muse final round 2026-12-10 (remade asset, replaces ' + A[aid]['src'] + '). '
                + prov.get('method', '') + ('; sources: ' + ', '.join(prov['sources']) if prov.get('sources') else '')
                + ('; font: ' + prov['font'] if prov.get('font') else ''))
        if aid == 'upright-transformer':
            note += '. Final wording LANGUAGE MODELS (Hadi approved 2026-12-10).'
        if aid == 'anything-word-glazed':
            note += ('. Sans lettering for consistency with the other tags; a serif version matching the cut is '
                     'kept at assets/opening/muse/final/anything-word-glazed-serif.webp for Hadi to choose.')
        A.pop(aid)
        A[new] = {'src': r['new_src'], 'sha256': r['sha256'], 'note': note}
        for n in walk(s['root']):
            if n.get('asset') == aid:
                n['asset'] = new
        log(1, f'assets.{new}', f'{aid} -> {r["new_src"]}')
        bc = r.get('box_change')
        if bc:
            ox, oy, ow, oh = bc['old_box']; nx, ny, nw, nh = bc['new_box']
            for n in walk(s['root']):
                if n.get('id') in bc['applies_to']:
                    assert n['box'] == bc['old_box'], (n['id'], n['box'])
                    n['box'] = list(bc['new_box'])
                    for k, d in (('x', nx - ox), ('y', ny - oy)):
                        t = (n.get('tracks') or {}).get(k)
                        if isinstance(t, list):
                            n['tracks'][k] = [[q[0], q[1] + d] + q[2:] for q in t]
                        elif isinstance(t, (int, float)):
                            n['tracks'][k] = t + d
                    log(1, f'{n["id"]}.box', f'{bc["old_box"]} -> {bc["new_box"]} (x/y tracks shifted the same; {bc["why"]})')
    # node notes that still call a remade asset a stand-in
    import re
    done = {RENAME.get(r['asset_id'], r['asset_id']) for r in R['replacements']}
    for n in walk(s['root']):
        uses = {m.get('asset') for m in walk(n)} & done
        if uses and 'STAND-IN' in n.get('why', ''):
            w = re.sub(r'\s*STAND-IN\b[^.]*\.?(\s*replace with [^.]*\.?)?', '', n['why']).strip()
            n['why'] = (w + ' Remade asset (final round 2026-12-10).').replace('while the Transformer is named', 'while LANGUAGE MODELS lights up')
            log(1, f'{n.get("id")}.why', 'stand-in note removed (asset remade)')
    # any remaining STAND-IN notes on assets that are now remade are gone by construction; report leftovers
    left = [k for k, v in A.items() if 'STAND-IN' in v.get('note', '') and k in refs(s)]
    return left


# ------------------------------------------------------------------ 2. audio
def step2(s):
    F = json.load(open(AUDIO))
    D = F['delta_after_b007']
    old_audio_assets = {a['asset'] for a in s['audio']}
    clips = copy.deepcopy(F['audio'])
    for c in clips:
        if c['asset'] != 'workshop-score':
            c['gain'] = round(c['gain'] * VOICE_TRIM, 4)
            c['why'] = (c.get('why', '').strip() + ' Gain includes -1 dB (x0.891) on every voice clip so the mix peaks below -1 dBFS.').strip()
    s['audio'] = clips
    for k, v in F['assets'].items():
        assert (SCENES / v['src']).is_file(), v['src']
        assert sha(SCENES / v['src']) == v['sha256'], v['src']
        s['assets'][k] = v
    used = refs(s)
    for k in sorted(old_audio_assets - used):
        log(2, f'assets.{k}', f'removed (no longer referenced: {s["assets"][k]["src"]})')
        s['assets'].pop(k)
    log(2, 'audio', f'{len(clips)} clips from audio.final.json (voice x{VOICE_TRIM}); stand-in beds, sfx and stems removed')
    return F, D


def beat_audio_text(F, bid, clips, s):
    by = {a['id']: a for a in s['audio']}
    voice = [c for c in clips if c in by and by[c]['asset'] != 'workshop-score']
    srcs = [s['assets'][by[c]['asset']]['src'] for c in voice]
    out = {'voice': 'clean voice-only file(s), one per line: ' + ', '.join(srcs) if srcs else 'none',
           'music': 'the real score (assets/audio/score/workshop-score.mp3); no stand-in beds',
           'sfx': [], 'sfx_note': 'no sound effects (Hadi, 2026-12-10)', 'clips': clips}
    if bid == 'B033':
        out['missing'] = ('"Now, back to the tray." has no clean take yet (requested from ChatGPT); its slot is left free '
                          '(about 212.9-214.1 s). The B033b file holds only "Can you spot another pair whose arrows point in similar directions?".')
    return out


# ------------------------------------------------------------------ 3. B007 stretch + delta shift
def step3(s, F, D):
    a0, a1 = B007_OLD
    n0, n1 = F['b007_window_new']
    assert abs(n0 - a0) < 1e-6 and abs(n1 - (a1 + D)) < 2e-3
    # piecewise clock: [scene T, film-local t]. Breakpoints sit where nothing moves (checked with scene_motion):
    #  - up to 29.4 s identity: the words/numbers pulses, the lamp warming (27.9-29.03) and the sign rising
    #    (28.7-29.27) already land on "words", "numbers", "language models" in the new take;
    #  - 29.4 -> 31.35 s: film time 29.4 -> 29.78, a still frame (sign up, lamp lit, CRT holding) while the
    #    narration says "built on the transformer that researchers";
    #  - 31.35 -> 33.478 s: film time 29.78 -> 31.333 (x0.73): the fork diagram fades, Google is revealed on
    #    the spoken "Google" (32.02 s), the lamp goes out (32.4-33.16 s) before B008 begins;
    #  - after: t = T - delta (the player extrapolates the last segment with slope 1).
    # DV: the visual shift is delta rounded to whole frames (64/30 = 2.1333 s, 11.7 ms less than the audio's
    # 2.145 s), so every later visual is sampled on exactly the batch-7 frame grid (per-frame keys stay on frames;
    # a 0.35-frame phase shift made the smoothness check see sampling stutters). 11.7 ms is far below audibility.
    DV = round(D * 30) / 30
    s['root']['clock'] = [[0, 0], [29.4, 29.4], [31.35, 29.78], [round(a1 + DV, 6), a1]]
    s['root']['clock_why'] = ('B007 has a longer take (+%.3f s). The film clock holds the still moment after LANGUAGE MODELS '
                              'lights up, so the sign/lamp land on "language models" and Google on "Google"; every later '
                              'visual runs at T - %.4f s (delta rounded to whole frames), in step with the voice. Node times below '
                              'the root are film-local (the batch-7 timeline).' % (D, DV))
    log(3, 'root.clock', json.dumps(s['root']['clock']))
    # cues used by signals (scene time) -> from word_times.json (new timeline)
    W = json.load(open(WORDS))['beats']
    want = {'say-numbers-b007': ('B007', 'numbers', 0), 'say-four-b010': ('B010', 'four', 0),
            'say-numbers-b021': ('B021', 'numbers', 0), 'say-galleon-b024': ('B024', 'galleon', 0),
            'say-canoe-b032': ('B032', 'canoe', 0), 'say-kayak-b032': ('B032', 'kayak', 0),
            'say-canoe-b032b': ('B032', 'canoe', 1), 'say-houseboat-b034': ('B034', 'houseboat', 0),
            'say-speedboat-b034': ('B034', 'speedboat', 0)}
    body = json.dumps(s['root']) + json.dumps(s['tracks'])
    for cue, (b, word, occ) in want.items():
        hits = [w['t'] for w in W[b] if w['word'].strip('.,?!').lower() == word]
        t = round(hits[occ], 3)
        old = s['cues'][cue]
        exp = old + (D if old >= a1 else 0)
        assert abs(t - exp) < 0.02, (cue, t, exp)
        assert ('"%s"' % cue) not in body, cue + ' is used in film time too'
        s['cues'][cue] = t
        log(3, f'cues.{cue}', f'{old} -> {t} (word onset, new timeline)')
    for k, sp in s['signals'].items():  # every other signal must sit before B007's end (bounces of B001-B003)
        at = sp['at']
        tt = s['cues'][at] if isinstance(at, str) else at
        while isinstance(tt, str): tt = s['cues'][tt]
        if isinstance(tt, list): tt = s['cues'][tt[0]] + tt[1]
        assert k.startswith('pulse-') or tt < a0, (k, tt)
    old_dur = s['duration']
    # grade keys (scene time)
    for k in s['grade']['keys']:
        if k[0] >= a1: k[0] = round(k[0] + DV, 6)
    s['grade']['keys'][-1][0] = round(old_dur + D, 6)
    log(3, 'grade.keys', 'keys after 31.333 s moved by +%.4f s (whole frames); end key at the new duration' % DV)
    s['duration'] = round(old_dur + D, 3)
    assert abs(s['duration'] - F['duration_new']) < 1e-6
    # story times
    BA = F['beat_audio']
    for b in s['beats']:
        if b['id'] in BA:
            b['start'], b['end'] = BA[b['id']]['window_new']
            b['audio'] = beat_audio_text(F, b['id'], BA[b['id']]['clips'], s)
        else:
            for k in ('start', 'end'):
                if isinstance(b.get(k), (int, float)) and b[k] >= a1 - 1e-6: b[k] = round(b[k] + D, 3)
    for u in s['units']:
        for k in ('start', 'end'):
            if isinstance(u.get(k), (int, float)) and u[k] >= a1 - 1e-6: u[k] = round(u[k] + D, 3)
    log(3, 'beats/units', 'B001-B035 windows from audio.final.json; later beats and units +%.3f s' % D)
    # B007 editorial text: the final take and sign
    b7 = next(b for b in s['beats'] if b['id'] == 'B007')
    b7['title'] = 'Words, numbers and language models'
    b7['written']['narration'] = ('Starting with what you already know about words and numbers, you can discover some of the '
                                  'reasoning behind language models, built on the transformer that researchers at Google introduced.')
    b7['written']['on_screen_text'] = ['LANGUAGE MODELS', 'Google']
    b7['written'].pop('narration_note', None)
    b7['written']['narration_source'] = 'final take B007_voice_language-models.wav (Hadi approved 2026-12-10 12:09)'
    for L in b7['visual']['layers']:
        if L['layer'] == 'title':
            L['why'] = 'LANGUAGE MODELS rises on the back bench on the spoken "language models"; warmed by the bulb'
    for k in ('_readme',):
        s[k] = [x.replace('3:58.000', '4:00.145') for x in s[k]]
    s['title'] = s['title'].replace('3:58.000', '4:00.145')


# ------------------------------------------------------------------ 4. snapshot
def mat(l):
    import numpy as np
    A = np.eye(5); A[:4, :] = np.array(l, float).reshape(4, 5); return A


def stage_grade(spec, T):
    gk = spec['grade']['keys']
    return mat([sample([[k[0], k[1][i]] + k[2:] for k in gk], T, 0) for i in range(20)])


def step4(s):
    import numpy as np
    base = json.load(open(BASE))
    n_old = next(n for n in walk(base['root']) if n.get('id') == 'print-photo')
    # batch-7: snapshot = render frame 6258 (stage grade G_b7(208.6) baked in); node grade = T_print . inv(G_b7)
    T_print = mat(n_old['grade']) @ stage_grade(base, 6258 / 30)
    node = next(n for n in walk(s['root']) if n.get('id') == 'print-photo')
    if not (SCENES / SNAP).is_file():
        log(4, 'print-photo', 'snapshot not made yet: kept motion-stage asset/grade')
        return False
    G = stage_grade(s, 6322 / 30)
    G2 = stage_grade(s, 212.0)
    assert np.allclose(G, G2), 'stage grade not held over the print'
    N = T_print @ np.linalg.inv(G)
    s['assets']['snapshot-6322'] = {
        'src': SNAP, 'sha256': sha(SCENES / SNAP),
        'note': 'B033 print picture: the final scene\'s own render at frame 6322 (210.733 s = batch-7 frame 6258 + delta, '
                'the last frame before the shutter flash), crop [86,145,1134,532]; tools/snapshot_b031_035.py. No pixel from the cut.'}
    old_asset = node['asset']
    node['asset'] = 'snapshot-6322'
    node['grade'] = [round(float(x), 5) for x in N[:4, :].reshape(-1)]
    node['why'] = ('the snapshot (the system\'s own frame). Its grade = T_print . inv(G_stage): it undoes exactly the held stage '
                   'grade the frame already carries and keeps the print tone measured on the cut (slightly more contrast).')
    if old_asset not in refs(s):
        s['assets'].pop(old_asset, None)
    log(4, 'print-photo', f'asset {old_asset} -> snapshot-6322; grade = T_print . inv(G_stage)')
    return True


# ------------------------------------------------------------------ 5. lines.json correction
def step5():
    p = SCENES / 'assets' / 'voice' / 'lines' / 'lines.json'
    L = json.loads(p.read_text())
    for ln in L['lines']:
        if ln.get('file', '').endswith('B033b_back-to-the-tray.wav'):
            ln['text'] = 'Can you spot another pair whose arrows point in similar directions?'
            ln['note'] = ('Corrected 2026-12-10: the file holds only this sentence (despite its name). "Now, back to the tray." '
                          'has no clean take yet; requested from ChatGPT (cloned voice).')
    p.write_text(json.dumps(L, ensure_ascii=False, indent=2) + '\n')


# ------------------------------------------------------------------ 6. music bus + master (F10)
# Grid measured from assets/audio/score/workshop-score.mp3 by tools/measure_music_grid.py (scratch: numbers below).
GRID = {'bpm': 67.994, 'beats_per_bar': 4, 'beat_s': 0.882435, 'bar_s': 3.529739, 'downbeat_s': 0.030,
        'phrase_bars': 4, 'sections_at_bars': [9, 45, 65],
        'measured_by': ('tools/measure_music_grid.py (numpy/scipy): spectral-flux onset envelope, tempo = autocorrelation '
                        'peak (68.0 BPM) refined by a phase-coherent comb, downbeat = beat of the bar with the strongest '
                        'low-band (30-200 Hz) onsets (beat 1: 0.87 vs 0.77/0.56/0.54), then tempo + downbeat fitted by '
                        'least squares to the onset peaks at 63 of 73 bar lines (residual IQR -10..+4 ms, drift first->last '
                        '10 bars -6 ms); an independent 22 kHz pass gave 67.995 BPM / 0.026 s. Phrases: 4 bars (bar '
                        'self-similarity at 4-bar lag 0.59 vs 1-bar 0.35); section changes at bars 9, 45, 65. Ear-proxy: '
                        'downbeat clicks over the music in scratch-final/audio/music_grid_clicks.wav. Confidence: high (+-10 ms).')}
MUSIC_GAIN = 0.60          # unducked bed level (linear); set from the measured speech-over-music target (12-14 dB)
MASTER_GAIN_DB = 5.1       # static gain to -14 LUFS integrated, measured on the pre-master mix (two-pass)


def music_spec(dur):
    g = GRID
    bar = lambda n: g['downbeat_s'] + (n - 1) * g['bar_s']   # file time (= timeline time, played straight) of bar n
    last = int((dur - g['downbeat_s']) // g['bar_s'])          # last whole bar inside the timeline
    return {
        'asset': 'workshop-score', 'gain': MUSIC_GAIN,
        'grid': g,
        'edits': [{'bars': [1, last], 'at': g['downbeat_s'], 'pre_s': g['downbeat_s'], 'xfade_beats': 1,
                   'why': 'played straight, no edits: the score (262.03 s) is longer than the timeline (240.145 s), '
                          'so nothing has to be cut or repeated; Hadi wants continuity. Its section change at bar 9 '
                          '(28.2 s) already lands inside B007\'s "language models" moment.'}],
        'fadeOut': {'at': round(bar(last - 1), 6), 'dur': round(2 * g['bar_s'], 6), 'curve': 'equalPower',
                    'why': 'two-bar equal-power fade that ends exactly on the downbeat closing the last 4-bar phrase '
                           f'(bar {last + 1}), under the final line.'},
        'duck': {'source': 'audio', 'depth_db': -10.0, 'attack_s': 0.12, 'release_s': 0.5, 'preroll_s': 0.1,
                 'hold_s': 0.8, 'curve': 'dB-linear', 'rate_hz': 100,
                 'why': 'sidechain-style dialogue ducking (broadcast practice): every clip in "audio" is dialogue; '
                        'the bed starts dipping 0.1 s before a line, reaches -10 dB in 0.12 s, recovers over 0.5 s '
                        'after it; pauses shorter than 0.8 s stay ducked so the bed never pumps between sentences.'},
        'cues': [],
    }


def step6(s):
    removed = [a['id'] for a in s['audio'] if a['asset'] == 'workshop-score']
    s['audio'] = [a for a in s['audio'] if a['asset'] != 'workshop-score']
    for b in s['beats']:
        au = b.get('audio')
        if au and 'clips' in au:
            au['clips'] = [c for c in au['clips'] if c not in removed]
            if 'music' in au:
                au['music'] = 'the real score as ONE continuous track (top-level "music": bar grid, auto-duck); no stand-in beds'
    s['music'] = music_spec(s['duration'])
    s['master'] = {
        'target': {'integrated_lufs': -14.0, 'true_peak_dbtp': -1.0,
                   'standard': 'ITU-R BS.1770-4 / EBU R128 measurement; YouTube/streaming loudness -14 LUFS'},
        'gain_db': MASTER_GAIN_DB,
        'limiter': {'ceiling_db': -1.5, 'oversample': 4, 'attack_ms': 5, 'release_ms': 50,
                    'why': 'brick-wall limiter run at 4x oversampling (192 kHz), sample ceiling -1.5 dB, so inter-sample '
                           '(true) peaks stay at or below -1 dBTP after the static loudness gain.'},
        'measured_by': 'tools/measure_mix.py (ffmpeg ebur128, two-pass: measure pre-master mix, set gain_db, re-measure)'}
    s['assets']['workshop-score']['note'] = s['assets']['workshop-score']['note'].replace(
        "Shares the clean-dialogue timeline; placed as several clips of this one asset following the cut's piecewise clock.",
        'Played as ONE continuous music track from the top-level "music" object (bar grid, edits in bars, auto-duck).')
    fl = SCENES / 'section-zero-b001-035.final.fixlog.json'
    L = [x for x in json.loads(fl.read_text()) if x.get('fix') != 'F10']
    why = ('Hadi 2026-12-10 13:55 + 13:58: one continuous music track for continuity; edits only on the bar grid; '
           'ducking computed from the dialogue (no hand-typed volume keys); professional practice, not home-made.')
    L += [{'fix': 'F10', 'path': 'audio[score-1..7] + beats[].audio.clips', 'what': f'removed {len(removed)} per-clip score pieces and their gainKeys', 'why': why},
          {'fix': 'F10', 'path': 'music.grid', 'what': f"measured bar grid {GRID['bpm']} BPM, 4/4, bar {GRID['bar_s']} s, first downbeat {GRID['downbeat_s']} s, 4-bar phrases", 'why': why},
          {'fix': 'F10', 'path': 'music.edits', 'what': 'played straight, no edits (bars 1-%d from t=0)' % s['music']['edits'][0]['bars'][1], 'why': why},
          {'fix': 'F10', 'path': 'music.fadeOut', 'what': 'two-bar equal-power fade ending on the downbeat that closes the last phrase', 'why': why},
          {'fix': 'F10', 'path': 'music.duck', 'what': 'sidechain-style auto-duck from every audio clip: -10 dB, attack 0.12 s, release 0.5 s, pre-roll 0.1 s, hold 0.8 s', 'why': why},
          {'fix': 'F10', 'path': 'master', 'what': 'static gain to -14 LUFS integrated + 4x oversampled limiter, true peak <= -1 dBTP', 'why': why},
          {'fix': 'F10', 'path': 'system/compiler/v2/player.html, system/capture/capture2.py, tools/validate_scene.py', 'what': 'generic music bus + duck + master (identical maths), validator checks the edit grid', 'why': why}]
    fl.write_text(json.dumps(L, indent=1, ensure_ascii=False))
    log(6, 'music', f'score clips {removed} + their gainKeys removed; top-level music (played straight, bars 1-'
        f'{s["music"]["edits"][0]["bars"][1]}, fade on the last phrase, duck -10 dB) and master (-14 LUFS, -1 dBTP) added')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--skip-motion', action='store_true')
    ap.add_argument('--src', help='motion-stage file to integrate (default: the final file itself, after the motion rebuild)')
    ap.add_argument('--out', help='write here instead of the final file (atomic replace either way)')
    a = ap.parse_args()
    if not a.skip_motion:
        subprocess.run([sys.executable, str(ROOT / 'tools' / 'final_round_fixes.py')], check=True)
    s = json.load(open(a.src or FINAL))
    assert 'integration' not in s, 'final.json already integrated: run without --skip-motion'
    left = step1(s)
    F, D = step2(s)
    step3(s, F, D)
    snap = step4(s)
    step5()
    step6(s)
    left = [k for k, v in s['assets'].items() if 'STAND-IN' in v.get('note', '') and k in refs(s)]
    s['integration'] = {'by': 'tools/integrate_final.py', 'date': '2026-12-10', 'delta_after_b007': D,
                        'snapshot': snap, 'log': LOG}
    s['provenance'] += (' Final round 2026-12-10: motion/defect fixes (tools/final_round_fixes.py), then remade image '
                        'assets, clean per-line voice + real score, B007 final take with a root clock (+%.3f s), '
                        'snapshot from the final scene (tools/integrate_final.py).' % D)
    out = pathlib.Path(a.out) if a.out else FINAL
    tmp = out.with_suffix('.tmp'); tmp.write_text(json.dumps(s, ensure_ascii=False, indent=1)); tmp.replace(out)
    print('integrated:', len(LOG), 'changes; stand-in notes left on referenced assets:', left, '; snapshot:', snap)


if __name__ == '__main__':
    main()
