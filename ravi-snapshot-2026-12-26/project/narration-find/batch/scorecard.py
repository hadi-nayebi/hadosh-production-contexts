#!/home/hatch/workspace/tools/audioenv/bin/python
"""scorecard.py — score combined Chatterbox takes after fetch + split (BATCH-PIPELINE §5 steps 4 and 7).

Free, local, no network.  Run with the audio venv python (librosa pYIN for pitch):
  ~/workspace/tools/audioenv/bin/python scorecard.py TAKES_DIR [--ref REF.mp3] [--json OUT.json]
  ~/workspace/tools/audioenv/bin/python scorecard.py --take WAV --request REQ.json --split SPLIT.json [--name N] ...

TAKES_DIR = narration-find/batch/takes/<request>/ as written by `fal_submit.py fetch`:
  takes.jsonl (one line per take), request.json (locked beats in play order),
  take-<n>.wav, and split.py output split-<n>/<request>-split.json for each take.
  A take without split output is scored FAIL on the split-dependent rules.

Rules per take (PASS / FAIL / FLAG):
  R1 length    duration < 38 s, the last beat's heard words end on the locked last word,
               and the take does not end mid-sound (last 50 ms below -45 dBFS)
  R2 pace      articulation rate = syllables of the LOCKED text / speech time (lead/trail silence
               trimmed, internal pauses >= 0.25 s removed).  Take: 4.8-5.4 PASS, else within
               approved 4.38-6.10 FLAG, else FAIL.  Each beat: outside approved 5-95 pct (4.60-6.28) FLAG, outside approved
               min/max ±0.1 (4.15-6.55) FAIL; beats with < 1.5 s speech only ever FLAG.
  R3 drift     first vs last beat: pace >10 % apart FLAG; median pitch >1 st FLAG, >2.4 st FAIL
  R4 pitch     median F0 of the take within 1 semitone of the approved reference clip
  R5 question  each "?" beat: end rise = median F0 of last 300 ms voiced vs rest of beat (octave
               errors folded).  Falls below -1 st -> FLAG for listening (never FAIL: most approved
               questions are level or falling, see calibration.json)
  R6 gaps      split cuts with a gap < 120 ms are run-together sentences -> FLAG (solo take)
  R0 split     split.py ok (every cut in silence, every beat word-for-word) -> else FAIL

Ranking: fewest FAILs, then fewest FLAGs, then closest to 5.1 syll/s and to the reference pitch.
The reference clip path is printed as a file name only; its private source link is never read here.
Exit 0 = at least one take with no FAIL; 1 = no take passes.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REF_DEFAULT = None  # resolved from ../fal-urls/*approved-unit-one-voice.mp3
# Bands calibrated on the 72 approved Units 1-6 beats (calibrate.py -> calibration.json, Dec 23 2026),
# measured with this file's own method (articulation rate: locked-text syllables / speech time with
# internal pauses >= 0.25 s removed).  Approved units run 5.09-5.64 syll/s; approved beats 4.25-6.44
# (5th-95th pct 4.60-6.28).  The plan's 4.8-5.4 is kept as the TARGET; above it up to the approved max is a FLAG.
PACE_LO, PACE_HI = 4.8, 5.4          # take target (PASS)
# approved 10-30 s runs of consecutive beats (181 windows): 4.38-6.10, 5-95 pct 4.78-5.80, median 5.28
PACE_TAKE_FAIL = (4.38, 6.10)        # take outside approved window min/max = FAIL; outside target = FLAG
BEAT_FAIL = (4.15, 6.55)             # approved per-beat min/max 4.25/6.44 with 0.1 measurement margin
BEAT_FLAG = (4.60, 6.28)             # approved 5th-95th pct -> outside = FLAG
DRIFT_ST_FAIL = 2.4                  # approved adjacent-beat pitch change, 95th pct
MAX_LEN = 38.0
SHORT_SPEECH = 1.5
FLOOR_DB = -45.0      # speech/no-speech threshold for trimming (dBFS, 20 ms RMS)
RISE_ST = 1.0
ENDWIN = 0.30


def find_ref():
    d = os.path.join(HERE, '..', 'fal-urls')
    for f in sorted(os.listdir(d)):
        if f.endswith('approved-unit-one-voice.mp3'):
            return os.path.normpath(os.path.join(d, f))
    raise SystemExit('reference clip not found in fal-urls/')


def load(path, sr=None):
    if sr is None:
        sr = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                                 'stream=sample_rate', '-of', 'csv=p=0', path],
                                capture_output=True, text=True).stdout.strip())
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy(), sr


def rms_db(a, sr, hop=0.01, win=0.02):
    h, w = int(sr * hop), int(sr * win)
    n = max(1, (len(a) - w) // h + 1)
    out = np.empty(n)
    for i in range(n):
        s = a[i * h:i * h + w]
        out[i] = 20 * np.log10(np.sqrt(np.mean(s * s)) + 1e-9)
    return out


def speech_span(a, sr):
    """seconds from first to last 10 ms hop above FLOOR_DB (0 if silent)."""
    d = rms_db(a, sr)
    idx = np.where(d > FLOOR_DB)[0]
    if len(idx) == 0:
        return 0.0, 0.0, 0.0
    t0, t1 = idx[0] * 0.01, idx[-1] * 0.01 + 0.02
    return t1 - t0, t0, t1


def pause_time(a, sr, min_pause=0.25):
    """total seconds of internal pauses >= min_pause between first and last speech hop."""
    d = rms_db(a, sr)
    idx = np.where(d > FLOOR_DB)[0]
    if len(idx) < 2:
        return 0.0
    gaps = np.diff(idx) * 0.01 - 0.01
    return float(gaps[gaps >= min_pause].sum())


def fold(x):
    """undo pYIN octave jumps on a semitone difference (|x|>9 st is an octave error, not speech)."""
    while x > 9: x -= 12
    while x < -9: x += 12
    return x


_f0cache = {}


def f0_track(a, sr):
    import librosa
    a16 = a if sr == 16000 else librosa.resample(a, orig_sr=sr, target_sr=16000)
    f0, vflag, _ = librosa.pyin(a16, fmin=60, fmax=320, sr=16000, frame_length=1024, hop_length=160)
    t = np.arange(len(f0)) * 0.01
    return t, np.where(vflag, f0, np.nan)


def st(a, b):
    return 12 * np.log2(a / b)


def syllables(text):
    n = 0
    for w in re.findall(r"[a-zA-Z']+", text.lower()):
        w = w.replace("'", '')
        g = re.findall(r'[aeiouy]+', w)
        c = len(g)
        if w.endswith('e') and not w.endswith(('le', 'ee', 'ye')) and c > 1:
            c -= 1
        if w.endswith('ed') and c > 1 and not w.endswith(('ted', 'ded')):
            c -= 1
        if re.search(r'[^aeiou]ia', w) or w.endswith(('ian', 'ion')) and False:
            c += 0
        n += max(1, c)
    return n


def norm(w):
    return re.sub(r'[^a-z0-9]', '', w.lower())


def score(name, wav, req, split, ref_med):
    a, sr = load(wav)
    dur = len(a) / sr
    res = {'take': name, 'file': os.path.basename(wav), 'duration_s': round(dur, 2), 'rules': {}, 'beats': []}
    R = res['rules']
    beats_txt = {b['beat']: b['text'] for b in req['beats']}
    # R0 split
    if not split:
        R['R0_split'] = ['FAIL', 'no split.py output']
    else:
        R['R0_split'] = ['PASS' if split.get('ok') else 'FAIL',
                         'every cut in silence, every beat word-for-word' if split.get('ok')
                         else 'split.py not ok: ' + ', '.join(f"{b['beat']} {b.get('status')}"
                                                             for b in split.get('beats', []) if b.get('status') != 'PASS')]
    # R1 length
    tail = a[-int(sr * 0.05):]
    tail_db = 20 * np.log10(np.sqrt(np.mean(tail * tail)) + 1e-9)
    last_word = norm(req['beats'][-1]['text'].split()[-1])
    heard_last = ''
    if split and split.get('beats'):
        h = split['beats'][-1].get('asr', '').split()
        heard_last = norm(h[-1]) if h else ''
    why = []
    if dur >= MAX_LEN: why.append(f'{dur:.1f} s >= {MAX_LEN} s')
    if heard_last != last_word: why.append(f'ends on "{heard_last}" not "{last_word}"')
    if tail_db > FLOOR_DB: why.append(f'ends mid-sound ({tail_db:.0f} dBFS)')
    R['R1_length'] = ['FAIL' if why else 'PASS', '; '.join(why) or f'{dur:.1f} s, ends on "{last_word}", tail {tail_db:.0f} dBFS']
    # per beat
    t_all, f_all = f0_track(a, sr)
    syl_tot = span_tot = 0.0
    pace_fail, pace_flag = [], []
    q_res = []
    for b in (split or {}).get('beats', []):
        s0, s1 = int(b['start'] * sr), int(b['end'] * sr)
        seg = a[s0:s1]
        span, a0, a1 = speech_span(seg, sr)
        txt = beats_txt.get(b['beat'], '')
        syl = syllables(txt)
        span = max(0.0, span - pause_time(seg, sr))   # articulation time: internal pauses >= 0.25 s removed
        pace = syl / span if span > 0 else 0
        syl_tot += syl; span_tot += span
        m = (t_all >= b['start'] + a0) & (t_all <= b['start'] + a1)
        fv = f_all[m]; fv = fv[~np.isnan(fv)]
        med = float(np.median(fv)) if len(fv) else float('nan')
        row = {'beat': b['beat'], 'syllables': syl, 'speech_s': round(span, 2), 'pace': round(pace, 2),
               'median_f0': round(med, 1)}
        if not (BEAT_FAIL[0] <= pace <= BEAT_FAIL[1]) and span >= SHORT_SPEECH:
            pace_fail.append(f"{b['beat']} {pace:.2f}")
        elif not (BEAT_FLAG[0] <= pace <= BEAT_FLAG[1]):
            pace_flag.append(f"{b['beat']} {pace:.2f}")
        if txt.rstrip().endswith('?'):
            tv = t_all[m]; fm = f_all[m]
            ok = ~np.isnan(fm); tv, fm = tv[ok], fm[ok]
            if len(fm) < 10:
                q_res.append(('FAIL', f"{b['beat']}: too little voiced pitch"))
            else:
                end = fm[tv >= tv[-1] - ENDWIN]; body = fm[tv < tv[-1] - ENDWIN]
                rise = fold(float(st(np.median(end), np.median(body)))) if len(body) else 0.0
                row['end_rise_st'] = round(float(rise), 2)
                # approved Units 1-6: only 6 of 19 questions rise >= 1 st, 5 fall below -1 st (wh-questions
                # fall in natural English).  So: rise >= 1 st PASS; -1..+1 PASS (level, as most approved);
                # falling below -1 st = FLAG for Ravi's listen, never an automatic FAIL.
                q_res.append(('FLAG' if rise < -RISE_ST else 'PASS', f"{b['beat']} {rise:+.1f} st"))
        res['beats'].append(row)
    take_pace = syl_tot / span_tot if span_tot else 0
    res['pace'] = round(take_pace, 2)
    if not res['beats']:
        R['R2_pace'] = ['FAIL', 'no beats (no split)']
    else:
        whole_fail = not (PACE_TAKE_FAIL[0] <= take_pace <= PACE_TAKE_FAIL[1])
        whole_flag = not (PACE_LO <= take_pace <= PACE_HI)
        st_ = 'FAIL' if (pace_fail or whole_fail) else ('FLAG' if (pace_flag or whole_flag) else 'PASS')
        det = (f'take {take_pace:.2f} syll/s (target {PACE_LO}-{PACE_HI}, '
               f'fail outside approved {PACE_TAKE_FAIL[0]}-{PACE_TAKE_FAIL[1]})')
        if pace_fail: det += '; out of band: ' + ', '.join(pace_fail)
        if pace_flag: det += '; short beats out of band (flag): ' + ', '.join(pace_flag)
        R['R2_pace'] = [st_, det]
    # R3 drift
    bs = res['beats']
    if len(bs) >= 2:
        p0, p1 = bs[0]['pace'], bs[-1]['pace']
        dp = abs(p1 - p0) / p0 * 100 if p0 else 999
        dst = abs(st(bs[-1]['median_f0'], bs[0]['median_f0']))
        st3 = 'FAIL' if dst > DRIFT_ST_FAIL else ('FLAG' if (dp > 10 or dst > 1) else 'PASS')
        R['R3_drift'] = [st3, f'first->last beat pace {p0:.2f}->{p1:.2f} ({dp:.0f}%, flag >10%), '
                              f'pitch {dst:.2f} st (flag >1, fail >{DRIFT_ST_FAIL})']
    else:
        R['R3_drift'] = ['PASS', 'single beat, no drift to measure']
    # R4 pitch vs ref
    fv = f_all[~np.isnan(f_all)]
    tmed = float(np.median(fv)) if len(fv) else float('nan')
    d = st(tmed, ref_med)
    res['median_f0'] = round(tmed, 1)
    R['R4_pitch'] = ['PASS' if abs(d) <= 1 else 'FAIL', f'{tmed:.1f} Hz vs ref {ref_med:.1f} Hz ({d:+.2f} st)']
    # R5 question
    if q_res:
        R['R5_question'] = [('FAIL' if any(s == 'FAIL' for s, _ in q_res) else
                             'FLAG' if any(s == 'FLAG' for s, _ in q_res) else 'PASS'),
                            'end rise: ' + '; '.join(x for _, x in q_res)]
    else:
        R['R5_question'] = ['PASS', 'no question beats']
    # R6 gaps
    short = [f"after {c['after']} {c['gap']:.2f} s" for c in (split or {}).get('cuts', []) if c.get('gap', 1) < 0.12]
    R['R6_gaps'] = ['FLAG' if short else 'PASS', ('run-together: ' + ', '.join(short)) if short else 'all gaps >= 120 ms']
    vals = [v[0] for v in R.values()]
    res['fails'], res['flags'] = vals.count('FAIL'), vals.count('FLAG')
    res['verdict'] = 'FAIL' if res['fails'] else ('FLAG' if res['flags'] else 'PASS')
    res['rank_key'] = [res['fails'], res['flags'], round(abs(take_pace - 5.1), 3), round(abs(float(d)), 3)]
    return res


def table(results):
    cols = ['R0_split', 'R1_length', 'R2_pace', 'R3_drift', 'R4_pitch', 'R5_question', 'R6_gaps']
    out = ['| rank | take | s | syll/s | F0 Hz | ' + ' | '.join(c.split('_')[1] for c in cols) + ' | verdict |',
           '|' + '---|' * (len(cols) + 6)]
    for i, r in enumerate(results, 1):
        out.append(f"| {i} | {r['take']} | {r['duration_s']} | {r['pace']} | {r['median_f0']} | "
                   + ' | '.join(r['rules'][c][0] for c in cols) + f" | **{r['verdict']}** |")
    out.append('')
    for r in results:
        bad = [f"  {k}: {v[0]} — {v[1]}" for k, v in r['rules'].items() if v[0] != 'PASS']
        if bad:
            out.append(f"{r['take']}:"); out += bad
    return '\n'.join(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('takes_dir', nargs='?')
    p.add_argument('--take', action='append', default=[])
    p.add_argument('--request'); p.add_argument('--split', action='append', default=[])
    p.add_argument('--name', action='append', default=[])
    p.add_argument('--ref'); p.add_argument('--json')
    a = p.parse_args()
    ref = a.ref or find_ref()
    ra, rsr = load(ref)
    _, rf = f0_track(ra, rsr)
    rf = rf[~np.isnan(rf)]
    ref_med = float(np.median(rf))
    print(f'reference: {'approved-unit-one-voice.mp3'}  median F0 {ref_med:.1f} Hz')
    jobs = []
    if a.takes_dir:
        req = json.load(open(os.path.join(a.takes_dir, 'request.json')))
        for line in open(os.path.join(a.takes_dir, 'takes.jsonl')):
            if not line.strip(): continue
            t = json.loads(line)
            sp = os.path.join(a.takes_dir, f"split-{t['take']}", f"{req['request']}-split.json")
            jobs.append((f"{req['request']}#{t['take']}", os.path.join(a.takes_dir, t['file']), req,
                         json.load(open(sp)) if os.path.exists(sp) else None))
    else:
        req = json.load(open(a.request))
        for i, w in enumerate(a.take):
            sp = a.split[i] if i < len(a.split) else None
            jobs.append((a.name[i] if i < len(a.name) else os.path.basename(w), w, req,
                         json.load(open(sp)) if sp and os.path.exists(sp) else None))
    results = sorted((score(n, w, r, s, ref_med) for n, w, r, s in jobs), key=lambda r: r['rank_key'])
    print(table(results))
    out = {'reference': 'approved-unit-one-voice.mp3', 'reference_median_f0': round(ref_med, 1),
           'bands': {'pace': [PACE_LO, PACE_HI], 'max_len_s': MAX_LEN, 'pitch_st': 1, 'drift_pct': 10,
                     'rise_st': RISE_ST, 'min_gap_s': 0.12}, 'ranked': results}
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1)
        print('json:', a.json)
    sys.exit(0 if any(r['fails'] == 0 for r in results) else 1)


if __name__ == '__main__':
    main()
