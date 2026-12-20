#!/usr/bin/env python3
"""Recompute pdf_line/STATUS.json from disk: PDF sha256/bytes/pages re-hashed,
blind scores bound by sha from dashboard/blind_scores.json, stamps parsed from
plans/context/units/unit-NN/STAMPS.md, newer-version files flagged, U9 sketch
state read from the sketch folder. Curated state/score text is preserved;
counts and hashes are never hand-edited. Owner: whoever builds, scores or
stamps a unit PDF runs this in the same run (BUILDER_BRIEF/REVIEWER_BRIEF);
the dashboard census is the backstop."""
import json, os, re, glob, hashlib, subprocess, fcntl
from datetime import datetime
from zoneinfo import ZoneInfo

H = os.path.dirname(os.path.abspath(__file__))
HF = os.path.dirname(H)
PDFS = os.path.expanduser('~/workspace/your_files/section-zero-pdfs-ravi')
PLANS_UNITS = os.path.expanduser('~/workspace/section-zero/polish/plans/context/units')
_lock = open(f'{H}/.status_update.lock', 'w'); fcntl.flock(_lock, fcntl.LOCK_EX)


def sha_pages(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    pages = None
    try:
        out = subprocess.run(['pdfinfo', path], capture_output=True, text=True, timeout=30).stdout
        m = re.search(r'^Pages:\s*(\d+)', out, re.M)
        pages = int(m.group(1)) if m else None
    except Exception:
        pass
    return h.hexdigest(), os.path.getsize(path), pages


def stamps(n):
    f = f'{PLANS_UNITS}/unit-{n:02d}/STAMPS.md'
    rows = []
    if os.path.exists(f):
        for ln in open(f):
            cells = [c.strip() for c in ln.strip().strip('|').split('|')]
            if len(cells) >= 7 and re.fullmatch(r'[0-9a-f]{64}', cells[0]):
                rows.append({'sha256': cells[0], 'stage': cells[1], 'score': cells[2],
                             'verdict': cells[3], 'at': cells[6]})
    return rows


def blind_by_sha():
    out = {}
    f = f'{HF}/dashboard/blind_scores.json'
    if os.path.exists(f):
        for r in json.load(open(f)).get('scores', []):
            if r.get('sha256'):
                out[r['sha256']] = r['score']  # last row wins (later blind supersedes)
    return out


s = json.load(open(f'{H}/STATUS.json'))
units = s.setdefault('units', {})
blind = blind_by_sha()

# U1-U5: approved PDFs in plans/context (canonical), stamp rows beside them.
for n in range(1, 6):
    cands = [p for p in glob.glob(f'{PLANS_UNITS}/unit-{n:02d}/unit-{n:02d}-APPROVED-v*.pdf')
             + glob.glob(f'{PLANS_UNITS}/unit-{n:02d}-APPROVED-v*.pdf')
             if 'appendix' not in p]
    if not cands:
        continue
    p = sorted(cands)[-1]
    sha, size, pages = sha_pages(p)
    d = units.setdefault(f'U{n}', {})
    d.update({'version': re.search(r'APPROVED-(v\d+)', p).group(1),
              'pdf': os.path.relpath(p, os.path.expanduser('~/workspace/section-zero/polish')),
              'sha256': sha, 'pages': pages, 'bytes': size,
              'score': 100, 'score_kind': 'Hadi approved final',
              'state': 'approved 100; do not reopen'})
    d.setdefault('scores', {})['hadi'] = 'approved final 100'
    if n in (1, 2):
        d['scores']['hadi_live_video'] = '95 on live video 2026-12-19 21:11; not locked, A/B era'
    st = stamps(n)
    if st:
        d['stamps'] = st

# U6-U14: curated entries, verified against disk.
for n in range(6, 15):
    d = units.get(f'U{n}')
    if not d:
        continue
    p = os.path.join(PDFS, d['pdf'])
    if os.path.exists(p):
        sha, size, pages = sha_pages(p)
        d['sha256'], d['bytes'], d['pages'] = sha, size, pages
        if sha in blind:
            d.setdefault('scores', {})['blind'] = blind[sha]
    # flag a newer version file than the recorded one (never silently adopt it)
    m = re.search(r'v(\d+)', str(d.get('version', '')))
    cur = int(m.group(1)) if m else None
    # same series only: structure / full / plain version files are different lines
    if 'structure' in d['pdf']:
        pat = rf'{PDFS}/unit-{n:02d}/structure/*structure-v(\d+).pdf'
        pool = glob.glob(f'{PDFS}/unit-{n:02d}/structure/*.pdf')
    elif 'full' in d['pdf']:
        pat = rf'{PDFS}/unit-{n:02d}/unit-{n:02d}-ravi-full-v(\d+).pdf'
        pool = glob.glob(f'{PDFS}/unit-{n:02d}/*.pdf')
    else:
        pat = rf'{PDFS}/unit-{n:02d}/unit-{n:02d}-ravi-v(\d+).pdf'
        pool = glob.glob(f'{PDFS}/unit-{n:02d}/*.pdf')
    newer = []
    for f in pool:
        vm = re.fullmatch(pat, f)
        if vm and cur is not None and int(vm.group(1)) > cur:
            newer.append(os.path.relpath(f, PDFS))
    d['newer_version_files'] = sorted(newer)
    st = stamps(n)
    if st:
        d['stamps'] = st

# U9 sketch state from disk.
u9 = units.get('U9', {})
frames = sorted(glob.glob(f'{PDFS}/unit-09/sketches-20261219-2007/frame-*.png'))
sheet = f'{PDFS}/unit-09/u9-nessride-wip-sheet-20261219-2113.jpg'
u9['sketch'] = {
    'state': 'sketch-pending: no PDF build until Hadi confirms the ness-ride concept/framing',
    'wip_frames': [os.path.basename(f) for f in frames],
    'wip_sheet_shown': 'u9-nessride-wip-sheet-20261219-2113.jpg shown to Hadi 2026-12-19 21:13 EST'
                       if os.path.exists(sheet) else None,
    'blender_set': 'unit-09/sketches-20261219-2014-blender/'
                   if os.path.isdir(f'{PDFS}/unit-09/sketches-20261219-2014-blender') else 'not yet on disk',
    'hadi_direction_latest': '2026-12-19 21:26 EST: reduce camera-to-line angle, camera close '
                             'following on the shoulder of the ness arrow, walk along it; joining '
                             'arrows come from all different directions',
}
u9['state'] = ('SUPERSEDED: no PDF build until Hadi confirms ness-ride concept; WIP sketch frames '
               'A-F shown 21:13 EST, Hadi camera direction 21:26 EST, corrected Blender set pending')

s['units'] = {f'U{n}': units[f'U{n}'] for n in range(1, 15) if f'U{n}' in units}
s['line'] = ('U1-U5 approved 100; U6/U7 accepted final; U8 v36 cleanup 83/82 (Hadi stamp 80 on v31), '
             'PDF settled, camera work in Blender build; U9 PDF SUPERSEDED (Hadi under 20, '
             'sketch-pending, no PDF build); U10 full-v2 Hadi-rejected <10 + paused; '
             'U11 v9 77/77 paused; U12-U14 structure only')
s['owner'] = ('pdf line: whoever builds/scores/stamps a unit PDF rewrites this file in the same run '
              '(BUILDER_BRIEF.md / REVIEWER_BRIEF.md); dashboard census is the backstop')
s['refresh_rule'] = 'run python3 hidden_files/pdf_line/status_update.py on every version/score/stamp change; never hand-edit hashes or updated_est'
s['source'] = ('status_update.py: sha256/bytes/pages re-hashed from disk, blind scores sha-bound from '
               'dashboard/blind_scores.json, stamps from plans/context/units/unit-NN/STAMPS.md, '
               'U9 sketch state from unit-09 sketch folder')
now = datetime.now(ZoneInfo('America/New_York'))
s['updated_est'] = now.strftime('%Y-%m-%d %H:%M')
s['updated_at'] = now.strftime('%Y-%m-%d %H:%M EST')
json.dump(s, open(f'{H}/STATUS.json.tmp', 'w'), indent=1)
os.replace(f'{H}/STATUS.json.tmp', f'{H}/STATUS.json')
for k, d in s['units'].items():
    print(k, d.get('version'), 'score', d.get('score'), 'blind', (d.get('scores') or {}).get('blind'),
          'pages', d.get('pages'), 'newer', d.get('newer_version_files') or '-')
