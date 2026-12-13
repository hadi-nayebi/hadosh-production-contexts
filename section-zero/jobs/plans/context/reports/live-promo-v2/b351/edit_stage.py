#!/usr/bin/env python3
"""B035.1 slower Ravi re-take (row 14270 LIVE-PROMO-PREP-V2 follow-up, 2026-12-13).
Old take 4.445 s measured 6.07 syl/s by the v2 method (silencedetect -35dB d=0.05); new take 5.167 s, 5.11 syl/s,
ASR exact. Window unchanged (B035.1 5.6 s beat; clip start 0.20 s after beat start), so no time_insert needed:
only the clip end, the asset sha/note and the take file change. Usage: edit_stage.py SRC_FRAGMENT OUT_FRAGMENT"""
import json, sys, hashlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
TAKE = HERE + '/B035.1_ravi.wav'
DUR = 5.166625
SHA = hashlib.sha256(open(TAKE, 'rb').read()).hexdigest()
NOTE = ('Ravi TTS take (not Hadi\'s voice) of the NEW beat B035.1 (Unit 3 LOCKED, alias B035a): "So speed needs its own '
        'direction, perpendicular to both. Can you find it?" 5.167 s, tts speed 102, pace 5.11 syl/s over speech '
        '(vowel-group syllables / speech-only s, silencedetect -35dB d=0.05), -20.1 LUFS, peak -2.0 dBFS, 50 ms head/tail; '
        'faster-whisper small.en exact; re-take of the 4.445 s take (6.07 syl/s, above band) under row 14270; row 9221.')
def fix(d):
    n = 0
    for run, lst in d['audio_runs'].items():
        for c in lst:
            if c.get('id') == 'voice-035-1':
                c['time'][1] = round(c['time'][0] + DUR, 6)
                c['why'] = c['why'].replace('speech 0.05-4.41 s of the take, then ~1.0 s still', 'speech 0.05-5.12 s of the take (slower re-take, row 14270), then ~0.2 s still')
                n += 1
    a = d['assets']['ravi-b035-1']; a['sha256'] = SHA; a['note'] = NOTE
    b = [x for x in d['beats'] if x['id'] == 'B035.1'][0]
    c = [x for l in d['audio_runs'].values() for x in l if x.get('id') == 'voice-035-1'][0]
    assert n == 1 and c['time'][1] <= b['end'] - 0.05, (c['time'], b['end'])
    return d
if __name__ == '__main__':
    d = fix(json.load(open(sys.argv[1])))
    if os.path.exists(sys.argv[2]): os.remove(sys.argv[2])
    open(sys.argv[2], 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
    print('ok', SHA)
