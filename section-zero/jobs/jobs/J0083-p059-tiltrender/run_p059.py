#!/usr/bin/env python3
# J0083 (P059 = PLN-P041 R1-R4): heavy-lane render driver. One render_slot.sh call per hold (FIFO, re-queues between
# holds), resumable (skips files that exist), logs every hold to TIMINGS.md + work/holds.log with the real clock.
# Recipe = J0041's (Cycles 24 spp, no denoise, threads 2; boat shadow pass 16 spp denoised as in boat_bl.py).
# Proxies: P059_PCT=50, 8 spp, names *-px, into px/.
# Usage: run_p059.py PHASE [PHASE...]   phases: pxtray pxboats book boats tray
import json, os, subprocess, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo
H = os.path.dirname(os.path.abspath(__file__)); J41 = os.path.join(os.path.dirname(H), 'J0041-tilt16b')
POL = os.path.expanduser('~/workspace/section-zero/polish')
B = os.path.expanduser('~/workspace/tools/blender-4.2.23-linux-x64/blender')
SLOT = f'{POL}/tools/render_slot.sh'; TIM = f'{POL}/TIMINGS.md'
TRAY_BLEND = os.path.expanduser('~/workspace/section-zero/assets-intake/oned/Stoneware-Tray.blend')
BOAT_BLEND = {'canoe': f'{POL}/src/ceramic-direction/assets/atlas/models/canoe.blend',
              'galleon': f'{POL}/src/ceramic-direction/assets/atlas/models/galleon.blend',
              # J0014 ceramic MOTOR yacht (source assets-intake/spatial/yacht.blend, v3 glaze; EXE-J0014 step 2)
              'yacht': f'{POL}/pipeline/jobs/exe-c-1d172343/out/yacht_view.blend'}
PS = json.load(open(f'{J41}/poses.json'))['p']
TRAY_IDX = list(range(12, 41)); BOOK_IDX = [37, 38, 39, 40]; BOAT_IDX = list(range(14, 41))
est = lambda: datetime.now(ZoneInfo('America/New_York'))

PER = {}   # measured seconds per item in the last hold, per kind -> adaptive chunk so a hold stays <=~100 s
def chunk(kind, default):
    return max(1, int(100 // PER[kind])) if kind in PER else default

def hold(cmd, desc, env=None, out_hint='', kind=None, n=1):
    s = est(); t0 = time.time()
    e = dict(os.environ, RENDER_LANE='heavy', **(env or {}))
    logf = open(f'{H}/work/{desc.replace(" ", "_").replace("/", "-")}.log', 'w')
    rc = subprocess.call([SLOT] + cmd, env=e, stdout=logf, stderr=subprocess.STDOUT)
    en = est(); d = int(time.time() - t0)
    try:   # hold time (excl. queue wait) from render_slot.log, for the adaptive chunk
        last = [l for l in open(f'{POL}/plans/render_slot.log') if H in l][-1].split('|')
        if kind and last[4].strip().isdigit(): PER[kind] = max(1.0, int(last[4]) / n)
    except Exception: pass
    open(f'{H}/work/holds.log', 'a').write(f'{s:%F %T}|{en:%F %T}|{desc}|rc={rc}|{d}s\n')
    open(TIM, 'a').write(f'| 12-11 {s:%H:%M:%S}\u2013{en:%H:%M:%S} | BL-S | J0083 P059 {desc} (wall incl. queue wait) | '
                         f'{d // 60}:{d % 60:02d} | ravi-sub P059 | plans/jobs/J0083-p059-tiltrender/{out_hint} |\n')
    return rc

def tray_jobs(idx, path, suffix=''):
    ps = ','.join(str(PS[i]) for i in idx); ns = ','.join(f'tray-{i:02d}{suffix}' for i in idx)
    subprocess.check_call(['python3', f'{J41}/mkjobs.py', path, ps, ns], cwd=J41)

def boat_jobs(boat, idx, path, suffix=''):
    J = json.load(open(f'{J41}/work/boats/jobs-{boat}.json')); out = []
    for i in idx:
        j = dict(J[i]); assert j['name'] == f'{boat}-{i:02d}'; j['name'] += suffix; out.append(j)
    json.dump(out, open(path, 'w'), indent=1)

def ph_pxtray():
    todo = [i for i in TRAY_IDX if not os.path.exists(f'{H}/px/tray-{i:02d}-px.png')]
    while todo:
        c = todo[:chunk('pxtray', 2)]; todo = todo[len(c):]; jp = f'{H}/work/jobs_pxtray_{c[0]}.json'; tray_jobs(c, jp, '-px')
        hold([B, '-b', '-Y', TRAY_BLEND, '--python', f'{H}/tray_bl.py', '--', f'{H}/px', 'render', jp, '8'],
             f'proxy tray {c[0]:02d}-{c[-1]:02d} ({len(c)} stills 50% 8spp)', {'P059_PCT': '50'}, 'px/', 'pxtray', len(c))

def ph_pxboats():
    for b in BOAT_BLEND:
        todo = [i for i in BOAT_IDX if not os.path.exists(f'{H}/px/boats/{b}-{i:02d}-px-sh.png')]
        while todo:
            c = todo[:chunk('pxboat', 6)]; todo = todo[len(c):]; jp = f'{H}/work/jobs_px_{b}_{c[0]}.json'; boat_jobs(b, c, jp, '-px')
            hold([B, '-b', '-Y', BOAT_BLEND[b], '--python', f'{H}/boat_bl.py', '--', f'{H}/px/boats', 'render', jp,
                  f'{J41}/work/boats/place-{b}.json', '8'],
                 f'proxy {b} {c[0]:02d}-{c[-1]:02d} ({len(c)}x2 50% 8spp)', {'P059_PCT': '50'}, 'px/boats/', 'pxboat', len(c))

def ph_book():
    todo = [i for i in BOOK_IDX if not os.path.exists(f'{H}/raw/book-{i:02d}.png')]
    if not todo: return
    J = json.load(open(f'{J41}/work/jobs_book.json')); jp = f'{H}/work/jobs_book_37.json'
    json.dump([J[i] for i in todo], open(jp, 'w'))
    hold([B, '-b', '-Y', '--python', f'{J41}/book_bl.py', '--', f'{H}/raw', jp],
         f'book stills {todo[0]:02d}-{todo[-1]:02d} ({len(todo)})', None, 'raw/')

def ph_boats():
    for b in BOAT_BLEND:
        for s in ('', '-sh'):   # end pose 40 already rendered by J0041 with the same recipe: copy
            src = f'{J41}/raw/boats/{b}-40{s}.png'; dst = f'{H}/raw/boats/{b}-40{s}.png'
            if not os.path.exists(dst): subprocess.check_call(['cp', '-p', src, dst])
        todo = [i for i in BOAT_IDX if not os.path.exists(f'{H}/raw/boats/{b}-{i:02d}-sh.png')]
        while todo:
            c = todo[:chunk('boat', 4)]; todo = todo[len(c):]; jp = f'{H}/work/jobs_{b}_{c[0]}.json'; boat_jobs(b, c, jp)
            hold([B, '-b', '-Y', BOAT_BLEND[b], '--python', f'{H}/boat_bl.py', '--', f'{H}/raw/boats', 'render', jp,
                  f'{J41}/work/boats/place-{b}.json', '24'],
                 f'{b} views {c[0]:02d}-{c[-1]:02d} ({len(c)}x2 24spp)', None, 'raw/boats/', 'boat', len(c))

def ph_tray():
    for i in TRAY_IDX:
        if os.path.exists(f'{H}/raw/tray-{i:02d}.png'): continue
        jp = f'{H}/work/jobs_tray_{i}.json'; tray_jobs([i], jp)
        hold([B, '-b', '-Y', TRAY_BLEND, '--python', f'{H}/tray_bl.py', '--', f'{H}/raw', 'render', jp, '24'],
             f'tray still {i:02d}', None, 'raw/')

if __name__ == '__main__':
    for p in sys.argv[1:]:
        globals()['ph_' + p]()
        open(f'{H}/work/holds.log', 'a').write(f'{est():%F %T}|PHASE {p} DONE\n')
