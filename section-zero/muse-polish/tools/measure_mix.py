#!/usr/bin/env python3
"""Measure a scene's sound mix (generic): renders stems with capture2.py --audio-only and reports
ITU-R BS.1770 / EBU R128 loudness (ffmpeg ebur128: integrated LUFS, LRA, true peak) for
  mix (with master), premaster (master removed), voice (audio clips only, no music, no master),
  music (music bus only, ducked by the clips, no master),
plus dialogue-over-music: per 400 ms window where dialogue is active, voice dB - music dB (median, p10, min),
and the max short-term (3 s) dialogue loudness. Optionally suggests master.gain_db for the target.

  python3 tools/measure_mix.py SCENE_JSON --out-dir DIR [--only mix,premaster,voice,music]
"""
import argparse, json, pathlib, re, subprocess, sys, wave
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('scene'); ap.add_argument('--out-dir', required=True); ap.add_argument('--only'); ap.add_argument('--base', help='folder the asset srcs are relative to (default: the scene folder)')
a = ap.parse_args()
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'system' / 'capture')); import scene_include
scene = pathlib.Path(a.scene).resolve(); spec = scene_include.load(scene)
cap = pathlib.Path(__file__).resolve().parent.parent / 'system' / 'capture' / 'capture2.py'
out = pathlib.Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)

def variant(name):
    s = json.loads(json.dumps(spec))
    if name == 'premaster': s.pop('master', None)
    if name == 'voice': s.pop('master', None); s.pop('music', None)
    if name == 'music':
        s.pop('master', None)
        for c in s['audio']: c['gain'] = 0.0   # clips still drive the duck, but are silent
    return s

def render(name):
    s = variant(name); tmp = out / f'measure-{name}.json'   # outside the scene tree; asset paths made absolute
    for v in s['assets'].values(): v['src'] = str((pathlib.Path(a.base or scene.parent) / v['src']).resolve())
    tmp.write_text(json.dumps(s))
    wav = out / f'{name}.wav'
    try:
        subprocess.run([sys.executable, str(cap), str(tmp), '-', '--audio-only', str(wav)], check=True)
    finally:
        tmp.unlink()
    return wav

def r128(wav):
    e = subprocess.run(['ffmpeg', '-nostats', '-i', str(wav), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    summ = e[e.rfind('Summary:'):]
    g = lambda k: float(re.search(k + r':\s+(-?[\d.]+|-inf)', summ).group(1).replace('-inf', '-200'))
    st = [float(x) for x in re.findall(r' S:\s*(-?[\d.]+)', e)]
    return {'I_lufs': g('I'), 'LRA_lu': g('LRA'), 'true_peak_dbtp': g('Peak'), 'S_max_lufs': max(st) if st else None}

def read(wav):
    r = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(wav), '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'])
    return np.frombuffer(r, np.float32)

names = a.only.split(',') if a.only else ['mix', 'premaster', 'voice', 'music']
res = {}
for n in names:
    w = render(n); res[n] = r128(w)
if 'voice' in res and 'music' in res:
    v, m = read(out / 'voice.wav'), read(out / 'music.wav'); W = 19200
    k = min(len(v), len(m)) // W
    vd = 10 * np.log10(np.mean(v[:k * W].reshape(k, W) ** 2, 1) + 1e-12); md = 10 * np.log10(np.mean(m[:k * W].reshape(k, W) ** 2, 1) + 1e-12)
    act = vd > vd.max() - 30
    diff = vd[act] - md[act]
    res['dialogue_over_music_db'] = {'median': round(float(np.median(diff)), 1), 'p10': round(float(np.percentile(diff, 10)), 1),
                                     'min': round(float(diff.min()), 1), 'windows': int(act.sum())}
if 'premaster' in res and spec.get('master'):
    res['suggest_gain_db'] = round(spec['master']['target']['integrated_lufs'] - res['premaster']['I_lufs'], 2)
print(json.dumps(res, indent=1))
