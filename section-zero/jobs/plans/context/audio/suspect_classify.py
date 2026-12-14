#!/usr/bin/env python3
"""Classify suspect-scale beats (54096): take-truncated / wrong-take / ASR-table-wrong.

Evidence per beat, measured fresh from the take file + onset table only:
take dur, energy span (first/last sample above -35 dBFS), tail energy in last
50 ms (truncation tell), ASR word count vs locked-text word count, raw table
span vs energy span, words/sec on energy vs on table.
"""
import json, math, os, re, struct, sys, wave

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from validate_visual_compartments import ONSETS, TAKE_ROOT, wav_dur  # noqa: E402
from visual_audio_block import fit_words  # noqa: E402

SUSPECT = "B040 B041 B042 B046 B053 B059.1 B078 B079.1 B082 B086.1 B088.1 B091.2 B091.4 B094 B096 B098.2 B103.1 B103.5 B103 B104.5 B107.2 B107.4 B107".split()


def energy(path, thresh_db=-35.0):
    w = wave.open(path)
    n, ch, sw, fr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
    raw = w.readframes(n)
    if sw == 3:  # 24-bit PCM
        vals = [int.from_bytes(raw[i:i + 3], 'little', signed=True)
                for i in range(0, len(raw) - 2, 3)]
    else:
        fmt = {1: 'b', 2: 'h', 4: 'i'}[sw]
        vals = struct.unpack(f"<{len(raw)//sw}{fmt}", raw)
    peak = max(1, max(abs(v) for v in vals))
    thr = peak * 10 ** (thresh_db / 20) if thresh_db else 0
    # absolute -35 dBFS, not relative to peak
    full = float(2 ** (8 * sw - 1))
    thr = full * 10 ** (thresh_db / 20)
    mono = [max(abs(vals[i + c]) for c in range(ch)) for i in range(0, len(vals), ch)]
    idx = [i for i, v in enumerate(mono) if v > thr]
    if not idx:
        return dict(fr=fr, first=None, last=None, tail_rms_db=None)
    tail = mono[int(fr * (len(mono) / fr - 0.05)):]
    rms = math.sqrt(sum(v * v for v in tail) / max(1, len(tail))) / full
    return dict(fr=fr, first=idx[0] / fr, last=idx[-1] / fr,
                tail_rms_db=round(20 * math.log10(rms), 1) if rms > 0 else -99.0)


def norm(s):
    return re.findall(r"[a-z0-9']+", s.lower())


def classify(bid):
    d = json.load(open(os.path.join(ONSETS, bid + '.json')))
    v = [v for c in d.get('clips', []) for v in list((c.get('voices') or {}).values())[:1]][0]
    tp = os.path.join(TAKE_ROOT, v['src'])
    dur = wav_dur(tp)
    e = energy(tp)
    clip0 = v['beat_local_clip_start_s'] - v.get('source_start_s', 0.0)
    raw = [(w['onset_beat_local_s'] - clip0, w['end_beat_local_s'] - clip0) for w in v['words']]
    _, fit = fit_words(v['words'], raw, dur)
    locked, asr = norm(d.get('locked_text', '')), norm(' '.join(w['w'] for w in v['words']))
    espan = (e['last'] - e['first']) if e['first'] is not None else 0.0
    tspan = raw[-1][1] - raw[0][0] if raw else 0.0
    match = sum(1 for a, b in zip(locked, asr) if a == b)
    r = dict(beat=bid, scale=fit['scale'], dur=round(dur, 3),
             e_first=round(e['first'], 3) if e['first'] is not None else None,
             e_last=round(e['last'], 3) if e['last'] is not None else None,
             e_span=round(espan, 3), tail_db=e['tail_rms_db'],
             n_asr=len(asr), n_locked=len(locked), match=match,
             table_span=round(tspan, 3),
             wps_energy=round(len(asr) / espan, 2) if espan else None,
             wps_table=round(len(asr) / tspan, 2) if tspan else None,
             src=v['src'])
    # rules, in order
    if len(locked) and match / max(len(locked), len(asr)) < 0.7:
        r['class'] = 'wrong-take'
    elif e['last'] is not None and dur - e['last'] < 0.03 and e['tail_rms_db'] > -35:
        r['class'] = 'take-truncated'
    elif tspan > espan * 1.08:
        r['class'] = 'ASR-table-wrong (table span inflated vs energy)'
    else:
        r['class'] = 'ASR-table-wrong (fit anchor: last_dur heuristic)'
    return r


if __name__ == '__main__':
    rows = [classify(b) for b in (sys.argv[1:] or SUSPECT)]
    for r in rows:
        print(json.dumps(r))
    from collections import Counter
    print(Counter(r['class'].split(' (')[0] for r in rows), file=sys.stderr)
