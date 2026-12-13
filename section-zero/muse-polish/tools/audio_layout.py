#!/usr/bin/env python3
"""Audio-layer value editor (beat compartments). There are no generated times to write any more:
beat starts, clip times, unit bounds and the film duration are DERIVED at load from the beats in
order (system/capture/scene_sequence.py). This tool only edits VALUES inside a beat compartment --
pause_after_s / lead_s / tail_s / hold_s -- then refreshes the root duration cache. It cannot write
an absolute film time; the schema has nowhere to put one.

  audio_layout.py ROOT --check                 validate compartments (exit 1 on error)
  audio_layout.py ROOT --pause B016 2.0        set a beat's pause_after_s (moves everything after it)
  audio_layout.py ROOT --lead B049 0.3 --tail B049 0.25 --hold B049.1 3.0
After a value change run: tools/music_fill.py ROOT --write   (music edits re-anchor to the beats)
"""
import json, os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def find_beat(root_p, bid):
    base = os.path.dirname(os.path.abspath(root_p))
    for p in [root_p] + sorted(glob.glob(os.path.join(base, 'section-zero/*.json'))):
        txt = open(p).read(); d = json.loads(txt)
        for b in d.get('beats', []):
            if isinstance(b, dict) and b.get('id') == bid:
                ind = (len(txt.split('\n')[1]) - len(txt.split('\n')[1].lstrip())) if '\n' in txt else 1
                return p, d, b, ind or 1, txt.endswith('\n')
    raise SystemExit(f'beat {bid} not found')


def main():
    root_p, args = sys.argv[1], sys.argv[2:]
    if not args or args == ['--check']:
        from validate_compartments import check
        errs, warns, info = check(root_p)
        for e in errs:
            print('ERROR', e)
        print('audio layer:', info, 'ok' if not errs else f'{len(errs)} errors')
        return 1 if errs else 0
    i = 0
    while i < len(args):
        flag, bid, val = args[i], args[i + 1], float(args[i + 2]); i += 3
        key = {'--pause': 'pause_after_s', '--lead': 'lead_s', '--tail': 'tail_s', '--hold': 'hold_s'}[flag]
        p, d, b, ind, nl = find_beat(root_p, bid)
        if key in ('lead_s', 'tail_s') and 'lead_s' not in b['timing']:
            raise SystemExit(f'beat {bid}: not a lead/tail beat')
        if key == 'hold_s' and 'hold_s' not in b['timing']:
            raise SystemExit(f'beat {bid}: not a silent (hold_s) beat')
        if val < 0 or (key == 'hold_s' and val == 0):
            raise SystemExit(f'{key} must be {"positive" if key == "hold_s" else ">= 0"}')
        b['timing'][key] = val
        open(p, 'w').write(json.dumps(d, indent=ind, ensure_ascii=False) + ('\n' if nl else ''))
        print(f'{bid} timing.{key} = {val}')
    import sequence_cache
    sequence_cache.write(root_p)
    print('now run: tools/music_fill.py', root_p, '--write')
    return 0


if __name__ == '__main__':
    sys.exit(main())
