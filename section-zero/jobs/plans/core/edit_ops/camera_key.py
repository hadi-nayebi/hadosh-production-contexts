#!/usr/bin/env python3
"""camera_key: add or move ONE camera key on a beat pointer ["@<beat>", off] (never film seconds).

  python3 edit_ops/camera_key.py --tree <scenes_dir> --camera <name> --beat <beat id> --offset <s>
        [--x <px>] [--y <px>] [--scale <k>] [--dry-run]

STATUS: BLOCKED by PHASE-B row B0.4 (exit 3, nothing written) until the player resolves beat pointers on a camera.
Why (read from the tree's own compiler/v2/player.js, so the op unblocks itself once the player changes):
  - the shared cameras live in the root "cameras" {name: {clock: [[T, t], ...], tracks: {x, y, scale}}};
    namedCamera() maps each clock T through time(), which accepts only a number or a cue name ([cue, off]),
    so ["@B040", 0.5] there throws "unresolved cue @B040";
  - beat pointers are resolved only inside unit/scene/beat layer nodes (resolveSequence anchors), never in
    spec.cameras; beat visual.camera.track keys are metadata (player reads visual.camera.keys only for space3d);
  - writing an old-clock number would be a stored film-second literal (refused by the house rule).
Capability probe: the op is unblocked only when player.js carries the B0.4 film-layer clock ("layer_clock") AND
resolves anchors on cameras; until then it validates the arguments, prints the exact key it would write, and exits 3.
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _content_helpers as H


def player_supports_beat_camera(scenes):
    pj = os.path.join(os.path.dirname(scenes), 'compiler', 'v2', 'player.js')
    if not os.path.isfile(pj):
        return False, f'{pj} not found'
    s = open(pj, encoding='utf-8').read()
    m = re.search(r'namedCamera\(name, G\)\s*\{(.{0,900})', s, re.S)
    body = m.group(1) if m else ''
    ok = 'layer_clock' in s and ('anchors' in body or "'@'" in body)
    why = (f'player.js namedCamera maps camera clock through time() (number|cue only); '
           f'layer_clock {"present" if "layer_clock" in s else "absent"}; anchors in namedCamera '
           f'{"present" if ("anchors" in body or chr(39)+"@"+chr(39) in body) else "absent"}')
    return ok, why


def main(argv=None):
    ap = H.common_args(argparse.ArgumentParser(description=__doc__.split('\n')[0]))
    ap.add_argument('--camera', required=True); ap.add_argument('--beat', required=True)
    ap.add_argument('--offset', type=float, required=True)
    ap.add_argument('--x', type=float); ap.add_argument('--y', type=float); ap.add_argument('--scale', type=float)
    ap.add_argument('--at', help='refused: film seconds are never stored')
    a = ap.parse_args(argv)
    if a.at is not None:
        raise H.Refuse(f'--at {a.at}: film-second literals are refused; use --beat + --offset')
    T = H.Tree(a.tree, H.load_cfg(a.config))
    cams = T.doc(T.root).get('cameras') or {}
    if a.camera not in cams or a.camera.startswith('_'):
        raise H.Refuse(f'camera {a.camera} not in root cameras ({[k for k in cams if not k.startswith("_")]})')
    T.find_beat(a.beat)
    key = {'at': ['@' + a.beat, a.offset]}
    for k in ('x', 'y', 'scale'):
        if getattr(a, k) is not None:
            key[k] = getattr(a, k)
    ok, why = player_supports_beat_camera(T.scenes)
    print(f'would write: cameras.{a.camera} key {key}')
    if not ok:
        raise H.Refuse(f'camera_key needs beat-pointer camera keys in the player (PHASE-B row B0.4): {why}. '
                       'Nothing written; no old-clock seconds are faked.', code=3)
    raise H.Refuse('player.js now advertises beat-pointer cameras: update camera_key.py to the B0.4 schema '
                   '(film-layer camera node) and add its planted test before use.', code=3)


if __name__ == '__main__':
    sys.exit(main())
