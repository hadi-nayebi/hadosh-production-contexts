#!/home/hatch/workspace/tools/audioenv/bin/python
"""calibrate.py — measure the approved Units 1–6 narration beats with the scorecard's own
methods, so the scorecard's bands come from what Hadi already approved (not blanket numbers).

Reads unit1-final/work/snd/<01..06>/B*.wav + locked text from work/cut16/Guide/Transcript.md.
Writes batch/calibration.json: per-beat pace, median F0, end-rise for "?" beats, and the
derived bands (approved min/max and 5th–95th percentiles).
"""
import glob, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scorecard as S
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))

tr = open(ROOT + '/work/cut16/Guide/Transcript.md').read()
txt = {}
for m in re.finditer(r'\*\*[\d:.]+ · (B[\d.]+)\*\*\s*\n(.+)', tr):
    txt.setdefault(m.group(1), []).append(m.group(2).strip())
ref = S.find_ref()
ra, rsr = S.load(ref); _, rf = S.f0_track(ra, rsr); ref_med = float(np.nanmedian(rf))
rows = []
for u in ['01', '02', '03', '04', '05', '06']:
    for p in sorted(glob.glob(f'{ROOT}/unit1-final/work/snd/{u}/B*.wav')):
        b = os.path.basename(p)[:-4]
        if b not in txt or len(txt[b]) != 1:
            continue
        a, sr = S.load(p)
        span, a0, a1 = S.speech_span(a, sr)
        span = max(0.0, span - S.pause_time(a, sr))
        t, f = S.f0_track(a, sr)
        m = (t >= a0) & (t <= a1); fv = f[m]; tv = t[m]; ok = ~np.isnan(fv); fv, tv = fv[ok], tv[ok]
        row = dict(unit=u, beat=b, text=txt[b][0], syllables=S.syllables(txt[b][0]), speech_s=round(span, 2),
                   pace=round(S.syllables(txt[b][0]) / span, 2) if span else None,
                   median_f0=round(float(np.median(fv)), 1) if len(fv) else None)
        if txt[b][0].rstrip().endswith('?') and len(fv) >= 10:
            end = fv[tv >= tv[-1] - S.ENDWIN]; body = fv[tv < tv[-1] - S.ENDWIN]
            row['end_rise_st'] = round(S.fold(float(S.st(np.median(end), np.median(body)))), 2)
        rows.append(row); print(u, b, row['pace'], row['median_f0'], row.get('end_rise_st', ''), flush=True)

pace = np.array([r['pace'] for r in rows if r['pace'] and r['speech_s'] >= S.SHORT_SPEECH])
f0 = np.array([r['median_f0'] for r in rows if r['median_f0']])
rise = np.array([r['end_rise_st'] for r in rows if 'end_rise_st' in r])
units = {}
for r in rows:
    if r['speech_s']:
        u = units.setdefault(r['unit'], [0, 0.0]); u[0] += r['syllables']; u[1] += r['speech_s']
unit_pace = {u: round(v[0] / v[1], 2) for u, v in units.items()}
# within-unit pitch drift between consecutive approved beats (what "steady voice" looked like)
drift = []
for u in units:
    fs = [r['median_f0'] for r in rows if r['unit'] == u and r['median_f0']]
    drift += [abs(S.st(fs[i + 1], fs[i])) for i in range(len(fs) - 1)]
cal = dict(reference='approved-unit-one-voice.mp3', reference_median_f0=round(ref_med, 1), n_beats=len(rows),
           beats=rows, unit_pace=unit_pace,
           bands=dict(
               beat_pace=[round(float(np.percentile(pace, 5)), 2), round(float(np.percentile(pace, 95)), 2)],
               beat_pace_minmax=[round(float(pace.min()), 2), round(float(pace.max()), 2)],
               take_pace=[round(min(unit_pace.values()), 2), round(max(unit_pace.values()), 2)],
               beat_f0_st_vs_ref=[round(float(S.st(np.percentile(f0, 5), ref_med)), 2),
                                  round(float(S.st(np.percentile(f0, 95), ref_med)), 2)],
               adjacent_beat_pitch_drift_st_p95=round(float(np.percentile(drift, 95)), 2),
               question_end_rise_st=[round(float(rise.min()), 2), round(float(np.median(rise)), 2),
                                     round(float(rise.max()), 2)] if len(rise) else None,
               n_questions=int(len(rise))))
json.dump(cal, open(os.path.join(HERE, 'calibration.json'), 'w'), indent=1)
print(json.dumps(cal['bands'], indent=1)); print('unit pace', unit_pace)
