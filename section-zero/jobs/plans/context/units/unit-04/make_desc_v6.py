#!/usr/bin/env python3
"""Unit 4 desc_v6.json from desc_v5.json + the LIVE v97 clock (UPDF-99-U04 v6, 2026-12-13 ~16:20 EST).
Clock = live v97 (12f52f4b) MIXED mode: voice clip windows from work/u234-99/liveclock.json, real file durations and
word times from live_words_u04.json (asr_live_u04_words.py, faster-whisper small.en word timestamps on the live takes),
beat windows from the live tree (b036-040.json, unit-04.json). Every line also carries its BEAT-LOCAL offset (voice onset
relative to its beat start) so it stays valid after the JSON re-compartment (BRIEF UPDATE 16:12). voices.ravi.time is
never read. Panel moment (F7) = end of the panel's OWN spoken span - 0.25 s, defined for every panel incl. multi-panel
beats. Text edits per panel live in V6_TEXT below (moves rewritten without cut/staging clock numbers).
usage: python3 make_desc_v6.py  (then build_pdf_u04_v6.py)"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
W = os.path.expanduser('~/workspace/section-zero/polish/work')
LIVE = W + '/audio-layer/live/system/scenes/section-zero'
D = json.load(open(H + '/desc_v5.json'))
WORDS = {r['beat']: r for r in json.load(open(H + '/live_words_u04.json'))}
CLOCK = json.load(open(W + '/u234-99/liveclock.json'))
LIVE_V = json.load(open(H + '/live_visual_u04.json'))  # what the live film shows per beat (JSON keys + live frames)
beats_live = {}
for f in ('b031-035.json', 'b036-040.json', 'unit-04.json', 'unit-05.json'):
    for b in json.load(open(f'{LIVE}/{f}'))['beats']: beats_live[b['id']] = (b['start'], b['end'], (b.get('written') or {}).get('narration'))
locked = {}
for l in open(H + '/TRANSCRIPT_LOCKED.md'):
    m = re.match(r'^(B0\d\d)(?: s2)?\s{2,}(.+?)(?:\s{3,}(?:EDIT|\(closing).*)?$', l.rstrip())
    if m: locked[m.group(1)] = m.group(2).strip()
locked['B036'] = 'You guessed it again. ' + locked['B036']  # hinge-in s1 (Unit 3 last line) + locked s2
norm = lambda s: re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('\u2019', "'")).split()
def diff(a, b):
    import difflib
    A, B = norm(a), norm(b); out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B).get_opcodes():
        if op != 'equal': out.append(f"{op}: locked \"{' '.join(A[i1:i2])}\" / heard \"{' '.join(B[j1:j2])}\"")
    return out
clip_of = {r['beat'] or ('B0' + r['clip'][-2:]): r for r in CLOCK}
order = ['B035.1', 'B036', 'B037', 'B038', 'B039', 'B040', 'B041', 'B042', 'B043', 'B044', 'B045', 'B046', 'B047', 'B048']
beats = {}
live_check = []
for i, b in enumerate(order):
    w = WORDS[b]; bs, be, narr = beats_live[b]
    t0c, t1c, dur = w['t0'], w['t1'], w['dur']
    nxt = order[i + 1] if i + 1 < len(order) else 'B049'
    nt0 = clip_of[nxt]['t0'] if nxt in clip_of else [r for r in CLOCK if r['clip'] == 'voice-b049'][0]['t0'] if any(r['clip'] == 'voice-b049' for r in CLOCK) else None
    if nt0 is None:  # B049 is in unit-05 audio run, not in liveclock (Units 2-4 only): read it from the live tree
        u5 = json.load(open(f'{LIVE}/unit-05.json'))
        nt0 = [c for c in u5['audio_runs'][list(u5['audio_runs'])[0]] if c['id'].startswith('voice')][0]['time'][0]
    gap = round(nt0 - (t0c + dur), 3)
    sp0, sp1 = w['words'][0]['s'], w['words'][-1]['e']
    if b == 'B035.1': continue
    lk = locked[b]; dd = diff(lk, w['asr'])
    meaningful = [x for x in dd if not re.fullmatch(r'.*locked "(too|the|it)" / heard "(too|the|it)".*', x)]
    beats[b] = dict(t0=round(sp0, 2), t1=round(sp1, 2), clip=[round(t0c, 3), round(t0c + dur, 3)], dur=dur,
                    win=[round(bs, 3), round(be, 3)], local=round(t0c - bs, 3), local_speech=[max(0.0, round(sp0 - bs, 2)), round(sp1 - bs, 2)],
                    text=lk, heard=w['asr'], heard_diff=meaningful, heard_mismatch=bool(meaningful), live_json_narration=narr,
                    gap_to_next=gap, next=nxt, overlap=gap < 0, voice=w['voice'], src=w['src'],
                    live_picture=LIVE_V[b])
    old = D['beats'].get(b, {}); beats[b]['proposed'] = old.get('proposed', ''); beats[b]['proposed_src'] = old.get('proposed_src', '')
    live_check.append((f"{b} · beat {bs:.2f}–{be:.2f} · clip {t0c:.3f}+{dur:.3f}={t0c + dur:.3f} s (beat-local onset +{t0c - bs:.3f}) · gap to {nxt} {gap:+.3f} s" + (' · OVERLAP' if gap < 0 else ''),
                       ('HEARD = LOCKED (ASR, punctuation ignored)' if not meaningful else 'FILM DEFECT — live take does NOT say the locked words. Locked: “' + lk + '” Heard: “' + w['asr'] + '” (' + '; '.join(meaningful) + ')')
                       + f"  Live JSON narration: “{narr}”.  Live picture: {LIVE_V[b]}"))
# panels
P = D['panels']; V6 = json.load(open(H + '/v6_panel_text.json'))
by_beat = {}
for p in P: by_beat.setdefault(p['beat'], []).append(p)
for b, ps in by_beat.items():
    ws = WORDS[b]['words']; toks = [norm(x['w'])[0] if norm(x['w']) else '' for x in ws]
    starts = [0]
    for p in ps[1:]:
        first = norm(' '.join(p['balloon_text']))[0]
        k = next(j for j in range(starts[-1] + 1, len(toks)) if toks[j] == first)
        starts.append(k)
    starts.append(len(ws))
    bs = beats_live[b][0]
    for p, a, z in zip(ps, starts, starts[1:]):
        p['t0'], p['t1'] = round(ws[a]['s'], 2), round(ws[z - 1]['e'], 2)
        p['local0'], p['local1'] = max(0.0, round(ws[a]['s'] - bs, 2)), round(ws[z - 1]['e'] - bs, 2)
        p['frame_t'] = round(p['t1'] - 0.25, 2)
        p['heard'] = ' '.join(x['w'] for x in ws[a:z])
        t = V6[str(p['panel'])]
        p['moves'] = t['moves']; p['film'] = t['film']; p['live'] = t['live']
        p['audio_owed'] = False
        if 'moment_note' in t: p['moment_note'] = t['moment_note']
for k in ('keepout',): pass
D['version'] = 'v6'; D['beats'] = beats; D['live_check'] = live_check
D['clock'] = 'live v97 (12f52f4b), mixed mode; beat-local offsets = voice onset - live beat start'
D['red_lines'] = [beats['B036']['t0'], beats['B048']['t1']]
D['timeline_note'] = (f"Clock: live v97 (12f52f4b), mixed mode. Red lines: unit speech {beats['B036']['t0']:.1f}–{beats['B048']['t1']:.1f} s "
                      f"(B036 clip opens with the hinge \"You guessed it again.\"). Bars = live beat windows; green = spoken span (word times); "
                      f"pink beat / red outline = live take says pre-lock words (film defect). B040–B048 are audio-only in live (no picture).")
for _p in D['panels']:  # fresh_check_v9 (18:20): with the comic's own content protected, P17 only has the right column free -> split at the sentence break (short question first, top-to-bottom)
    if _p['panel'] == 17: _p['balloons'] = ["Where could its arrow go?", "There's no direction left in this room that's perpendicular to all three."]
# fresh_check_v9 v10 (2026-12-13): faint tag plaques / ghost boat / tray back rim as keep-outs (measured 0-5.6 px native before)
_K = {10: [[0.70, 0.33, 0.79, 0.445]], 12: [[0.70, 0.33, 0.79, 0.445], [0.65, 0.44, 0.815, 0.535], [0.075, 0.04, 0.245, 0.175]],
      13: [[0.70, 0.33, 0.79, 0.445], [0.65, 0.44, 0.815, 0.535], [0.30, 0.672, 1.0, 0.80], [0.075, 0.04, 0.245, 0.175], [0.21, 0.37, 0.34, 0.47]], 16: [[0.375, 0.20, 0.398, 0.70]], 14: [[0.76, 0.66, 0.93, 0.80]]}
_K2 = {12: [[0.558, 0.643, 0.680, 0.743]], 16: [[0.46, 0.34, 0.56, 0.40], [0.56, 0.37, 0.67, 0.46]]}  # fresh v12: cutter plaque, pale carrack arrow (already padded)
for _p in D['panels']:
    for _k in _K2.get(_p['panel'], []):
        if _k not in _p['keepout']: _p['keepout'].append(_k)
for _p in D['panels']:
    for _k in _K.get(_p['panel'], []):
        _k = [round(_k[0] - 9 / 1606, 4), round(_k[1] - 9 / 903, 4), round(_k[2] + 9 / 1606, 4), round(_k[3] + 9 / 903, 4)]  # +9 panel px = 7.2 native >= 6 (keep-outs get no mask dilation)
        if _k not in _p['keepout']: _p['keepout'].append(_k)
json.dump(D, open(H + '/desc_v6.json', 'w'), indent=1)
for b, v in beats.items(): print(b, v['t0'], v['t1'], 'local', v['local'], 'gap', v['gap_to_next'], 'MISMATCH' if v['heard_mismatch'] else 'ok', v['heard_diff'])
for p in P: print('P%d' % p['panel'], p['beat'], p['t0'], p['t1'], p['local0'], p['frame_t'], '|', p['heard'])
# CLOCK_TABLE.md (v6): live v97 mixed-mode clock, beat-local offsets; v5 staging table kept as CLOCK_TABLE_v5.md
cut = {}
for l in open(H + '/CLOCK_TABLE_v5.md'):
    c = [x.strip() for x in l.split('|')]
    if len(c) > 9 and c[1].startswith('B0'): cut[c[1]] = c[8]
rows = ['# Unit 4 — CLOCK_TABLE v6 (one clock): live v97 (12f52f4b), mixed mode, + beat-local offsets',
        'Built by make_desc_v6.py (UPDF-99-U04 v6, 2026-12-13 EST). Sources: live beat windows = work/audio-layer/live/system/scenes/section-zero/b036-040.json + unit-04.json `beats[].start/end`; '
        'voice clip = work/u234-99/liveclock.json (mixed-mode default asset, t0) + real file duration; speech = word times (live_words_u04.json, faster-whisper small.en on the live takes, ±0.15 s). '
        'Beat-local = time minus the live beat start (stays valid after the JSON re-compartment). voices.ravi.time is NOT read. Cut column = ChatGPT cut clock (CLOCK.md), reference only, never used in the PDF.',
        '', '| Beat | Panels | live beat start–end | clip t0 (beat-local) | clip end = t0+dur | speech t0–t1 | speech beat-local | gap to next clip | heard = locked | cut speech (ref) |',
        '|---|---|---|---|---|---|---|---|---|---|']
pan = {}
for p in P: pan.setdefault(p['beat'], []).append('P%d' % p['panel'])
for b, v in beats.items():
    rows.append(f"| {b} | {','.join(pan[b])} | {v['win'][0]:.3f}–{v['win'][1]:.3f} | {v['clip'][0]:.3f} (+{v['local']:.3f}) | {v['clip'][1]:.3f} | {v['t0']:.2f}–{v['t1']:.2f} | +{v['local_speech'][0]:.2f}–{v['local_speech'][1]:.2f} | {v['gap_to_next']:+.3f} → {v['next']}{' OVERLAP' if v['overlap'] else ''} | {'yes' if not v['heard_mismatch'] else 'NO (pre-lock take)'} | {cut.get(b, '')} |")
ov = [b for b, v in beats.items() if v['overlap']]; mm = [b for b, v in beats.items() if v['heard_mismatch']]
rows += ['', f"Result: {len(beats)}/13 beats timed on live v97; overlaps (t0+real duration > next t0): {', '.join(ov) if ov else 'none'}; live takes not saying the locked words: {', '.join(mm) if mm else 'none'}.",
         'Panel moment (every panel, incl. multi-panel beats) = end of that panel\'s own spoken span − 0.25 s on this clock. Panel art was drawn from staging (muse/sz-next) frames; live v97 shows the older live picture for B036–B039 and no picture for B040–B048 (see desc_v6.json live_check).']
open(H + '/CLOCK_TABLE.md', 'w').write('\n'.join(rows) + '\n')
