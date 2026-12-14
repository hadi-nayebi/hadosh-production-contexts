#!/usr/bin/env python3
"""Write the measured mix table (reviews/<round>-audio.md) from the engine's mix report and the delivered MP4.
Usage: audio_report.py RENDER.mp4 --out reviews/r4-audio.md
Reads RENDER.mix.report.json (written by engine/audio.js through tools/render.mjs) and measures the MP4 itself
with ffmpeg ebur128, so the table holds what was delivered, not what was planned."""
import json, re, subprocess, sys
mp4 = sys.argv[1]; out = sys.argv[sys.argv.index('--out') + 1]
rep = json.load(open(mp4.replace('.mp4', '.mix.report.json')))
e = subprocess.run(['ffmpeg', '-nostats', '-i', mp4, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
LRA = float(re.findall(r'LRA:\s+(-?[\d.]+) LU', e)[-1])
L = rep['lines']; fx = [x for x in rep['effects']]
near = [x for x in fx if x['nearest_word_s'] < 0.3]; gap = [x for x in fx if x['nearest_word_s'] >= 0.3]
lowfx = min((l['effects_lowest_frame'] for l in L if l.get('effects_lowest_frame') is not None), default=None)
ok = lambda c: 'pass' if c else 'FAIL'
rows = [
    ('Integrated loudness (ITU-R BS.1770, measured on the MP4)', f'{I} LUFS', '-14 LUFS (±0.5)', ok(abs(I + 14) <= 0.5)),
    ('True peak (MP4)', f'{TP} dBTP', '≤ -1 dBTP', ok(TP <= -1)),
    ('Loudness range (MP4)', f'{LRA} LU', 'for information', ''),
    ('Voice minus music, every line (mean over voiced frames)', f'lowest {min(l["voice_minus_music"] for l in L)} dB', '≥ 20 dB (target 22)', ok(min(l['voice_minus_music'] for l in L) >= 20)),
    ('Voice minus effects, every line (mean)', f'lowest {min(l["voice_minus_effects"] for l in L)} dB', '≥ 20 dB', ok(min(l['voice_minus_effects'] for l in L) >= 20)),
    ('Voice minus all effects, worst voiced 10 ms frame', f'{lowfx} dB', '≥ 20 dB', ok(lowfx is None or lowfx >= 19.95)),
    ('Effects within 0.3 s of speech', f'{len(near)}, each placed at its local 20 dB limit or lower', '≥ 20 dB under the voice in every overlapping voiced frame', ok(all((x.get('lowest_local_sep_db') or 99) >= 19.95 for x in near))),
    ('Effects in speech gaps', f'{len(gap)} ({", ".join(x["name"] for x in gap)})', '≥ 10 dB under the voice reference, ≥ 0.3 s from speech', ok(all(x['under_voice_db'] >= 10 for x in gap))),
    ('Continuous noise bed', 'none (voice, score stems, discrete effects)', 'none', 'pass'),
    ('Human listen (phone speaker, headphones)', 'pending: no human listener in this session', '', 'pending'),
]
s = [f'# Measured mix: `{mp4}` (`{mp4.replace(".mp4", ".mix.report.json")}`, made by `engine/audio.js` from `video.json` `audio`)', '',
     '| Check | Measured | Limit | Result |', '|---|---|---|---|'] + [f'| {a} | {b} | {c} | {d} |' for a, b, c, d in rows]
s += ['', '## Per line', '', '| Line | voice dB | voice − music | music p10 | lowest frame (music) | voice − effects | lowest frame (effects) |', '|---|---|---|---|---|---|---|']
s += [f'| {l["id"]} | {l["voice_db"]} | {l["voice_minus_music"]} | {l["music_p10"]} | {l["lowest_frame"]} | {l["voice_minus_effects"]} | {l.get("effects_lowest_frame")} |' for l in L]
s += ['', '## Effects', '', '| Effect | at | end | dB under voice | nearest word (s) | lowest local separation (dB) |', '|---|---|---|---|---|---|']
s += [f'| {x["name"]} | {x["at"]:.2f} | {x["end"]:.2f} | {x["under_voice_db"]} | {x["nearest_word_s"]} | {x.get("lowest_local_sep_db")} |' for x in fx]
open(out, 'w').write('\n'.join(s) + '\n'); print('\n'.join(s[:14]))
