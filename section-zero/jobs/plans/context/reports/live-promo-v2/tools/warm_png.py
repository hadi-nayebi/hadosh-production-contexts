#!/usr/bin/env python3
"""warm_png.py — full-size PNG check frames through the WARM review server (P045). Drop-in for
    capture2.py SCENE - --only a,b,c --png-dir DIR

Why: cold capture2 --only starts Chromium and decodes every asset (~60–90 s on this VM) before one frame, so each quick
check held the fast lock ~1.5 min. The warm review server (system/capture/review.py serve, root pipeline/wt = live
head, DISPATCH §9.0) already holds the player with every image decoded; a `kind: png` job reuses that SAME page (no
second browser, no extra RAM): viewport -> scene size, stage unscaled, review overlay hidden, museFilm.renderFrame(f),
clipped PNG screenshot — the same draw + screenshot capture2 does. Proof: plans/jobs/J0060-fast-warm/PROOF.md.

Falls back to that checkout's cold capture2 (same args) when: no server / server too old for png jobs / --cold /
RENDER_COLD=1 / the job checkout's player (system/compiler/v2/*.js|html) differs from the server's (wt) player — the
warm page draws with wt's player, so a job that edits player code must render cold with its own.

  RENDER_LANE=fast RENDER_FRAMES=5 tools/render_slot.sh ~/workspace/tools/venv-capture/bin/python tools/warm_png.py \
      SCENE - --only 300,2850 --png-dir DIR
"""
import hashlib, json, os, pathlib, socket, sys, tempfile

PORTFILE = pathlib.Path(os.environ.get('MUSE_REVIEW_PORTFILE') or pathlib.Path(tempfile.gettempdir()) / 'muse-review-server.json')
WT_SYSTEM = pathlib.Path(os.environ.get('MUSE_WARM_ROOT') or pathlib.Path.home() / 'workspace/section-zero/polish/pipeline/wt/system')
PY = str(pathlib.Path.home() / 'workspace/tools/venv-capture/bin/python')


def find_root(scene):
    for p in pathlib.Path(scene).resolve().parents:
        if (p / 'compiler/v2/player.js').is_file(): return p
    return None


# P101: only the files the capture page actually runs (player.html loads player.js + audio.js). live.js / docs are the
# live-site shell and never draw a frame, so a live.js-only change must not force every job checkout to render cold.
CAPTURE_FILES = ('player.html', 'player.js', 'audio.js')
def player_hash(root):
    h = hashlib.sha256()
    for n in CAPTURE_FILES:
        f = root / 'compiler/v2' / n
        if f.is_file(): h.update(n.encode() + b'\0' + f.read_bytes())
    return h.hexdigest()


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('scene'); ap.add_argument('out', nargs='?')
    ap.add_argument('--only', required=True); ap.add_argument('--png-dir', required=True); ap.add_argument('--cold', action='store_true')
    a, rest = ap.parse_known_args(argv)
    if rest: sys.exit(f'warm_png: only --only/--png-dir checks are supported, got {rest}: use capture2 directly')
    scene = pathlib.Path(a.scene).resolve(); root = find_root(scene) or WT_SYSTEM.resolve()
    frames = [int(x) for x in a.only.split(',') if x]

    def cold(why):
        print(f'warm_png: {why} -> COLD capture2 ({root})', file=sys.stderr, flush=True)
        os.execv(PY, [PY, str(root / 'capture/capture2.py'), str(scene), '-', '--only', a.only, '--png-dir', a.png_dir])

    if a.cold or os.environ.get('RENDER_COLD'): cold('cold requested')
    try:
        pf = json.loads(PORTFILE.read_text())
        s = socket.create_connection(('127.0.0.1', pf['port']), timeout=5)
    except Exception:
        cold('no warm review server')
    srv_root = pathlib.Path(pf.get('root') or WT_SYSTEM)     # P101: compare with the player the server really runs
    if pf.get('player') != 'per job' and root.resolve() != srv_root.resolve() and player_hash(root) != player_hash(srv_root):   # tools/review_serve.py draws with the job's own player
        s.close(); cold("job checkout's player differs from the warm server's")
    with s:
        s.settimeout(None)
        s.sendall((json.dumps({'kind': 'png', 'scene': str(scene), 'frames': frames,
                               'png_dir': str(pathlib.Path(a.png_dir).resolve())}) + '\n').encode())
        for line in s.makefile():
            m = json.loads(line)
            if 'log' in m: print('[warm]', m['log'], file=sys.stderr, flush=True)
            if 'done' in m:
                if m['done']: print('captured (warm)', a.only, '->', a.png_dir); return
                err = str(m.get('error'))
                if err.startswith('KeyError('): cold('warm server predates png jobs (restart it with the P045 review.py)')
                sys.exit('warm_png error: ' + err)
    sys.exit('warm_png: server closed the connection')


if __name__ == '__main__':
    main(sys.argv[1:])
