#!/usr/bin/env python3
"""Regenerate onset tables PER TAKE (54096). Run with asr-venv python.

Old tables: faster-whisper base.en on silence-separated CONCAT + midpoint
assignment + per-take shift -> spans inflated 10-36%, trailing words bleed
from next beat (B107.2 "I'm going", B094 "We"), first word dropped (B107.4
"And"). Per-take tiny.en recovers locked words with ends inside the take.
Accept a regen only if ASR words match locked text (normalized) >=90% or
counts equal; else leave table untouched and report. No shift: first onset
is measured, not anchored.
Usage: HF_HOME=~/workspace/tools/hf ~/workspace/tools/asr-venv/bin/python \
  plans/context/audio/regen_onsets_pertake.py B040 [B041 ...]
"""
import json, os, re, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
ONSETS = os.path.join(HERE, 'onsets')
TAKE_ROOT = os.path.join(HERE, '..', '..', '..', 'work', 'ag46314-live', 'system', 'scenes')
METHOD = ("faster-whisper tiny.en word timestamps PER TAKE (54096 regen 2026-12-14; "
          "replaces concat+midpoint+shift table whose span overflowed the take). "
          "onset_beat_local_s = clip start + ASR onset on the take itself, no shift.")


def load(p):
    import numpy as np
    w = wave.open(p)
    n, ch, sw, fr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
    raw = w.readframes(n)
    if sw == 3:
        a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        v = (a[:, 0] | (a[:, 1] << 8) | (a[:, 2] << 16))
        v = np.where(v >= 2**23, v - 2**24, v) / 2**23
    elif sw == 2:
        v = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    else:
        v = np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2**31
    v = v.reshape(-1, ch).mean(axis=1).astype(np.float32)
    if fr != 16000:
        idx = np.linspace(0, len(v) - 1, int(len(v) * 16000 / fr)).astype(int)
        v = v[idx]
    return v


def norm(s):
    return re.findall(r"[a-z0-9']+", s.lower())


def main(beats):
    from faster_whisper import WhisperModel
    m = WhisperModel("tiny.en", device="cpu", compute_type="int8")
    for bid in beats:
        p = os.path.join(ONSETS, bid + '.json')
        d = json.load(open(p))
        v = [v for c in d.get('clips', []) for v in list((c.get('voices') or {}).values())[:1]][0]
        segs, _ = m.transcribe(load(os.path.join(TAKE_ROOT, v['src'])),
                               word_timestamps=True, beam_size=1)
        words = [w for s in segs for w in s.words]
        locked_raw = d.get('locked_text', '').split()
        locked, asr = norm(d.get('locked_text', '')), norm(' '.join(w.word for w in words))
        match = sum(1 for a, b in zip(locked, asr) if a == b)
        ratio = match / max(len(locked), len(asr), 1)
        if ratio < 0.9 and len(words) != len(locked_raw):
            print(f"{bid} SKIP match {match}/{len(locked)} asr={len(words)} "
                  f"locked={len(locked_raw)}: {' '.join(w.word.strip() for w in words)}")
            continue
        clip = v['beat_local_clip_start_s']
        use_locked = len(words) == len(locked_raw)
        v['words'] = [{
            "id": f"{bid}.w{i+1:02d}",
            "w": locked_raw[i] if use_locked else w.word.strip(),
            "onset_beat_local_s": round(clip + float(w.start), 4),
            "end_beat_local_s": round(clip + float(w.end), 4),
            "asr_onset_take_s": round(float(w.start), 4),
            "p": round(float(w.probability), 3),
        } for i, w in enumerate(words)]
        v['onset_shift_s'] = 0.0
        d['method'] = METHOD
        json.dump(d, open(p, 'w'), indent=1)
        print(f"{bid} OK words={len(words)} match={match}/{len(locked)} "
              f"last_end_take={float(words[-1].end):.3f} locked_words={use_locked}")


if __name__ == '__main__':
    main(sys.argv[1:])
