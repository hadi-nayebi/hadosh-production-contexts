#!/usr/bin/env python3
"""AUDIO LAYER layout (generic, video-agnostic tool; not part of the player).

Hadi 2026-12-13 14:04 EST: the first build layer is the AUDIO layer. Every unit is a JSON compartment, every
beat inside it has its own audio take, and the pauses between beats are JSON VALUES, so spacing is edited by
changing a number, never by moving clips by hand. This tool turns those values into the scene times the player
reads (beats[].start/end, audio_runs clip times, units[].start/end, root duration, integration.playUntil).

Root scene:
  "audio_layer": {"start": <s, where the first compartment begins>, "compartments": ["section-zero/unit-05.json", ...]}
Each compartment fragment:
  "layout": {"pause_after_s": 0.0, "run": "<audio_runs key>",
             "beats": [ {"id": "B049", "clip": "voice-b049", "take": "<asset id>", "take_s": 8.445,
                         "lead_s": 0.25, "tail_s": 0.2,
                         "sfx": [{"clip": "<clip id>", "at_s": 0.0, "dur_s": 1.0}]},
                        {"id": "B049.1", "silent_s": 2.5} ] }
  beat i starts where beat i-1 ends; a spoken beat = lead_s + take_s + tail_s, its voice clip at
  [start+lead_s, start+lead_s+take_s]; a silent beat lasts silent_s. pause_after_s is the gap after the unit
  (added to its last beat, so beats stay contiguous); the next compartment starts there. take_s must equal the take file's length (--check measures it with ffprobe).

  audio_layout.py <root.json> --check   exit 1 if any generated time is stale or a take_s is off the file
  audio_layout.py <root.json> --write   rewrite the generated times (then run tools/music_fill.py --write)
"""
import json, os, subprocess, sys

R6 = lambda x: round(x + 0.0, 6)


def dur(p):
    try:
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                    capture_output=True, text=True).stdout)
    except Exception:
        return None


def main():
    root_p, mode = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else '--check')
    base = os.path.dirname(os.path.abspath(root_p))
    root = json.load(open(root_p))
    al = root.get('audio_layer')
    if not al:
        print('no audio_layer in root'); return 0
    t = float(al['start']); errs = []; frags = {}
    for rel in al['compartments']:
        p = os.path.join(base, rel); f = json.load(open(p)); frags[p] = f
        L = f['layout']; run = f['audio_runs'][L['run']]; clips = {c['id']: c for c in run}
        beats = {b['id']: b for b in f['beats']}; assets = f.get('assets', {})
        if [e['id'] for e in L['beats']] != [b['id'] for b in f['beats']]:
            errs.append(f'{rel}: layout.beats order != beats order')
        u0 = t; b = None
        for e in L['beats']:
            b = beats[e['id']]; b['start'] = R6(t)
            if 'silent_s' in e:
                t += float(e['silent_s'])
            else:
                c = clips[e['clip']]
                a0 = t + float(e['lead_s']); a1 = a0 + float(e['take_s'])
                c['time'] = [R6(a0), R6(a1)]
                src = assets.get(e['take'], {}).get('src')
                if mode == '--check' and src:
                    d = dur(os.path.join(base, src))
                    if d is not None and abs(d - float(e['take_s'])) > 0.002:
                        errs.append(f"{rel} {e['id']}: take_s {e['take_s']} but {src} is {d:.6f} s")
                t = a1 + float(e['tail_s'])
            for s in e.get('sfx', []):
                c = clips[s['clip']]; c['time'] = [R6(b['start'] + s['at_s']), R6(b['start'] + s['at_s'] + s['dur_s'])]
            b['end'] = R6(t)
        t += float(L.get('pause_after_s', 0) or 0)   # the unit's closing pause belongs to its last beat
        b['end'] = R6(t)
        for u in f.get('units', []):
            u['start'] = R6(u0); u['end'] = R6(t)
    end = R6(t)
    changed = []
    for p, f in frags.items():
        old = json.load(open(p))
        if old != f: changed.append(os.path.relpath(p, base))
        if mode == '--write': json.dump(f, open(p, 'w'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
    if root.get('duration') != end: changed.append(f'root duration {root.get("duration")} -> {end}')
    pu = (root.get('integration') or {}).get('playUntil')
    if isinstance(pu, (int, float)) and pu != end: changed.append(f'playUntil {pu} -> {end}')
    if mode == '--write':
        root['duration'] = end
        if isinstance(pu, (int, float)): root['integration']['playUntil'] = end
        json.dump(root, open(root_p, 'w'), indent=1, ensure_ascii=False); open(root_p, 'a').write('\n')
        print(f'WROTE end {end} ({len(changed)} changes)'); return 0
    for e in errs: print('ERROR', e)
    if changed: print('STALE: ' + '; '.join(changed[:8]))
    print(f'audio layer end {end}: {"ok" if not changed and not errs else "needs --write" if not errs else "errors"}')
    return 1 if (changed or errs) else 0


if __name__ == '__main__':
    sys.exit(main())
