#!/usr/bin/env python3
"""Generate a beat's AUDIO SUBCOMPARTMENT (visual-compartments/2) from its take.

The time source of every visual is the audio (Hadi 2026-12-14 13:34). This tool reads the beat's
current take + the generated word table (plans/context/audio/onsets/<beat>.json, ASR word stamps)
and writes the block that goes in beat.audio: take, take_sha256 (computed from the file, never
typed), take_dur_s (measured), lead_s / tail_s / pause_after_s (layout VALUES from the live unit
compartment), transcript, and words {take_sha256, method, items:[{id, w, t0, t1}]} in TAKE-local
seconds (no film time). Silent beats get {"silent_s": hold}.

Usage:
  python3 plans/context/visual_audio_block.py B049 [B050 ...]          # JSON blocks to stdout
  python3 plans/context/visual_audio_block.py --unit unit-05            # all beats of a unit
  python3 plans/context/visual_audio_block.py --write-unit <unit.json>  # regenerate words in place
  python3 plans/context/visual_audio_block.py --check-all               # every onset beat: bounds+monotonic

Word-time fit (C3-ONSET-DRIFT 52727, Hadi 2026-12-14 13:56/14:12): the onset tables carry a
per-take CONSTANT shift anchoring the first word to the first energy; pushed onto every word it
slides tail words past the end of the take (Unit 5: 6 onsets + 8 ends past take_dur; corpus
139/210 voices overflow). Never a constant alone: when the shifted table overflows the take,
fit offset+scale -- first onset -> 0, last onset -> take_dur - median word duration (the last
word's stored end is an inflated guess, e.g. B063 +1.66 s, so it is not an anchor; last t1 =
take_dur). Tables already inside the take are unchanged (scale 1). The fit is recorded in
words.fit so a consumer can see the distortion; scale < 0.90 = suspect take/table, named by
--check-all, never silently trusted.
Env: VC_TAKE_ROOT (assets root, default work/ag46314-live/system/scenes),
     VC_UNIT_DIR (unit compartments, default <take root>/section-zero)
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_visual_compartments import ONSETS, TAKE_ROOT, sha256_file, wav_dur  # noqa: E402

UNIT_DIR = os.environ.get('VC_UNIT_DIR', os.path.join(TAKE_ROOT, 'section-zero'))


def unit_beats(unit_id):
    d = json.load(open(os.path.join(UNIT_DIR, unit_id + '.json')))
    return d


def fit_words(words, raw, dur):
    """raw = shifted (t0,t1) take-local pairs. Returns (items, fit-record). See header."""
    cap = math.floor(dur * 10000) / 10000  # 4dp rounding must never push t1 past take_dur (C03)
    if not raw:
        return [], {"scale": 1.0, "offset_s": 0.0, "anchor": "no words"}
    if raw[0][0] >= 0 and raw[-1][1] <= dur:
        items = [{"id": w['id'], "w": w['w'], "t0": min(round(a, 4), cap), "t1": min(round(b, 4), cap)}
                 for w, (a, b) in zip(words, raw)]
        return items, {"scale": 1.0, "offset_s": 0.0, "anchor": "inside take, unchanged"}
    gaps = sorted(b - a for (a, _), (b, _) in zip(raw, raw[1:]) if b > a)
    med = gaps[len(gaps) // 2] if gaps else 0.3
    last_dur = min(0.6, max(0.08, med))
    span = raw[-1][0] - raw[0][0]
    scale = (dur - last_dur) / span if span > 0 else dur / max(raw[-1][1], 1e-9)
    items = []
    for i, (w, (a, b)) in enumerate(zip(words, raw)):
        t0 = (a - raw[0][0]) * scale
        t1 = dur if i == len(raw) - 1 else max(t0, (b - raw[0][0]) * scale)
        items.append({"id": w['id'], "w": w['w'], "t0": min(round(t0, 4), cap), "t1": min(round(t1, 4), cap)})
    return items, {"scale": round(scale, 4), "offset_s": round(-raw[0][0] * scale, 4),
                   "anchor": f"first onset->0, last onset->take_dur-{last_dur:.3f} (median word dur), last t1=take_dur",
                   "overflow_s": round(raw[-1][1] - dur, 4)}


def block(bid, timing):
    p = os.path.join(ONSETS, bid + '.json')
    d = json.load(open(p))
    voices = [v for c in d.get('clips', []) for v in list((c.get('voices') or {}).values())[:1]]
    if not voices:
        return {"silent_s": timing.get('hold_s', timing.get('silent_s',
                round(d['beat_end_film_s'] - d['beat_start_film_s'], 4))),
                "src": f"plans/context/audio/onsets/{bid}.json (no voice)"}
    v = voices[0]
    take = v['src']
    tp = os.path.join(TAKE_ROOT, take)
    sha = sha256_file(tp)
    dur = wav_dur(tp)
    clip0 = v['beat_local_clip_start_s'] - v.get('source_start_s', 0.0)
    raw = [(w['onset_beat_local_s'] - clip0, w['end_beat_local_s'] - clip0) for w in v.get('words', [])]
    items, fit = fit_words(v.get('words', []), raw, dur)
    out = {"take": take, "take_sha256": sha, "take_dur_s": round(dur, 6),
           "lead_s": timing.get('lead_s', v['beat_local_clip_start_s']), "tail_s": timing.get('tail_s', 0.2),
           "transcript": d.get('locked_text', ''),
           "words": {"take_sha256": sha, "method": d.get('method', 'asr word timestamps'),
                     "fit": fit, "items": items},
           "src": f"plans/context/audio/onsets/{bid}.json + {take}"}
    if 'pause_after_s' in timing:
        out['pause_after_s'] = timing['pause_after_s']
    return out


def check_all():
    import glob
    bad, fitted, suspect, n = [], [], [], 0
    for p in sorted(glob.glob(os.path.join(ONSETS, '*.json'))):
        bid = os.path.basename(p)[:-5]
        try:
            b = block(bid, {})
        except Exception as e:  # noqa: BLE001 - named, not hidden
            bad.append(f"{bid}: {e}"); continue
        if 'words' not in b:
            continue
        n += 1
        dur, items, fit = b['take_dur_s'], b['words']['items'], b['words']['fit']
        if fit['scale'] != 1.0:
            fitted.append(bid)
            if fit['scale'] < 0.90:
                suspect.append(f"{bid} scale={fit['scale']}")
        prev = -1.0
        for it in items:
            if not (0 <= it['t0'] <= it['t1'] <= dur + 1e-9) or it['t0'] < prev:
                bad.append(f"{bid} {it['id']} t0={it['t0']} t1={it['t1']} dur={dur}")
            prev = it['t0']
    print(f"check-all: {n} voiced beats, fitted {len(fitted)}, suspect scale<0.90: {len(suspect)} {suspect}")
    print(f"bounds/monotonic violations: {len(bad)} {bad[:10]}")
    return 1 if bad else 0


def write_unit(path):
    d = json.load(open(path))
    changed = []
    for b in d['unit']['beats']:
        a = b.get('audio') or {}
        if 'words' not in a:
            continue
        nb = block(b['id'], {'lead_s': a.get('lead_s'), 'tail_s': a.get('tail_s')})
        if a['words'].get('items') != nb['words']['items']:
            changed.append(b['id'])
        a['words'] = nb['words']
        a['take_dur_s'] = nb['take_dur_s']
    json.dump(d, open(path, 'w'), indent=1)
    print(f"write-unit {path}: words regenerated, changed beats {changed}")


def main(argv):
    if argv and argv[0] == '--check-all':
        sys.exit(check_all())
    elif argv and argv[0] == '--write-unit':
        write_unit(argv[1]); return
    elif argv and argv[0] == '--unit':
        u = unit_beats(argv[1])
        res = {b['id']: block(b['id'], b.get('timing') or {}) for b in u['beats']}
    else:
        res = {bid: block(bid, {}) for bid in argv}
    json.dump(res, sys.stdout, indent=1)
    print()


if __name__ == '__main__':
    main(sys.argv[1:])
