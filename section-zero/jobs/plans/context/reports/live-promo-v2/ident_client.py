#!/usr/bin/env python3
"""ident_client.py SCENE PNG_DIR TIMES_JSON OUT_JSON : full-size PNGs at scene times through the warm review server
(tools/review_serve.py job kind 'pngt'); MUSE_REVIEW_PORTFILE picks the server (render_slot sets it per lane)."""
import json, os, socket, sys, pathlib, tempfile
scene, d, tj, oj = sys.argv[1:5]
pf = pathlib.Path(os.environ.get('MUSE_REVIEW_PORTFILE') or pathlib.Path(tempfile.gettempdir()) / 'muse-review-server.json')
port = json.loads(pf.read_text())['port']
job = {'kind': 'pngt', 'scene': str(pathlib.Path(scene).resolve()), 'png_dir': str(pathlib.Path(d).resolve()), 'times': json.load(open(tj))}
with socket.create_connection(('127.0.0.1', port), timeout=10) as s:
    s.settimeout(None); s.sendall((json.dumps(job) + '\n').encode())
    for line in s.makefile():
        m = json.loads(line)
        if 'log' in m: print('[server]', m['log'], flush=True)
        if 'done' in m:
            if not m['done']: sys.exit('error: ' + str(m.get('error')))
            json.dump({'times': job['times'], 'sha': m['info']['sha']}, open(oj, 'w')); print('ok', len(m['info']['sha'])); break
