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
Env: VC_TAKE_ROOT (assets root, default work/ag46314-live/system/scenes),
     VC_UNIT_DIR (unit compartments, default <take root>/section-zero)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_visual_compartments import ONSETS, TAKE_ROOT, sha256_file, wav_dur  # noqa: E402

UNIT_DIR = os.environ.get('VC_UNIT_DIR', os.path.join(TAKE_ROOT, 'section-zero'))


def unit_beats(unit_id):
    d = json.load(open(os.path.join(UNIT_DIR, unit_id + '.json')))
    return d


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
    clip0 = v['beat_local_clip_start_s'] - v.get('source_start_s', 0.0)
    items = [{"id": w['id'], "w": w['w'], "t0": round(w['onset_beat_local_s'] - clip0, 4),
              "t1": round(w['end_beat_local_s'] - clip0, 4)} for w in v.get('words', [])]
    out = {"take": take, "take_sha256": sha, "take_dur_s": round(wav_dur(tp), 6),
           "lead_s": timing.get('lead_s', v['beat_local_clip_start_s']), "tail_s": timing.get('tail_s', 0.2),
           "transcript": d.get('locked_text', ''),
           "words": {"take_sha256": sha, "method": d.get('method', 'asr word timestamps'), "items": items},
           "src": f"plans/context/audio/onsets/{bid}.json + {take}"}
    if 'pause_after_s' in timing:
        out['pause_after_s'] = timing['pause_after_s']
    return out


def main(argv):
    if argv and argv[0] == '--unit':
        u = unit_beats(argv[1])
        res = {b['id']: block(b['id'], b.get('timing') or {}) for b in u['beats']}
    else:
        res = {bid: block(bid, {}) for bid in argv}
    json.dump(res, sys.stdout, indent=1)
    print()


if __name__ == '__main__':
    main(sys.argv[1:])
