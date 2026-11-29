#!/usr/bin/env python3
"""Keep the review films (review-*.json) in step with video.json.

A review film is video.json with a subset of units (and its own `units`, `_about` and `qa`). Every other top-level key
(palette, standards, easings, depth, output, ...) must match the film, or a review render differs from the film or fails:
review-u3.json lacked the `stampInk` colour added to video.json at 76be636, so its contact sheet stopped with
"Unknown color stampInk". This copies every shared key from video.json into each review file.

    python3 tools/sync_reviews.py          rewrite the review files
    python3 tools/sync_reviews.py --check  exit 1 if any review file is out of step (no writes)
"""
import json, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OWN = {'units', '_about', 'qa', 'review'}   # keys a review film keeps for itself


def main(check=False):
    film = json.loads((ROOT / 'video.json').read_text())
    stale = 0
    for f in sorted(ROOT.glob('review-*.json')):
        r = json.loads(f.read_text())
        keys = [k for k in film if k not in OWN and r.get(k) != film[k]] + [k for k in r if k not in OWN and k not in film]
        if not keys: print(f'{f.name}: in step'); continue
        stale += 1; print(f'{f.name}: {"out of step" if check else "synced"}: {", ".join(keys)}')
        if check: continue
        out = {k: (r[k] if k in OWN and k in r else film[k]) for k in film if k in film and (k not in OWN or k in r)}
        for k in OWN:
            if k in r and k not in out: out[k] = r[k]
        f.write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    return 1 if check and stale else 0


if __name__ == '__main__':
    sys.exit(main('--check' in sys.argv))
