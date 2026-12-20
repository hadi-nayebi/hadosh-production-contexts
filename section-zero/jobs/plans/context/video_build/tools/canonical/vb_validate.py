#!/usr/bin/env python3
"""Staging-wide validator wrapper for vb_gate G7 (M3, 2026-12-20).

Runs the staging tree's own tools/validate_compartments.py check() UNCHANGED (staging content and
staging tools are not edited) and fixes two measured faults on top of it:

1. UNIT ATTRIBUTION. validate_compartments labels errors with the scene root's `units` table
   (U01..U08 sequence partitions from the compartment era: root U06 = B078..B086.6, i.e. the end of
   story Unit 7, all of Unit 8 and Unit 9). So 541 of 782 staging errors read "unit U06" though
   they sit in Units 7, 8 and 9. Every line that names a beat is relabelled to the STORY unit of
   that beat from the per-video config video.json (units[].beats, the same map census/vb_status
   use). Lines that name only a root sequence partition read "seq-unit U06 (B078-B086.6)" so the
   two numbering schemes can never be confused again (story units are U1..U14, unpadded).

2. COVERAGE. The visual-compartments/2 checks (compartment_visual_wire) run only for root units
   that opted in (unit.visual with compartment keys, or a beat with visual.background) - today
   only root U06. Beats in every other unit (all of Units 1-6, Unit 7 up to B077) get only
   walk_layers on visual.nodes (time windows, anchors, track keys): their picture assets, their
   structured camera tracks and their audio takes were never checked. Added checks, labelled
   with the story unit, prefix "cov":
     C1 node assets   every beat and unit visual.nodes asset/mask/frames/views id is defined, its
                      file exists (or data: URI) and a 64-hex sha256 matches the file (same rule
                      as vb_gate G4, but for every beat of the film, every run).
     C2 camera        (beats outside opted-in units) visual.camera.track[*].at: "@Bxxx" anchors
                      name an existing beat of the SAME story unit; numeric at inside [0, dur].
     C3 audio         (beats outside opted-in units) beat.audio.take / beat.audio.pace.take, when
                      it is an asset id (no spaces; prose notes are skipped), names a defined
                      asset whose file exists.
   The legacy descriptive visual.layers lists ({"layer", "why"} prose) are NOT forced through the
   compartments/2 schema: that would only report schema non-conformance of documentation
   (measured: ~3,000 role/src/time lines across Units 1-14), not render defects.

usage: vb_validate.py ROOT [--tools <dir>] [--video-json <path>] [--summary]
       vb_validate.py --selftest
Prints ERROR/WARN lines in validate_compartments format, then INFO and per-unit counts.
"""
import copy, hashlib, json, os, re, sys
from collections import Counter

HOME = os.path.expanduser('~')
VIDEO_JSON = f'{HOME}/workspace/section-zero/polish/plans/context/video.json'
# M4 2026-12-20: src resolution root for the staging validator (validate_visual_compartments CONTEXT_ROOT /
# compartment_visual_wire VC_CONTEXT_ROOT). Staging carries no plans/, and with the env var unset every
# 'plans/context/...' src reference resolved from the staging tools dir: 203 of 782 staging ERROR lines
# (224 of 576 at baseline a4cdc6b) were 'file X does not exist' for files that exist (37 distinct, all resolved).
# Value = the plans/context checkout, as documented in compartment_visual_wire.py and test_compartments.py
# (the repo root ~/workspace/section-zero/polish leaves 2 false 'MOTION.md does not exist': bare basenames
# are searched beside CONTEXT_ROOT and ../knowledge). An explicit env var still wins.
CONTEXT_ROOT_DEFAULT = f'{HOME}/workspace/section-zero/polish/plans/context'
os.environ.setdefault('VC_CONTEXT_ROOT', CONTEXT_ROOT_DEFAULT)
BEAT_RE = r'B\d{3}(?:\.\d+)*'


def story_map(video_json=VIDEO_JSON):
    d = json.load(open(video_json))
    return {b: u['id'] for u in d.get('units', []) for b in (u.get('beats') or [])}


def _seq_ranges(units_raw):
    return {u.get('id'): (u.get('beats') or [None, None]) for u in units_raw}


def relabel(line, smap, seq=None):
    """Return the line with every root-sequence unit label replaced by the story unit of the beat
    it names; a bare sequence-unit label becomes 'seq-unit Uxx (first-last)'."""
    seq = seq or {}

    def unit_beat(m):
        b = m.group(2)
        return f'unit {smap.get(b, "U?")} beat {b}'
    out = re.sub(r'\bunit (U\d+) beat (' + BEAT_RE + r')', unit_beat, line)

    def path_beat(m):
        b = m.group(2)
        return f'units[{smap.get(b, "U?")}].beats[{b}]'
    out = re.sub(r'units\[(U\d+)\]\.beats\[(' + BEAT_RE + r')\]', path_beat, out)

    def bare(m):
        r = seq.get(m.group(1))
        rng = f' ({r[0]}-{r[1]})' if r and r[0] else ''
        return f'seq-unit {m.group(1)}{rng}{m.group(2)}'
    out = re.sub(r'\bunit (U\d{2,})(\b(?! beat))', bare, out)
    out = re.sub(r'units\[(U\d{2,})\](?!\.beats)', lambda m: f'seq-units[{m.group(1)}]', out)
    return out


def unit_of_line(line, smap):
    """Story unit a line belongs to (first beat id it names), or None."""
    m = re.search(r'\b(' + BEAT_RE + r')(?![\d])', line)
    if not m:
        return None
    b = m.group(1)
    while b and b not in smap and '.' in b:
        b = b.rsplit('.', 1)[0]
    return smap.get(b)


_sha = {}


def _sha256(p):
    st = os.stat(p)
    k = (st.st_ino, st.st_size, st.st_mtime_ns)
    if k not in _sha:
        _sha[k] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return _sha[k]


def _node_assets(nodes, path, out):
    for n in nodes or []:
        if not isinstance(n, dict):
            continue
        p = f'{path}/{n.get("id")}'
        for k in ('asset', 'mask'):
            if isinstance(n.get(k), str):
                out.append((p, n[k]))
        for f in n.get('frames') or []:
            if isinstance(f, list) and len(f) > 1 and isinstance(f[1], str):
                out.append((p, f[1]))
        for v in n.get('views') or []:
            if isinstance(v, list) and v and isinstance(v[0], str):
                out.append((p, v[0]))
        _node_assets(n.get('children'), p, out)
    return out


def coverage(s, scenes_dir, smap, opted_beats, ids):
    E = []
    assets = s.get('assets') or {}

    def asset_err(where, aid, what):
        ad = assets.get(aid)
        if not ad:
            E.append(f'{where}: {what} {aid!r} is not a defined asset'); return
        src = ad.get('src', '') if isinstance(ad, dict) else ''
        if not src or src.startswith('data:'):
            return
        p = os.path.normpath(os.path.join(scenes_dir, src))
        if not os.path.exists(p):
            E.append(f'{where}: {what} {aid!r} file missing {src}'); return
        sh = ad.get('sha256')
        if isinstance(sh, str) and len(sh) == 64 and _sha256(p) != sh:
            E.append(f'{where}: {what} {aid!r} sha256 does not match its file {src}')

    for b in s.get('beats', []):
        bid, u = b['id'], smap.get(b['id'], 'U?')
        vis = b.get('visual') or {}
        seen = set()
        for p, aid in _node_assets(vis.get('nodes'), '', []):   # C1
            if (p, aid) in seen:
                continue
            seen.add((p, aid))
            asset_err(f'cov unit {u} beat {bid}.nodes{p}', aid, 'asset')
        if bid in opted_beats:
            continue                                            # compartments/2 checks own it
        cam = vis.get('camera')                                 # C2
        dur = b['end'] - b['start']
        if isinstance(cam, dict) and isinstance(cam.get('track'), list):
            for i, k in enumerate(cam['track']):
                at = k.get('at') if isinstance(k, dict) else None
                w = f'cov unit {u} beat {bid}.camera.track[{i}]'
                if isinstance(at, list) and at and isinstance(at[0], str) and at[0].startswith('@'):
                    ab = at[0][1:]
                    if ab not in ids:
                        E.append(f'{w}: anchor {at[0]} beat does not exist')
                    elif smap.get(ab) != u:
                        E.append(f'{w}: anchor {at[0]} is in {smap.get(ab, "U?")}, outside its unit {u}')
                elif isinstance(at, (int, float)) and not (-0.001 <= at <= dur + 0.001):
                    E.append(f'{w}: at {at} outside the beat [0, {dur:.3f}]')
        au = b.get('audio')                                     # C3
        if isinstance(au, dict):
            for where, t in ((f'cov unit {u} beat {bid}.audio.take', au.get('take')),
                             (f'cov unit {u} beat {bid}.audio.pace.take', (au.get('pace') or {}).get('take')
                              if isinstance(au.get('pace'), dict) else None)):
                if isinstance(t, str) and re.fullmatch(r'[\w.\-]+', t):   # ids only; prose notes skipped
                    asset_err(where, t, 'take')
    for un in s.get('units', []):                               # C1 unit-level container nodes
        seen = set()
        for p, aid in _node_assets((un.get('visual') or {}).get('nodes'), '', []):
            if (p, aid) in seen:
                continue
            seen.add((p, aid))
            asset_err(f'cov seq-unit {un.get("id")} visual.nodes{p}', aid, 'asset')
    return E


def check(root_path, tools=None, video_json=VIDEO_JSON):
    root_path = os.path.abspath(root_path)
    tree = os.path.dirname(os.path.dirname(os.path.dirname(root_path)))   # .../muse-polish
    tools = tools or os.path.join(tree, 'tools')
    sys.path.insert(0, os.path.join(tree, 'system', 'capture'))
    sys.path.insert(0, tools)
    import validate_compartments as VC
    import compartment_visual_wire as CVW
    import scene_include
    E0, W0, info = VC.check(root_path)
    smap = story_map(video_json)
    # raw structure, as validate_compartments builds it (for opt-in + sequence labels)
    root = json.load(open(root_path))
    base = os.path.dirname(root_path)
    frags = {os.path.abspath(str(f)): json.load(open(f)) for f in scene_include.fragment_files(root_path)}
    beats = []
    for f, d in frags.items():
        if f != root_path:
            beats += [b for b in d.get('beats', []) if isinstance(b, dict) and 'id' in b]
    bid = {b['id']: b for b in beats}
    ids = []
    for e in root.get('beats', []):
        if isinstance(e, dict) and '$include' in e:
            f = os.path.abspath(os.path.join(base, e['$include'].split('#')[0]))
            ids += [b['id'] for b in frags.get(f, {}).get('beats', []) if isinstance(b, dict) and 'id' in b]
    if len(ids) != len(beats):
        ids = [b['id'] for b in beats]
    units_raw = []
    for u in root.get('units', []):
        if '$include' in u:
            units_raw += frags.get(os.path.abspath(os.path.join(base, u['$include'].split('#')[0])), {}).get('units', [])
        else:
            units_raw.append(u)
    opted = set()
    for u in units_raw:
        bb = u.get('beats') or []
        if CVW._opted_in(u, bid, ids) and len(bb) == 2 and bb[0] in ids and bb[1] in ids:
            opted.update(ids[ids.index(bb[0]):ids.index(bb[1]) + 1])
    seq = _seq_ranges(units_raw)
    s = scene_include.load(root_path)
    cov = coverage(s, base, smap, opted, set(ids))
    E = [relabel(l, smap, seq) for l in E0] + cov
    W = [relabel(l, smap, seq) for l in W0]
    per = Counter(unit_of_line(l, smap) or 'film' for l in E)
    info = dict(info or {})
    info.update({'errors_by_story_unit': dict(sorted(per.items(), key=lambda kv: (len(kv[0]), kv[0]))),
                 'coverage_errors': len(cov), 'compartments2_beats': len(opted),
                 'beats_unmapped': sorted(set(ids) - set(smap))})
    return E, W, info


# ------------------------------------------------------------------------------ selftest
def _selftest_lines():
    smap = {'B055': 'U5', 'B079': 'U7', 'B079.6': 'U8', 'B080.1': 'U8', 'B086.2': 'U9', 'B078': 'U7'}
    seq = {'U06': ['B078', 'B086.6'], 'U05': ['B049', 'B072']}
    cases = [
        ('unit U06 beat B079.layers -> U7', 'ERROR   unit U06 beat B079.layers[0:None]: no src',
         'ERROR   unit U7 beat B079.layers[0:None]: no src'),
        ('unit U06 beat B079.6.layers -> U8', 'ERROR   unit U06 beat B079.6.layers[146:None]: role',
         'ERROR   unit U8 beat B079.6.layers[146:None]: role'),
        ('path form -> U8', "ERROR   root.units[U06].beats[B080.1].visual.nodes[x]: src 'a'",
         "ERROR   root.units[U8].beats[B080.1].visual.nodes[x]: src 'a'"),
        ('audio subcompartment -> U9', 'ERROR   unit U06 beat B086.2.audio: missing "take"',
         'ERROR   unit U9 beat B086.2.audio: missing "take"'),
        ('bare sequence unit named as seq-unit', 'ERROR   unit U06.visual: no src',
         'ERROR   seq-unit U06 (B078-B086.6).visual: no src'),
        ('bare path sequence unit', 'WARN    root.units[U06].visual.nodes[g].src: x',
         'WARN    root.seq-units[U06].visual.nodes[g].src: x'),
        ('line without a unit label untouched', 'ERROR   beat B055: no timing', 'ERROR   beat B055: no timing'),
    ]
    ok = True
    for name, src, want in cases:
        got = relabel(src, smap, seq)
        good = got == want
        ok &= good
        print(f"{'ok' if good else 'FAIL'}: relabel {name}" + ('' if good else f' | got {got!r}'))
    for line, want in (('ERROR   unit U06 beat B079.6.layers[1]: x', 'U8'), ('ERROR   asset ravi-b026: dur', None),
                       ('ERROR   narration c1 [single]: speech outside beat B055 1-2', 'U5')):
        got = unit_of_line(relabel(line, smap, seq), smap)
        good = got == want
        ok &= good
        print(f"{'ok' if good else 'FAIL'}: unit_of_line {line[:40]!r} -> {got}")
    # M4: src-resolution root defaults to the plans/context checkout; an explicit env var wins (subprocess so the
    # module-level setdefault runs fresh both ways)
    import subprocess
    probe = 'import os,sys; sys.path.insert(0, %r); import vb_validate; print(os.environ["VC_CONTEXT_ROOT"])' % os.path.dirname(os.path.abspath(__file__))
    env0 = {k: v for k, v in os.environ.items() if k != 'VC_CONTEXT_ROOT'}
    for name, env, want in (('unset -> plans/context default', env0, CONTEXT_ROOT_DEFAULT),
                            ('explicit env wins', dict(env0, VC_CONTEXT_ROOT='/x/override'), '/x/override')):
        got = subprocess.run([sys.executable, '-c', probe], env=env, capture_output=True, text=True).stdout.strip()
        good = got == want
        ok &= good
        print(f"{'ok' if good else 'FAIL'}: VC_CONTEXT_ROOT {name} -> {got}")
    good = os.path.isdir(os.path.join(CONTEXT_ROOT_DEFAULT, 'units'))
    ok &= good
    print(f"{'ok' if good else 'FAIL'}: default root has units/ (src corpus present)")
    return ok


def _selftest_tree():
    """Planted both ways on a hard-linked scratch copy of staging (edited files are re-created,
    never written through a shared inode)."""
    import shutil, subprocess, tempfile
    src = f'{HOME}/workspace/section-zero/video_build/staging/section-zero/muse-polish'
    os.makedirs(f'{HOME}/workspace/scratch', exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='vbval-selftest-', dir=f'{HOME}/workspace/scratch')  # same fs: cp -al
    t = os.path.join(tmp, 'muse-polish')
    ok = True
    try:
        subprocess.run(['cp', '-al', src, t], check=True)
        rootp = os.path.join(t, 'system', 'scenes', 'section-zero-b001-035.final.json')
        mods = {}

        def plant(beat, fn):
            sys.path.insert(0, os.path.join(t, 'system', 'capture'))
            import scene_include
            for f in scene_include.fragment_files(rootp):
                d = json.load(open(f))
                for b in d.get('beats', []):
                    if isinstance(b, dict) and b.get('id') == beat:
                        fn(b)
                        txt = json.dumps(d, indent=1)
                        os.remove(f)                      # break the hard link first
                        open(f, 'w').write(txt)
                        return str(f)
            raise SystemExit(f'plant: {beat} not found')

        E0, _, i0 = check(rootp)
        base_u5 = [l for l in E0 if 'beat B055' in l and 'planted-missing' in l]
        base_u8 = [l for l in E0 if 'b080-1-planted' in l]
        good = not base_u5 and not base_u8
        ok &= good
        print(f"{'ok' if good else 'FAIL'}: unplanted copy carries no planted lines; per-unit {i0['errors_by_story_unit']}")
        lab_u06 = [l for l in E0 if re.search(r'\bunit U06 beat|units\[U06\]\.beats', l)]
        ok &= not lab_u06
        print(f"{'ok' if not lab_u06 else 'FAIL'}: no beat line still labelled with sequence unit U06 ({len(lab_u06)})")

        def p5(b):
            n = (b.get('visual') or {}).get('nodes') or []
            n[0]['asset'] = 'planted-missing-asset'
        plant('B055', p5)

        def p8(b):
            b['visual'].setdefault('layers', []).append({'id': 'b080-1-planted', 'role': 'element',
                                                         'time': [0, 999.0], 'src': 'x', 'asset': 'x'})
        plant('B080.1', p8)
        E1, _, i1 = check(rootp)
        u5 = [l for l in E1 if 'beat B055' in l and 'planted-missing-asset' in l]
        good = bool(u5) and all(unit_of_line(l, story_map()) == 'U5' and 'unit U5 beat B055' in l for l in u5)
        ok &= good
        print(f"{'ok' if good else 'FAIL'}: planted U5 B055 missing node asset caught + labelled U5: {u5[:1]}")
        u8 = [l for l in E1 if 'B080.1' in l and 'b080-1-planted' in l or ('B080.1' in l and '999' in l)]
        good = bool(u8) and all('U8' in l and 'U06' not in l for l in u8)
        ok &= good
        print(f"{'ok' if good else 'FAIL'}: planted U8 B080.1 bad layer caught + labelled U8: {u8[:1]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return ok


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['--selftest']:
        a = _selftest_lines()
        b = _selftest_tree() if '--no-tree' not in args else True
        print('SELFTEST', 'PASS' if (a and b) else 'FAIL')
        sys.exit(0 if (a and b) else 1)
    if not args or args[0].startswith('-'):
        print(__doc__); sys.exit(2)
    tools = args[args.index('--tools') + 1] if '--tools' in args else None
    vj = args[args.index('--video-json') + 1] if '--video-json' in args else VIDEO_JSON
    errs, warns, info = check(args[0], tools, vj)
    for e in errs:
        print('ERROR  ', e)
    if '--summary' not in args:
        for w in warns:
            print('WARN   ', w)
    print('INFO   ', json.dumps(info))
    print(f'COMPARTMENTS {len(errs)} errors, {len(warns)} warnings')
    sys.exit(1 if errs else 0)
