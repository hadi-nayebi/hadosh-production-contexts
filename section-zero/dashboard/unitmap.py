#!/usr/bin/env python3
"""ONE beat universe for every dashboard panel (v100, Hadi 2026-12-13 01:40: BEATS tile still showed
old letter ids 75a/82a-d/94a-j and missed B035.1/B049.1/B059.1/B068.1, flat, not grouped by unit).

Truth, read at run time (never typed here):
  - plans/context/BEAT_IDS.md       old letter ids = aliases (B094j -> B094.10); letters now = VERSIONS
  - plans/context/UNITS.md          live unit rows; '~~unit-NN' rows = ABSORBED (their leftovers = folded)
  - units/unit-NN/unit-NN.json      beats in locked order (units 1-7 locked/approved)
  - units/unit-NN/TRANSCRIPT_LOCKED.md / TRANSCRIPT_v*.md   lock state; newest proposed transcript order
  - unit_layout.json (this dir)     display slots whose transcript dir != json file (new Unit 8 = unit-08
                                    transcripts, old unit-10 json); maintained by the MAIN-CHAT SYNC step
  - unit_events.json (this dir)     dated Hadi stamps (approved / visuals stamped) with main-chat cites
Rules: a beat belongs to the FIRST unit (in display order) that lists it; later not-discussed units lose
claimed beats. ALT/letter files (B060-ALT-a, B019a) are versions of their beat, never beats.
Beats in absorbed units that no live unit lists = 'folded' (Unit 7 lock: B074/B075/B077).
self_test() fails if an alias id or a version id is a beat, or a unit-listed beat is missing.
"""
import os, re, json, glob, sys

CTX = os.path.expanduser('~/workspace/section-zero/polish/plans/context')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CTX)
import beatids  # Context's resolver (aliases from BEAT_IDS.md)

# v114 (06:47 Unit12 v6): B101.0a is an inserted beat (point+letter), not a version;
# versions are letter directly after Bddd (B094j) or -ALT-a only.
BEAT_RX = re.compile(r'^B\d{3}(?:\.\d+[a-z]?)?$')


def aliases():
    return dict(beatids.aliases())


def canon(b):
    b = beatids.canon(b.strip())
    m = re.match(r'^(B\d{3}(?:\.\d+[a-z]?)?)(?:\(?s(\d)\)?)?$', b)
    return (m.group(1), m.group(2)) if m else (b, None)


def sort_key(b):
    m = re.match(r'B(\d{3})(?:\.(\d+)([a-z]?))?', b)
    return (int(m.group(1)), int(m.group(2) or 0), m.group(3) or '') if m else (9999, 0, '')


def _units_md():
    try:
        t = open(CTX + '/UNITS.md').read()
    except Exception:
        return '', set()
    absorbed = set(re.findall(r'^\|\s*~~(unit-\d\d)', t, re.M))
    return t, absorbed


def _json(uid):
    f = f'{CTX}/units/{uid}/{uid}.json'
    try:
        return json.load(open(f))
    except Exception:
        return None


def _transcript_ids(path):
    ids = []
    for l in open(path, encoding='utf-8', errors='replace'):
        m = re.match(r'^\|?\s*\*{0,2}(B\d{3}(?:\.\d+)?[a-z]?)(?:\s*\(?s([12])\)?)?\s*(?:\||\s)', l)
        if m:
            ids.append(m.group(1) + ('s' + m.group(2) if m.group(2) else ''))
    return ids


def _newest_transcript(d):
    fs = glob.glob(f'{CTX}/units/{d}/TRANSCRIPT_v*.md')
    def vk(f):
        m = re.search(r'_v(?:A)?(\d+)', f)
        return (int(m.group(1)) if m else 0, os.path.getmtime(f))
    return max(fs, key=vk) if fs else None


def build():
    t, absorbed = _units_md()
    try:
        layout = json.load(open(HERE + '/unit_layout.json'))
    except Exception:
        layout = {'slots': []}
    try:
        events = json.load(open(HERE + '/unit_events.json'))
    except Exception:
        events = {}
    override = {s['json']: s for s in layout.get('slots', [])}
    drop = {s['json'] for s in layout.get('drop', [])}  # old containers absorbed by a unit split (03:23 Unit10->10+11): beats folded, no tile
    slot_dirs = {s.get('transcript_dir') for s in layout.get('slots', [])}
    units, owner, folded_pool = [], {}, []
    # v103: Context re-used struck container files (unit-08.json now = NEW Unit 8 concept sphere,
    # unit-09/10.json emptied, 02:20). A struck row is absorbed only while its json beats are
    # held by ANOTHER unit's TRANSCRIPT_LOCKED; a re-filled container is a live unit again.
    lock_ids = {}
    for lf in glob.glob(f'{CTX}/units/unit-*/TRANSCRIPT_LOCKED.md'):
        if 'LOCK ON HOLD' in open(lf, encoding='utf-8', errors='replace').read(400):
            continue  # v107: lock paused (Unit 10 v7, Hadi 04:04) — newest TRANSCRIPT_vN is truth
        lock_ids[os.path.basename(os.path.dirname(lf))] = {canon(x)[0] for x in _transcript_ids(lf)}
    n = 0
    for i in range(1, 100):
        uid = 'unit-%02d' % i
        d = _json(uid)
        if d is None:
            if not os.path.isdir(f'{CTX}/units/{uid}'):
                break
            continue
        if d.get('retired'):
            folded_pool += [canon(b)[0] for b in d.get('beats', []) if re.match(r'B\d', b)]  # retired container beats = folded, not orphans (Unit10 v12 lock 04:25)
            continue
        listed = [b for b in d.get('beats', []) if re.match(r'B\d', b)]
        if uid in drop:
            folded_pool += [canon(b)[0] for b in listed]
            continue
        if not listed and uid not in override:
            continue  # emptied container (unit-09/10 after the 02:20 re-use): no beats, no tile
        others = set().union(*[v for k, v in lock_ids.items() if k != uid]) if lock_ids else set()
        if uid in absorbed and uid not in override and {canon(b)[0] for b in listed} <= others:
            folded_pool += [canon(b)[0] for b in listed]
            continue
        slot = override.get(uid)
        tdir = (slot or {}).get('transcript_dir', uid)
        lockf = f'{CTX}/units/{tdir}/TRANSCRIPT_LOCKED.md'
        src_ids, src = listed, f'units/{uid}/{uid}.json'
        lock = os.path.exists(lockf) and 'LOCK ON HOLD' not in open(lockf, encoding='utf-8', errors='replace').read(400)
        if not lock:
            # Unit 2's lock lives in TRANSCRIPT_v1.md header ('LOCKED by Hadi')
            for f in glob.glob(f'{CTX}/units/{tdir}/TRANSCRIPT_v*.md'):
                if 'LOCKED by Hadi' in open(f, encoding='utf-8', errors='replace').read(400):
                    lock = True
        newest = _newest_transcript(tdir) if (tdir in slot_dirs or uid in override) and not lock else None
        if lock and uid in override:
            # Locked slot whose json is a different/empty container (Unit 10 lock 03:59:
            # json unit-11 empty, beats live in units/unit-10/TRANSCRIPT_LOCKED.md).
            ti = _transcript_ids(lockf)
            if ti:
                src_ids, src = ti, os.path.relpath(lockf, CTX)
        elif newest:
            ti = _transcript_ids(newest)
            if ti:
                src_ids, src = ti, os.path.relpath(newest, CTX)
        n += 1
        ev = events.get(uid, {})
        state = 'approved' if ev.get('approved') else 'locked' if lock else ('held' if ev.get('held') else 'proposed' if (newest or ev.get('proposed')) else 'not discussed')
        chips = [state]
        if ev.get('visuals_stamped'):
            chips.append('visuals stamped')
        if ev.get('pdf'):
            chips.append(ev['pdf'])
        bl = []
        for b in src_ids:
            if re.match(r'^B\d{3}(?:-ALT-[a-z]|[a-z])$', beatids.canon(b)):
                continue  # version of a beat (B087-ALT-a): shown under its beat, never a beat
            c, part = canon(b)
            if part == '1' and not b.endswith('s2'):
                # closing hinge sentence (B021s1/B036s1): the beat file belongs to the unit holding s2
                if any(canon(x)[0] == c and canon(x)[1] == '2' for x in sum([u['_listed'] for u in units], [])) or c in owner:
                    continue
                bl.append({'id': c, 'part': 's1'}); continue
            if c in owner:
                continue
            owner[c] = n
            bl.append({'id': c, 'part': ('s' + part) if part else None})
        title = (slot or {}).get('title') or d.get('title') or uid
        units.append({'n': n, 'label': f'Unit {n}', 'file': uid, 'transcript_dir': tdir, 'title': title,
                      'state': state, 'chips': chips, 'events': ev, 'beats': bl, 'beat_source': src,
                      '_listed': src_ids})
    # v109: layout-only extra slots — a unit Hadi created in main chat whose
    # transcript dir has no live json container (Unit 14, Hadi 05:38: answer +
    # invitation as its own unit; unit-14.json is a retired tombstone and
    # unit-18..21 are retired, so no container exists to slot into).
    for slot in layout.get('extra_slots', []):
        tdir = slot['transcript_dir']
        # v115 (2026-12-13 06:58 all 14 locked): extra slot must read TRANSCRIPT_LOCKED
        # first — Unit 14 stayed 'proposed' from TRANSCRIPT_v4 after Hadi locked it.
        lockf = f'{CTX}/units/{tdir}/TRANSCRIPT_LOCKED.md'
        lock = os.path.exists(lockf) and 'LOCK ON HOLD' not in open(lockf, encoding='utf-8', errors='replace').read(400)
        newest = lockf if lock else _newest_transcript(tdir)
        ti = _transcript_ids(newest) if newest else []
        if not ti:
            continue
        n += 1
        ev = events.get(tdir, {})
        state = 'approved' if ev.get('approved') else ('locked' if lock else 'held' if ev.get('held') else 'proposed')
        chips = [state] + ([ev['pdf']] if ev.get('pdf') else [])
        bl = []
        for b in ti:
            c, part = canon(b)
            if c in owner or not BEAT_RX.match(c):
                continue
            owner[c] = n
            bl.append({'id': c, 'part': ('s' + part) if part else None})
        units.append({'n': n, 'label': f'Unit {n}', 'file': tdir, 'transcript_dir': tdir,
                      'title': slot.get('title') or tdir, 'state': state, 'chips': chips,
                      'events': ev, 'beats': bl,
                      'beat_source': os.path.relpath(newest, CTX), '_listed': ti})
    # hinge s1 entries: drop when the same beat's s2 lives in the next unit (keep as a hinge marker only)
    for u in units:
        for b in u['beats']:
            if b.get('part') == 's1':
                b['hinge'] = True
    beats = [b['id'] for u in units for b in u['beats'] if not b.get('hinge')]
    # v103: folded beats named in UNITS.md lock rows ('B074/B075/B077 folded into rewritten lines')
    try:
        for m in re.finditer(r'((?:B\d{3}(?:\.\d+)?/)*B\d{3}(?:\.\d+)?) folded', open(f'{CTX}/UNITS.md', encoding='utf-8').read()):
            folded_pool += m.group(1).split('/')
    except OSError:
        pass
    folded = sorted({b for b in folded_pool if b not in owner}, key=sort_key)
    al = aliases()
    files = sorted(os.path.basename(f)[:-3] for f in glob.glob(CTX + '/B*.md') if re.match(r'B\d', os.path.basename(f)))
    versions, alias_files, orphan = {}, [], []
    for f in files:
        if f in al:
            alias_files.append(f); continue
        m = re.match(r'^(B\d{3})(?:-ALT-([a-z])|([a-z]))$', f)
        if m:
            versions.setdefault(m.group(1), []).append(m.group(2) or m.group(3)); continue
        if BEAT_RX.match(f) and f not in owner and f not in folded:
            orphan.append(f)
    for u in units:
        for b in u['beats']:
            b['versions'] = versions.get(b['id'], [])
            b['file'] = os.path.exists(f"{CTX}/{b['id']}.md")
        u.pop('_listed', None)
    hinge_parts = [b['id'] + 's1' for u in units for b in u['beats'] if b.get('hinge')]
    return {'units': units, 'beats': beats, 'beats_total': len(beats), 'hinge_parts': hinge_parts,
            'transcript_lines_total': len(beats) + len(hinge_parts), 'folded': folded,
            'versions': versions, 'alias_files': alias_files, 'orphan_files': orphan,
            'units_total': len(units),
            'units_by_state': {s: sum(1 for u in units if u['state'] == s) for s in ('approved', 'locked', 'proposed', 'held', 'not discussed')},
            'source': 'UNITS.md + units/unit-NN json + TRANSCRIPT_LOCKED/v* + BEAT_IDS.md aliases + dashboard unit_layout.json/unit_events.json',
            'rule': 'letters = versions, point numbers = inserted beats, old letter ids = aliases only (BEAT_IDS.md, Hadi 23:08)'}


def unit_of_beat(um):
    return {b['id']: u['n'] for u in um['units'] for b in u['beats'] if not b.get('hinge')}


def self_test(um=None, planted=False):
    """Fail on: alias id used as a beat, version id used as a beat, unit-listed beat missing, duplicate."""
    um = um or build()
    al = aliases()
    errs = []
    ids = list(um['beats'])
    if planted:
        ids = ids + ['B094j', 'B060-ALT-a']
        import copy
        um = copy.deepcopy(um)
        u0 = um['units'][0]  # planted stale version: source v9, title names v1 (works even when all units locked)
        u0['beat_source'] = 'units/unit-01/TRANSCRIPT_v9.md'; u0['title'] += ' transcript v1 proposed'
        for u in um['units']:  # planted locked shown proposed (Unit 14 extra-slot v115 class)
            lf = f"{CTX}/units/{u.get('transcript_dir')}/TRANSCRIPT_LOCKED.md"
            if os.path.exists(lf) and 'LOCK ON HOLD' not in open(lf, encoding='utf-8', errors='replace').read(400):
                u['state'] = 'proposed'; break
        for u in um['units']:  # planted on-hold shown locked (Unit 10 v7 class)
            lf = f"{CTX}/units/{u.get('transcript_dir')}/TRANSCRIPT_LOCKED.md"
            if os.path.exists(lf) and 'LOCK ON HOLD' in open(lf, encoding='utf-8', errors='replace').read(400):
                u['state'] = 'locked'; break
    for b in ids:
        if b in al:
            errs.append(f'alias as beat: {b} (= {al[b]})')
        if not BEAT_RX.match(b):
            errs.append(f'not a beat id (version/letter?): {b}')
    if len(set(ids)) != len(ids):
        errs.append('duplicate beat ids')
    for u in um['units']:  # stale-version gate: title/chips must name the newest transcript version read
        m = re.search(r'TRANSCRIPT_v(\d+)', u.get('beat_source') or '')
        if m:
            named = re.findall(r'transcript v(\d+)', (u.get('title') or '') + ' ' + ' '.join(u.get('chips') or []), re.I)
            if named and any(x != m.group(1) for x in named):
                errs.append(f"stale transcript version: {u['label']} title/chips name v{named} but source is v{m.group(1)}")
    for u in um['units']:
        lf = f"{CTX}/units/{u.get('transcript_dir')}/TRANSCRIPT_LOCKED.md"
        if os.path.exists(lf) and 'LOCK ON HOLD' in open(lf, encoding='utf-8', errors='replace').read(400):
            if u['state'] == 'locked' or 'TRANSCRIPT_LOCKED' in (u.get('beat_source') or ''):
                errs.append(f"lock on hold shown locked: {u['label']} state={u['state']} source={u.get('beat_source')}")
        elif os.path.exists(lf) and u['state'] not in ('locked', 'approved'):
            errs.append(f"locked transcript shown {u['state']}: {u['label']} source={u.get('beat_source')}")
    seen = set(ids)
    for u in um['units']:
        if not [b for b in u['beats'] if not b.get('hinge')]:
            errs.append(f"empty unit tile: {u['label']} ({u['file']}, source {u.get('beat_source')})")
        for b in u['beats']:
            if not b.get('hinge') and b['id'] not in seen:
                errs.append(f"unit-listed beat missing: {b['id']} ({u['label']})")
    for uid in ('unit-01', 'unit-02', 'unit-03', 'unit-04', 'unit-05', 'unit-06', 'unit-07'):
        d = _json(uid) or {}
        for b in d.get('beats', []):
            c, part = canon(b)
            if part != '1' and c not in seen:
                errs.append(f'{uid} lists {c}, not in universe')
    return errs


if __name__ == '__main__':
    um = build()
    if '--test' in sys.argv:
        e = self_test(um)
        p = self_test(um, planted=True)
        print('real:', 'PASS' if not e else e)
        print('planted:', 'CAUGHT %d' % len(p) if p else 'MISSED (test broken)')
        sys.exit(1 if e or not p else 0)
    for u in um['units']:
        print(u['label'], u['file'], u['state'], u['chips'], len([b for b in u['beats'] if not b.get('hinge')]),
              ' '.join(b['id'] + ('*' if b.get('hinge') else '') + ('[' + ''.join(b['versions']) + ']' if b['versions'] else '') for b in u['beats']))
    print('total', um['beats_total'], 'folded', um['folded'], 'orphan', um['orphan_files'], 'alias files', len(um['alias_files']))
