#!/usr/bin/env python3
"""Structure gate: one file per unit, scenes + beats, the same form for every unit.
Hadi 2026-12-20 23:21/23:30 ("give me the compartmentalization that I've asked"). Video-agnostic: every path comes
from a per-video config (default plans/context/structure.json) or args; unit borders come from the root units[].

Rules (one finding per JSON line on stdout; a final {"summary":...} line):
 S1 unit-file  each in-scope unit has exactly one <unit_file> with keys unit, scenes[], beats[]; the root includes
               its unit/scenes/beats/audio from it; no in-scope beat, scene, audio clip, cue, signal, track, space,
               word, asset or picture node is defined in any other fragment (chunk/legacy) or inline in the root.
 S2 scene_id   every in-scope beat has scene_id naming a scene of its own unit file; beat.unit matches the unit;
               no scene's beats leave its unit.
 S3 ownership  every picture node sits at a level owning its whole resolved span (beat -> scene -> unit -> film);
               a node leaving its owner, a root node not crossing a unit border, and every in-scope node of the
               legacy root picture tree (shown via beat timing.src) = finding.
 S4 registry   in-scope picture node with a bare `asset` and no `object_id`.
 S5 literals   stored clock literals in scope: legacy-tree node times + key times, beat timing.src windows,
               non-zero numeric scene/unit-clock times (beat-local numbers are allowed).
 S6 legacy     configured legacy files outside <archive_dir>, and unloaded scene files re-defining loaded beats.
 S7 canonical  root, in-scope unit files and objects/*.json are in canon.py form (key order kept, 2-space, one
               keyframe per line) so git diffs stay line-local (Ravi ruling 2026-12-21 00:31).
 S8 objects    registry = <objects_dir>/ one file per object {"<id>": {...}} named <id>.json, listed by the generated
               <objects_dir>/_index.json (sorted, = folder); root "objects" holds only {"$include": "<objects_dir>/_index.json"}.
               Each object declared inline in the root, a file whose key != its name, or an index/folder mismatch = finding.
Modes:  --strict (default; any in-scope finding fails)   --no-regress <base_sha> (fails only if a rule's in-scope
        count rises vs base)   --selftest (planted films: one per rule must fail, one correct film must pass).
Input:  --scenes <dir> (scenes dir; capture modules from <dir>/<capture_rel>) or --sha <commit> (asset-free extract
        from the mirror into config work_dir).  --units 1-4 (ordinal from root units[] ids, e.g. U03 -> 3).
Unit file form: {"unit": [ {root units[] entry} ], "scenes": [...], "beats": [...], "audio_runs": [...], ...};
        root units[] = {"$include": "<unit_file>#/unit"} (an $include inside an array splices an array).
Library: overlay_check(head_sha, files{repo_path: bytes|None}, units, cfg) -> (ok, line, findings) for the train.
"""
import sys, os, json, re, glob, copy, fnmatch, shutil, subprocess, argparse, importlib, pathlib, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DEF_CFG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'context', 'structure.json')
EPS = 1e-3
RULES = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8']
sys.path.insert(0, HERE); import canon
DICT_SECTIONS = ['cues', 'signals', 'tracks', 'spaces', 'words', 'assets']


def load_cfg(path=None):
    c = json.load(open(path or DEF_CFG))
    for k in ('mirror', 'work_dir'):
        if k in c: c[k] = os.path.expanduser(c[k])
    c.setdefault('capture_rel', os.path.relpath(c.get('repo_capture', '../capture'), c.get('repo_scenes', '.'))
                 if c.get('repo_scenes') else '../capture')
    c.setdefault('skip_dirs', ['assets', c.get('archive_dir', '_archive')])
    return c


def parse_units(s):
    out = set()
    for part in str(s).split(','):
        if '-' in part: a, b = part.split('-'); out |= set(range(int(a), int(b) + 1))
        elif part.strip(): out.add(int(part))
    return out


def unum(uid):
    m = re.search(r'(\d+)', str(uid)); return int(m.group(1)) if m else None


# ---------------------------------------------------------------- loading
def import_capture(capdir):
    capdir = os.path.abspath(capdir)
    for m in ('scene_include', 'scene_sequence'):
        sys.modules.pop(m, None)
    sys.path.insert(0, capdir)
    try:
        si = importlib.import_module('scene_include'); ss = importlib.import_module('scene_sequence')
    finally:
        sys.path.remove(capdir)
    return si, ss


def refs_of(v, out):
    if isinstance(v, list):
        for e in v: refs_of(e, out)
    elif isinstance(v, dict):
        if '$include' in v:
            r = v['$include']; out.extend(r if isinstance(r, list) else [r])
        for k, x in v.items():
            if k != '$include': refs_of(x, out)
    return out


def walk_nodes(nodes, fn, depth=0, parent=None):
    for n in nodes or []:
        if not isinstance(n, dict): continue
        fn(n, depth, parent)
        walk_nodes(n.get('children'), fn, depth + 1, n)


def count_nodes(nodes):
    c = [0]; walk_nodes(nodes, lambda n, d, p: c.__setitem__(0, c[0] + 1)); return c[0]


def node_values(nodes):
    """top-level node lists inside a fragment 'nodes' section (dict of lists/nodes, or a list)."""
    if isinstance(nodes, dict):
        for k, v in nodes.items():
            if k.startswith('_'): continue
            yield k, (v if isinstance(v, list) else [v])
    elif isinstance(nodes, list):
        yield 'nodes', nodes


class Film:
    def __init__(self, scenes_dir, cfg, capdir=None):
        self.dir = os.path.abspath(scenes_dir); self.cfg = cfg
        self.root_path = os.path.join(self.dir, cfg['root'])
        cd = os.path.join(self.dir, cfg['capture_rel'])
        if not os.path.isfile(os.path.join(cd, 'scene_include.py')) and capdir: cd = capdir   # tree without capture/
        si, ss = import_capture(cd)
        self.raw_root = json.load(open(self.root_path))
        self.reach = [str(p) for p in si.fragment_files(self.root_path)]
        spec = si.resolve(copy.deepcopy(self.raw_root), self.root_path)
        self.spec = ss.resolve(spec) if spec.get('sequence') else spec
        self.beats = [b for b in self.spec.get('beats', []) if isinstance(b, dict)]
        self.index = {b['id']: b for b in self.beats}
        self.order = {b['id']: i for i, b in enumerate(self.beats)}
        if self.beats and 'start' not in self.beats[0]:   # no sequence: derive from dur_s/src like scene_sequence
            t = 0.0
            for b in self.beats:
                tm = b.get('timing') or {}
                d = (tm['src'][1] - tm['src'][0]) if 'src' in tm else float(tm.get('dur_s', tm.get('hold_s', 0)))
                b['start'], b['end'] = t, t + d; t += d
        # unit of every beat from root units[] ranges over beat order
        self.units = [u for u in self.spec.get('units', []) if isinstance(u, dict)]
        self.beat_unit = {}
        for u in self.units:
            bb = u.get('beats') or []
            if len(bb) == 2 and bb[0] in self.order and bb[1] in self.order:
                for b in self.beats[self.order[bb[0]]:self.order[bb[1]] + 1]:
                    self.beat_unit[b['id']] = u['id']
                u['_S'], u['_E'] = self.index[bb[0]]['start'], self.index[bb[1]]['end']

    def rel(self, p): return os.path.relpath(p, self.dir)

    def unit_file(self, u):
        n = unum(u['id']); return self.cfg['unit_file'].format(nn=f'{n:02d}', n=n)


# ---------------------------------------------------------------- time resolution
def tval(v, film, zero, owner_end):
    """resolve one time value to film seconds; None if unknown."""
    if isinstance(v, (int, float)) and not isinstance(v, bool): return zero + float(v)
    if isinstance(v, str):
        if v == 'beat_end': return owner_end
        if v.startswith('@') and v[1:] in film.index: return film.index[v[1:]]['start']
        return None
    if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0].startswith('@'):
        b = film.index.get(v[0][1:])
        if b is None: return None
        if v[1] == 'beat_end': return b['end']
        if isinstance(v[1], (int, float)): return b['start'] + float(v[1])
    return None


def is_anchor(v):
    return (isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0].startswith('@')) or \
           (isinstance(v, str) and (v.startswith('@') or v == 'beat_end'))


def node_times(n):
    """(time values, key time values) stored on this node itself."""
    tv = list(n['time'][:2]) if isinstance(n.get('time'), list) else []
    kv = []
    tr = n.get('tracks')
    if isinstance(tr, dict):
        for keys in tr.values():
            if isinstance(keys, list):
                for k in keys:
                    if isinstance(k, list) and k: kv.append(k[0])
    return tv, kv


def span_of(n, film, zero, owner_end):
    tv, kv = node_times(n)
    ts = [tval(v, film, zero, owner_end) for v in tv + kv]
    ts = [t for t in ts if t is not None]
    return (min(ts), max(ts)) if ts else None


# ---------------------------------------------------------------- the rules
def run_rules(film, scope):
    F = []
    cfg = film.cfg

    def add(rule, unit, what, **kw):
        n = kw.pop('n', 1)
        F.append(dict(rule=rule, unit=unit, n=n, what=what, **kw))

    def uin(uid): return uid == 'film' or unum(uid) in scope
    inscope_beats = [b for b in film.beats if unum(film.beat_unit.get(b['id'], '')) in scope]
    ib = {b['id'] for b in inscope_beats}
    scope_units = [u for u in film.units if unum(u['id']) in scope]
    root_refs = [str(r) for r in refs_of(film.raw_root, [])]
    reach_rel = {film.rel(p) for p in film.reach}

    # ---- S1 unit files
    unit_raw = {}
    for u in scope_units:
        uf = film.unit_file(u); p = os.path.join(film.dir, uf)
        if not os.path.isfile(p):
            add('S1', u['id'], 'unit file missing', file=uf); continue
        try: d = json.load(open(p))
        except Exception as e: add('S1', u['id'], f'unit file unreadable: {e}', file=uf); continue
        unit_raw[u['id']] = d
        ue = d.get('unit')   # an object, or a one-element array: an array splice is the only way the loader can
        if isinstance(ue, list) and len(ue) == 1: ue = ue[0]   # put one entry into root units[] ($include in an array)
        if not isinstance(ue, dict): add('S1', u['id'], 'unit file key unit missing (object or [object])', file=uf)
        elif ue.get('id') != u['id']: add('S1', u['id'], f"unit file unit.id {ue.get('id')} != {u['id']}", file=uf)
        for k in ('scenes', 'beats'):
            if not isinstance(d.get(k), list): add('S1', u['id'], f'unit file key {k} missing or not a list', file=uf)
        if uf not in reach_rel: add('S1', u['id'], 'unit file not loaded by the root', file=uf)
        for sec in ('unit', 'scenes', 'beats'):
            if not any(r.split('#')[0] == uf and r.split('#', 1)[-1].startswith('/' + sec) for r in root_refs):
                add('S1', u['id'], f'root does not $include {uf}#/{sec}', file=cfg['root'])
        if not any(r.split('#')[0] == uf and r.split('#', 1)[-1].startswith('/audio') for r in root_refs):
            add('S1', u['id'], f'root does not $include {uf}#/audio_runs', file=cfg['root'])
    own_files = {film.unit_file(u) for u in scope_units}
    # inline definitions in the root
    for key in ('units', 'scenes', 'beats'):
        for e in film.raw_root.get(key) or []:
            if not isinstance(e, dict) or '$include' in e: continue
            uid = e.get('id') if key == 'units' else (film.beat_unit.get(e.get('id')) if key == 'beats'
                                                      else film.beat_unit.get((e.get('beats') or [None])[0]))
            if uid and unum(uid) in scope: add('S1', uid, f'{key[:-1]} {e.get("id")} defined inline in the root', file=cfg['root'])
    # other fragments (chunks) defining in-scope content
    for p in film.reach:
        rp = film.rel(p)
        if rp in own_files or os.path.abspath(p) == film.root_path: continue
        try: d = json.load(open(p))
        except Exception: continue
        if not isinstance(d, dict): continue
        bl = [b for b in (d.get('beats') or []) if isinstance(b, dict)]
        hit = [b['id'] for b in bl if b.get('id') in ib]
        units_here = sorted({film.beat_unit[b] for b in hit}, key=unum)
        for bid in hit: add('S1', film.beat_unit[bid], f'beat {bid} defined outside its unit file', file=rp)
        for sc in d.get('scenes') or []:
            if isinstance(sc, dict) and (sc.get('beats') or [None])[0] in ib:
                add('S1', film.beat_unit[sc['beats'][0]], f"scene {sc.get('id')} defined outside its unit file", file=rp)
        ar = d.get('audio_runs')
        runs = ar.values() if isinstance(ar, dict) else ([ar] if isinstance(ar, list) else [])
        for run in runs:
            for c in run if isinstance(run, list) else []:
                if isinstance(c, dict) and c.get('beat') in ib:
                    add('S1', film.beat_unit[c['beat']], f"audio clip {c.get('id')} defined outside its unit file", file=rp)
        if not units_here: continue
        u0 = units_here[0]
        for sec in DICT_SECTIONS:
            v = d.get(sec)
            n = len([k for k in v if not str(k).startswith('_')]) if isinstance(v, dict) else (len(v) if isinstance(v, list) else 0)
            if n: add('S1', u0, f'{n} {sec} entr(ies) in a chunk holding unit beats', file=rp, n=n, units=units_here)
        for key, ns in node_values(d.get('nodes')):
            n = count_nodes(ns)
            if n: add('S1', u0, f'{n} picture node(s) [{key}] in a chunk holding unit beats', file=rp, n=n, units=units_here)

    # ---- S2 scene_id / unit / scene borders
    for b in inscope_beats:
        uid = film.beat_unit[b['id']]
        if b.get('unit') != uid: add('S2', uid, f"beat {b['id']} unit={b.get('unit')} but its unit is {uid}")
        sid = b.get('scene_id')
        if not sid: add('S2', uid, f"beat {b['id']} has no scene_id"); continue
        d = unit_raw.get(uid)
        sids = {s.get('id') for s in (d or {}).get('scenes') or [] if isinstance(s, dict)}
        if sid not in sids: add('S2', uid, f"beat {b['id']} scene_id {sid} is not a scene of its unit file")
    for s in film.spec.get('scenes') or []:
        if not isinstance(s, dict): continue
        bb = s.get('beats') or []
        if len(bb) != 2 or bb[0] not in film.order: continue
        u0, u1 = film.beat_unit.get(bb[0]), film.beat_unit.get(bb[-1])
        if (unum(u0) in scope or unum(u1) in scope) and u0 != u1:
            add('S2', u0, f"scene {s.get('id')} beats {bb[0]}-{bb[-1]} straddle units {u0}/{u1}")

    # ---- S3 / S4 / S5 over picture layers
    def layer(nodes, owner, uid, zero, end, owner_ids):
        def fn(n, depth, parent):
            nid = n.get('id', '?')
            if n.get('asset') and not n.get('object_id'):
                add('S4', uid, f"{owner}: node {nid} bare asset {n['asset']} (no object_id)")
            tv, kv = node_times(n)
            if owner.startswith(('scene', 'unit')):
                nlit = sum(1 for v in tv + kv if isinstance(v, (int, float)) and not isinstance(v, bool) and v != 0)
                if nlit: add('S5', uid, f'{owner}: node {nid} {nlit} owner-clock literal(s)', n=nlit)
            sp = span_of(n, film, zero, end)
            if sp and (sp[0] < zero - EPS or sp[1] > end + EPS):
                add('S3', uid, f'{owner}: node {nid} span {sp[0]:.3f}-{sp[1]:.3f} leaves owner {zero:.3f}-{end:.3f}')
        walk_nodes(nodes, fn)

    for b in inscope_beats:
        uid = film.beat_unit[b['id']]
        layer((b.get('visual') or {}).get('nodes'), f"beat {b['id']}", uid, b['start'], b['end'], {b['id']})
        if isinstance((b.get('timing') or {}).get('src'), list):
            add('S5', uid, f"beat {b['id']} timing.src window (source-clock literal)", src_beat=b['id'])
    for s in film.spec.get('scenes') or []:
        if not isinstance(s, dict): continue
        bb = s.get('beats') or []
        if len(bb) != 2 or bb[0] not in film.index or bb[1] not in film.index: continue
        uid = film.beat_unit.get(bb[0])
        if unum(uid) not in scope: continue
        layer((s.get('visual') or {}).get('nodes'), f"scene {s.get('id')}", uid,
              film.index[bb[0]]['start'], film.index[bb[1]]['end'], None)
    for u in scope_units:
        if '_S' in u: layer((u.get('visual') or {}).get('nodes'), f"unit {u['id']}", u['id'], u['_S'], u['_E'], None)

    # root picture tree: legacy (source clock via beat timing.src) or film-level anchored nodes
    wins = [(b['timing']['src'][0], b['timing']['src'][1], film.beat_unit.get(b['id']))
            for b in film.beats if isinstance((b.get('timing') or {}).get('src'), list)]
    def ubound(t):   # unit id holding film time t
        for u in film.units:
            if '_S' in u and u['_S'] - EPS <= t < u['_E']: return u['id']
        return None
    def rwalk(n, pwin, anchored_parent):
        if not isinstance(n, dict): return
        nid = n.get('id', '?'); tv, kv = node_times(n)
        anchored = anchored_parent or any(is_anchor(v) for v in tv)
        if anchored:
            sp = span_of(n, film, 0.0, film.beats[-1]['end'] if film.beats else 0)
            us = sorted({ubound(sp[0]), ubound(sp[1] - EPS)} - {None}, key=unum) if sp else []
            tgt = [x for x in us if unum(x) in scope]
            if tgt:
                if n.get('asset') and not n.get('object_id'): add('S4', tgt[0], f'film: node {nid} bare asset {n["asset"]} (no object_id)')
                if len(us) < 2: add('S3', tgt[0], f'film: node {nid} at root but its span stays inside {us[0]} (belongs to the unit)')
            for ch in n.get('children') or []: rwalk(ch, pwin, True)
            return
        win = pwin
        if len(tv) == 2 and all(isinstance(v, (int, float)) for v in tv): win = (float(tv[0]), float(tv[1]))
        us = sorted({w[2] for w in wins if w[2] and win[0] < w[1] and win[1] > w[0]}, key=unum)
        tgt = [x for x in us if unum(x) in scope]
        if tgt:
            add('S3', tgt[0], f'legacy root picture node {nid} (unowned; shown via beat timing.src)', units=us)
            if n.get('asset') and not n.get('object_id'): add('S4', tgt[0], f'legacy: node {nid} bare asset {n["asset"]} (no object_id)')
            nlit = sum(1 for v in tv + kv if isinstance(v, (int, float)) and not isinstance(v, bool))
            if nlit: add('S5', tgt[0], f'legacy node {nid} {nlit} source-clock literal(s)', n=nlit, node=nid,
                         # keys must list every counted literal (time window tv + track keys kv):
                         # a declared new_keys allowance can only match what is listed here
                         # (U1-B-4 time [36.6, 38.3794] counted +2 but was unmatchable, 2026-12-21).
                         keys=[float(v) for v in tv + kv if isinstance(v, (int, float)) and not isinstance(v, bool)])
        for ch in n.get('children') or []: rwalk(ch, win, False)
    root = film.spec.get('root')
    if isinstance(root, dict):
        for ch in root.get('children') or []: rwalk(ch, (float('-inf'), float('inf')), False)

    # ---- S6 legacy / dead files
    skip = set(cfg.get('skip_dirs') or [])
    loaded = set(film.order)
    for p in sorted(glob.glob(os.path.join(film.dir, '**', '*'), recursive=True)):
        rp = film.rel(p)
        if not os.path.isfile(p) or rp.split(os.sep)[0] in skip: continue
        name = os.path.basename(p)
        if any(fnmatch.fnmatch(name, g) for g in cfg.get('legacy_globs') or []):
            add('S6', 'film', 'legacy file outside archive', file=rp); continue
        if not p.endswith('.json') or os.path.abspath(p) in {os.path.abspath(x) for x in film.reach}: continue
        try: d = json.load(open(p))
        except Exception: continue
        if not isinstance(d, dict): continue
        dup = [b.get('id') for b in d.get('beats') or [] if isinstance(b, dict) and b.get('id') in loaded]
        if dup:
            us = sorted({film.beat_unit.get(x) for x in dup if film.beat_unit.get(x)}, key=unum)
            add('S6', us[0] if us else 'film', f'unloaded file re-defines {len(dup)} loaded beat(s) {dup[0]}..{dup[-1]}', file=rp, units=us)

    # ---- S7 canonical form (line-local diffs) / S8 object registry folder (one file per object)
    od = cfg.get('objects_dir', 'objects')
    canon_files = [cfg['root']] + [film.unit_file(u) for u in scope_units] + \
        sorted(film.rel(p) for p in glob.glob(os.path.join(film.dir, od, '*.json')))
    for rp in canon_files:
        p = os.path.join(film.dir, rp)
        if os.path.isfile(p) and not canon.is_canonical(open(p, 'rb').read()):
            add('S7', 'film' if rp == cfg['root'] or rp.startswith(od + '/') else
                next((u['id'] for u in scope_units if film.unit_file(u) == rp), 'film'), 'file not in canonical form (canon.py --write)', file=rp)
    reg = (film.raw_root or {}).get('objects')
    want_inc = f'{od}/_index.json'
    if isinstance(reg, dict):
        for k in reg:
            if k in ('$include', '_readme'): continue
            add('S8', 'film', f'object {k} declared inline in the root (belongs in {od}/{k}.json)', file=cfg['root'])
        if reg.get('$include') not in (None, want_inc):
            add('S8', 'film', f'root objects $include {reg.get("$include")} != {want_inc}', file=cfg['root'])
    files = sorted(glob.glob(os.path.join(film.dir, od, '*.json')))
    obj_files = [p for p in files if os.path.basename(p) != '_index.json']
    for p in obj_files:
        try: d = json.load(open(p))
        except Exception: add('S8', 'film', 'object file unreadable', file=film.rel(p)); continue
        keys = [k for k in (d if isinstance(d, dict) else {}) if not k.startswith('_')]
        if keys != [os.path.basename(p)[:-5]]:
            add('S8', 'film', f'object file must hold exactly one object named after the file, has {keys[:3]}', file=film.rel(p))
    if obj_files or (isinstance(reg, dict) and '$include' in reg):
        ip = os.path.join(film.dir, od, '_index.json')
        try: inc = json.load(open(ip)).get('$include')
        except Exception: inc = None
        exp = [f'{od}/{os.path.basename(p)}' for p in obj_files]
        if inc != exp: add('S8', 'film', f'{od}/_index.json does not list the folder (regenerate: objects_index.py)', file=film.rel(ip))

    for f in F: f['in_scope'] = uin(f['unit'])
    return F


def counts(F):
    c = {r: {} for r in RULES}
    for f in F:
        c[f['rule']][f['unit']] = c[f['rule']].get(f['unit'], 0) + f['n']
    tot = {r: sum(n for f in F if f['rule'] == r and f['in_scope'] for n in [f['n']]) for r in RULES}
    return c, tot


# ---------------------------------------------------------------- git extraction
def git(cfg, *a, **kw):
    return subprocess.run(['git', '-C', cfg['mirror']] + list(a), capture_output=True, **kw)


def extract(sha, cfg, dest=None):
    """asset-free extract of scenes + capture at sha; returns the scenes dir. Cached by sha."""
    if git(cfg, 'cat-file', '-e', f'{sha}^{{commit}}').returncode != 0:
        subprocess.run(['timeout', '120', 'git', '-C', cfg['mirror'], 'fetch', '-q', '--depth', '1', 'origin', sha], capture_output=True)
    full = git(cfg, 'rev-parse', sha, text=True).stdout.strip() or sha
    dest = dest or os.path.join(cfg['work_dir'], full)
    sd = os.path.join(dest, cfg['repo_scenes'])
    if os.path.isfile(os.path.join(sd, cfg['root'])) and os.path.isfile(os.path.join(dest, '.complete')): return sd
    shutil.rmtree(dest, ignore_errors=True); os.makedirs(dest, exist_ok=True)
    olds = sorted((d for d in glob.glob(os.path.join(cfg['work_dir'], '[0-9a-f]' * 40)) if d != dest), key=os.path.getmtime)
    for d in olds[:-3]: shutil.rmtree(d, ignore_errors=True)   # keep the 3 newest extracts (~16 MB each)
    a = subprocess.Popen(['git', '-C', cfg['mirror'], 'archive', full, '--', cfg['repo_scenes'], cfg['repo_capture'],
                          f":(exclude){cfg['repo_scenes']}/assets"], stdout=subprocess.PIPE)
    t = subprocess.run(['tar', '-x', '-C', dest], stdin=a.stdout, capture_output=True); a.wait()
    if a.returncode or t.returncode: raise RuntimeError(f'git archive {full[:11]} failed: {t.stderr[-200:]}')
    open(os.path.join(dest, '.complete'), 'w').write(full)
    return sd


def evaluate(scenes_dir, cfg, scope, capdir=None):
    F, c, tot, _ = evaluate_b(scenes_dir, cfg, scope, capdir)
    return F, c, tot


def evaluate_b(scenes_dir, cfg, scope, capdir=None):
    """evaluate + the set of beat ids in the film (no-regress needs the base's ids for the new-beat S5 allowance)."""
    film = Film(scenes_dir, cfg, capdir); F = run_rules(film, scope); c, tot = counts(F)
    return F, c, tot, {b.get('id') for b in film.beats}


def new_beat_allow(F, base_beat_ids):
    """2026-12-21: a declared beat split/insert (B025 -> B025 + B025.1) adds a beat that carries its own timing.src
    window, i.e. exactly one more S5 source-clock literal per new beat, until the held Phase B timing conversion
    removes timing.src everywhere. Allowance = the in-scope S5 'timing.src window' findings on beats whose id is
    absent at base, and nothing else; any other S5 rise still fails. Strict mode never uses this."""
    if base_beat_ids is None: return {}
    n = sum(f['n'] for f in F if f['rule'] == 'S5' and f.get('in_scope') and f.get('src_beat')
            and f['src_beat'] not in base_beat_ids)
    return {'S5': n} if n else {}


def new_keys_allow(F, base_F, declared):
    """2026-12-21 (U3-R-2b): a row that must stamp fade/retire keys on a LEGACY-tree node has no anchor form
    available -- player ["@B",off] anchors do not resolve in the legacy tree and the timing conversion is held
    Phase B -- so its new source-clock key literals are unavoidable until then. Allowance = declared keys
    (spec "new_keys": [{"node": id, "t": key_time}, ...]) that match the candidate's EXCESS legacy key
    literals vs base, as a multiset of (node, t). A declared key already present at base earns nothing (no
    banking allowance for a stray), an undeclared rise still fails, strict mode never uses this."""
    if not declared: return {}
    from collections import Counter
    def bag(FF):
        return Counter((f['node'], t) for f in FF if f['rule'] == 'S5' and f.get('in_scope') and f.get('keys')
                       for t in f['keys'])
    decl = Counter()
    for d in declared:
        try:
            node, t = (d['node'], d['t']) if isinstance(d, dict) else (d[0], d[1])
            decl[(str(node), float(t))] += 1
        except Exception:
            continue
    n = sum(((bag(F) - bag(base_F)) & decl).values())
    return {'S5': n} if n else {}


def merge_allow(*allows):
    out = {}
    for a in allows:
        for r, n in (a or {}).items(): out[r] = out.get(r, 0) + n
    return out


def compare(tot, base_tot, allow=None):
    allow = allow or {}
    return [r for r in RULES if tot[r] > base_tot[r] + allow.get(r, 0)]


def _nr_line(worse, tot, base_tot, allow, tail):
    a = (' allow ' + json.dumps(allow) + ' (declared: new-beat timing.src / new_keys)') if allow else ''
    return ('structure_gate no-regress ' + ('FAIL ' + ','.join(f'{r} {base_tot[r]}->{tot[r]}' for r in worse) if worse else 'PASS')
            + a + tail + ' cand ' + json.dumps(tot))


def overlay_check(head_sha, files, scope, cfg=None, declared_new_keys=None):
    """Train/promote hook. files: {repo path: bytes or None(delete)} applied on head. No-regress vs head.
    Returns (ok, line, worse_findings)."""
    cfg = cfg or load_cfg()
    base_sd = extract(head_sha, cfg)
    base_F, _, base_tot, base_ids = evaluate_b(base_sd, cfg, scope)
    touched = {p: d for p, d in files.items() if p.startswith(cfg['repo_scenes'] + '/') or p.startswith(cfg['repo_capture'] + '/')}
    if not touched:
        return True, f"structure_gate no-regress PASS (no scene files changed) head {head_sha[:11]} " + json.dumps(base_tot), []
    base_root = base_sd[:-len(cfg['repo_scenes'])].rstrip('/')
    cand = os.path.join(cfg['work_dir'], 'cand-' + head_sha[:11] + '-' + str(os.getpid()))
    shutil.rmtree(cand, ignore_errors=True)
    shutil.copytree(base_root, cand, ignore=shutil.ignore_patterns('.complete'))
    try:
        for p, d in touched.items():
            fp = os.path.join(cand, p)
            if d is None:
                if os.path.exists(fp): os.remove(fp)
            else:
                os.makedirs(os.path.dirname(fp), exist_ok=True); open(fp, 'wb').write(d)
        F, _, tot = evaluate(os.path.join(cand, cfg['repo_scenes']), cfg, scope)
    finally:
        shutil.rmtree(cand, ignore_errors=True)
    allow = merge_allow(new_beat_allow(F, base_ids), new_keys_allow(F, base_F, declared_new_keys))
    worse = compare(tot, base_tot, allow)
    bkeys = {(f['rule'], f['what'], f.get('file')) for f in base_F}
    new = [f for f in F if f['in_scope'] and f['rule'] in worse and (f['rule'], f['what'], f.get('file')) not in bkeys]
    line = _nr_line(worse, tot, base_tot, allow, f' vs head {head_sha[:11]}')
    return not worse, line, new


def tree_check(scenes_dir, base_sha, scope, cfg=None, declared_new_keys=None):
    """live_promote hook: a local candidate scenes dir vs the live base sha, no-regress. -> (ok, line, new findings)"""
    cfg = cfg or load_cfg()
    base_sd = extract(base_sha, cfg)
    base_F, _, base_tot, base_ids = evaluate_b(base_sd, cfg, scope)
    F, _, tot = evaluate(scenes_dir, cfg, scope, capdir=os.path.join(base_sd, cfg['capture_rel']))
    allow = merge_allow(new_beat_allow(F, base_ids), new_keys_allow(F, base_F, declared_new_keys))
    worse = compare(tot, base_tot, allow)
    bkeys = {(f['rule'], f['what'], f.get('file')) for f in base_F}
    new = [f for f in F if f['in_scope'] and f['rule'] in worse and (f['rule'], f['what'], f.get('file')) not in bkeys]
    line = _nr_line(worse, tot, base_tot, allow, f' vs base {base_sha[:11]}')
    return not worse, line, new


# ---------------------------------------------------------------- selftest
def _film(d, cfg, mutate=None):
    """tiny correct film: U01 = B001-B002 (scene U01-S1), U02 = B003 (scene U02-S1)."""
    sec = os.path.join(d, 'section-zero'); os.makedirs(sec, exist_ok=True)
    def beat(i, u, s): return {'id': f'B00{i}', 'unit': u, 'scene_id': s, 'timing': {'dur_s': 2.0},
                               'visual': {'nodes': [{'id': f'n{i}', 'type': 'image', 'object_id': 'card', 'time': [0, 2]}]}}
    units = {
        '01': {'unit': [{'id': 'U01', 'beats': ['B001', 'B002'], 'visual': {'nodes': [
                   {'id': 'u1-wash', 'type': 'group', 'time': [['@B001', 0], ['@B002', 'beat_end']]}]}}],
               'scenes': [{'id': 'U01-S1', 'unit': 'U01', 'beats': ['B001', 'B002']}],
               'beats': [beat(1, 'U01', 'U01-S1'), beat(2, 'U01', 'U01-S1')], 'audio_runs': []},
        '02': {'unit': [{'id': 'U02', 'beats': ['B003', 'B003']}],
               'scenes': [{'id': 'U02-S1', 'unit': 'U02', 'beats': ['B003', 'B003']}],
               'beats': [beat(3, 'U02', 'U02-S1')], 'audio_runs': []}}
    objs = {'card': {'asset': 'card'}}
    root = {'format': 'muse-scene/2', 'objects': {'$include': 'objects/_index.json'}, 'assets': {'card': {'src': 'x.png'}},
            'units': [{'$include': f'section-zero/unit-{n}.json#/unit'} for n in units],
            'scenes': [{'$include': f'section-zero/unit-{n}.json#/scenes'} for n in units],
            'beats': [{'$include': f'section-zero/unit-{n}.json#/beats'} for n in units],
            'audio': [{'$include': f'section-zero/unit-{n}.json#/audio_runs'} for n in units],
            'root': {'id': 'film', 'type': 'group', 'children': [
                {'id': 'persistent-table', 'type': 'image', 'object_id': 'card', 'time': [['@B002', 0], ['@B003', 'beat_end']]}]}}
    extra = {}
    if mutate: mutate(root, units, extra)
    objs = extra.pop('_objs', objs); raw02 = extra.pop('_raw_unit02', False); skip_idx = extra.pop('_skip_index', False)
    units = {n: u for n, u in units.items() if u is not None}
    for n, u in units.items():
        open(os.path.join(sec, f'unit-{n}.json'), 'w').write(json.dumps(u, indent=1) if raw02 and n == '02' else canon.dumps(u) + '\n')
    for name, v in extra.items():
        os.makedirs(os.path.dirname(os.path.join(d, name)), exist_ok=True); json.dump(v, open(os.path.join(d, name), 'w'))
    for oid, o in (objs or {}).items():
        os.makedirs(os.path.join(d, 'objects'), exist_ok=True); open(os.path.join(d, 'objects', oid + '.json'), 'w').write(canon.dumps({oid: o}) + '\n')
    if objs is not None:
        idx = sorted(objs)[:1] if skip_idx else sorted(objs)
        open(os.path.join(d, 'objects', '_index.json'), 'w').write(canon.dumps({'$include': [f'objects/{k}.json' for k in idx]}) + '\n')
    open(os.path.join(d, cfg['root']), 'w').write(canon.dumps(root) + '\n')
    cap = os.path.join(d, cfg['capture_rel']); os.makedirs(cap, exist_ok=True)
    for m in ('scene_include.py', 'scene_sequence.py'): shutil.copy(os.path.join(cfg['_capture_src'], m), cap)
    return d


def selftest(cfg, capture_src):
    cfg = dict(cfg, root='film.json', unit_file='section-zero/unit-{nn}.json', capture_rel='capture',
               legacy_globs=['legacy-*.json'], skip_dirs=['assets', '_archive', 'capture'], _capture_src=capture_src)
    def s1(r, u, x):   # B002 moved into a chunk file
        b2 = u['01']['beats'].pop(1); x['section-zero/b001-005.json'] = {'beats': [b2]}
        r['beats'].insert(1, {'$include': 'section-zero/b001-005.json#/beats'})
    def s2(r, u, x): u['01']['beats'][0].pop('scene_id')
    def s3(r, u, x): u['01']['beats'][0]['visual']['nodes'][0]['time'] = [0, 5]
    def s4(r, u, x): u['02']['beats'][0]['visual']['nodes'][0] = {'id': 'bare', 'type': 'image', 'asset': 'card', 'time': [0, 1]}
    def s5(r, u, x): u['01']['beats'][0]['timing'] = {'src': [10.0, 12.0]}
    def s6(r, u, x): x['legacy-old.json'] = {'beats': []}
    def s6b(r, u, x): x['section-zero/unit-01-copy.json'] = {'beats': [dict(u['01']['beats'][0])]}
    def s3b(r, u, x): r['root']['children'].append({'id': 'legacy-room', 'type': 'image', 'object_id': 'card', 'time': [0, 30]}); \
        u['01']['beats'][1]['timing'] = {'src': [0, 2]}
    def s7(r, u, x): x['_raw_unit02'] = True
    def s8(r, u, x): r['objects'] = {'card': {'asset': 'card'}}; x['_objs'] = None
    def s8b(r, u, x): x['_objs'] = {'card': {'asset': 'card'}, 'boat': {'asset': 'card'}}; x['_skip_index'] = True
    cases = [('correct film', None, set()), ('S7 unit file not canonical', s7, {'S7'}), ('S8 inline root registry', s8, {'S8'}),
             ('S8 index != folder', s8b, {'S8'}), ('S1 beat in chunk', s1, {'S1'}), ('S2 no scene_id', s2, {'S2'}),
             ('S3 node leaves beat', s3, {'S3'}), ('S3 legacy root tree', s3b, {'S3', 'S5'}), ('S4 bare asset', s4, {'S4'}),
             ('S5 src literal', s5, {'S5'}), ('S6 legacy file', s6, {'S6'}), ('S6 unloaded duplicate', s6b, {'S6'})]
    base = os.path.join(cfg['work_dir'], 'selftest'); shutil.rmtree(base, ignore_errors=True)
    ok = True
    for i, (name, mut, want) in enumerate(cases):
        d = _film(os.path.join(base, f'c{i}'), cfg, mut)
        F, c, tot = evaluate(d, cfg, {1, 2})
        got = {r for r in RULES if tot[r]}
        good = got == want
        ok &= good
        print(('PASS ' if good else 'FAIL ') + f'{name}: rules with findings {sorted(got)} want {sorted(want) or "none"}'
              + ('' if good else ' ' + json.dumps([f['what'] for f in F][:5])))
    # no-regress: same bad film passes vs itself, a worse film fails
    Fb, _, tb = evaluate(os.path.join(base, 'c%d' % [c[0] for c in cases].index('S4 bare asset')), cfg, {1, 2})
    d = _film(os.path.join(base, 'worse'), cfg, lambda r, u, x: (s4(r, u, x), s2(r, u, x)))
    _, _, tw = evaluate(d, cfg, {1, 2})
    nr1 = compare(tb, tb) == []; nr2 = compare(tw, tb) == ['S2']
    print(('PASS' if nr1 else 'FAIL') + ' no-regress: unchanged bad film passes vs itself')
    print(('PASS' if nr2 else 'FAIL') + f' no-regress: added finding fails (worse={compare(tw, tb)})')
    ok &= nr1 and nr2
    # no-regress new-beat S5 allowance (2026-12-21, E25 split): base = correct film with timing.src on every beat
    def srcs(r, u, x):
        for uu in u.values():
            for b in uu['beats']: b['timing'] = {'src': [1.0, 3.0]}
    def split(r, u, x):   # B002 -> B002 + B002.1, new beat carries its own timing.src
        srcs(r, u, x); nb = json.loads(json.dumps(u['01']['beats'][1])); nb['id'] = 'B002.1'
        nb['visual']['nodes'][0]['id'] = 'n2.1'; u['01']['beats'].insert(2, nb)
        u['01']['unit'][0]['beats'] = ['B001', 'B002.1']; u['01']['scenes'][0]['beats'] = ['B001', 'B002.1']
    def stray(r, u, x):   # scene-owned node with an owner-clock literal (one more S5, not a beat)
        u['01']['scenes'][0].setdefault('visual', {})['nodes'] = [{'id': 'stray', 'type': 'group', 'time': [0, 1.5]}]
    def extra_src(r, u, x):   # no new beat, one more literal on an existing beat node's key
        srcs(r, u, x); stray(r, u, x)
    Fs, _, ts, ids_s = evaluate_b(_film(os.path.join(base, 'nb-base'), cfg, srcs), cfg, {1, 2})
    cases_nr = [('split adds 1 -> pass', split, []), ('split + stray literal -> fail', lambda r, u, x: (split(r, u, x), stray(r, u, x)), ['S5']),
                ('no new beat +1 -> fail', extra_src, ['S5'])]
    for name, mut, want in cases_nr:
        Fc, _, tc, _ = evaluate_b(_film(os.path.join(base, 'nb-' + str(len(name))), cfg, mut), cfg, {1, 2})
        allow = new_beat_allow(Fc, ids_s); w = compare(tc, ts, allow)
        good = w == want and tc['S5'] > ts['S5']
        ok &= good
        print(('PASS' if good else 'FAIL') + f" no-regress new-beat allowance: {name} (S5 {ts['S5']}->{tc['S5']} allow {allow} worse {w})")
    # no-regress declared new_keys allowance (2026-12-21, U3-R-2b): fade/retire keys stamped on a legacy node
    def legacy(r, u, x, extra=()):
        srcs(r, u, x)
        r['root']['children'].append({'id': 'legacy-ray', 'type': 'group', 'time': [0, 30],
                                      'tracks': {'opacity': [[1.0, 1.0]] + [[t, v] for t, v in extra]}})
    four = [(10.0, 1.0), (11.0, 0.0), (12.0, 1.0), (13.0, 0.0)]
    decl4 = [{'node': 'legacy-ray', 't': t} for t, _ in four]
    Fk, _, tk, _ = evaluate_b(_film(os.path.join(base, 'nk-base'), cfg, lambda r, u, x: legacy(r, u, x)), cfg, {1, 2})
    Fc, _, tc, _ = evaluate_b(_film(os.path.join(base, 'nk-cand'), cfg, lambda r, u, x: legacy(r, u, x, four)), cfg, {1, 2})
    cases_nk = [('declared 4 -> pass', decl4, []),
                ('declared 3 + 1 stray -> fail', decl4[:3], ['S5']),
                ('no declaration -> fail', None, ['S5']),
                ('declared pre-existing key banks nothing -> fail', decl4[:3] + [{'node': 'legacy-ray', 't': 1.0}], ['S5'])]
    for name, decl, want in cases_nk:
        allow = new_keys_allow(Fc, Fk, decl); w = compare(tc, tk, allow)
        good = w == want and tc['S5'] == tk['S5'] + 4
        ok &= good
        print(('PASS' if good else 'FAIL') + f" no-regress new_keys allowance: {name} (S5 {tk['S5']}->{tc['S5']} allow {allow} worse {w})")
    # declared time-window literals (U1-B-4): node gains time [2,3]; both declared -> pass, one -> fail
    def legacy_tw(r, u, x, tw=None):
        srcs(r, u, x)
        node = {'id': 'legacy-ray', 'type': 'group', 'tracks': {'opacity': [[1.0, 1.0]]}}
        if tw: node['time'] = tw
        r['root']['children'].append(node)
    Fb, _, tb, _ = evaluate_b(_film(os.path.join(base, 'tw-base'), cfg, lambda r, u, x: legacy_tw(r, u, x)), cfg, {1, 2})
    Fw, _, tw_, _ = evaluate_b(_film(os.path.join(base, 'tw-cand'), cfg, lambda r, u, x: legacy_tw(r, u, x, [2.0, 3.0])), cfg, {1, 2})
    for name, decl, want in [('declared time window 2 -> pass', [{'node': 'legacy-ray', 't': 2.0}, {'node': 'legacy-ray', 't': 3.0}], []),
                             ('declared time window 1 of 2 -> fail', [{'node': 'legacy-ray', 't': 2.0}], ['S5'])]:
        allow = new_keys_allow(Fw, Fb, decl); w = compare(tw_, tb, allow)
        good = w == want and tw_['S5'] == tb['S5'] + 2
        ok &= good
        print(('PASS' if good else 'FAIL') + f" no-regress new_keys allowance: {name} (S5 {tb['S5']}->{tw_['S5']} allow {allow} worse {w})")
    strict_ok = tc['S5'] > 0   # strict mode never applies the allowance: the candidate still has S5 findings
    ok &= strict_ok
    print(('PASS' if strict_ok else 'FAIL') + f" strict unchanged: candidate S5={tc['S5']} still fails strict")
    shutil.rmtree(base, ignore_errors=True)
    print('SELFTEST ' + ('PASS' if ok else 'FAIL')); return 0 if ok else 1


# ---------------------------------------------------------------- cli
def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--config'); ap.add_argument('--scenes'); ap.add_argument('--sha')
    ap.add_argument('--units', default='1-4'); ap.add_argument('--strict', action='store_true')
    ap.add_argument('--no-regress', dest='base'); ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--new-keys', help='JSON list of declared new legacy key literals [{"node":id,"t":time}] (no-regress only)')
    ap.add_argument('--limit', type=int, default=200, help='max finding lines printed (counts are always complete)')
    ap.add_argument('--counts-only', action='store_true')
    a = ap.parse_args()
    cfg = load_cfg(a.config)
    os.makedirs(cfg['work_dir'], exist_ok=True); os.environ['TMPDIR'] = cfg['work_dir']; tempfile.tempdir = cfg['work_dir']
    scope = parse_units(a.units)
    if a.selftest:
        cap = os.path.join(a.scenes, cfg['capture_rel']) if a.scenes else None
        if not cap or not os.path.isfile(os.path.join(cap, 'scene_include.py')):
            head = git(cfg, 'ls-remote', 'origin', f"refs/heads/{cfg['live_branch']}", text=True).stdout.split()[0]
            cap = os.path.join(extract(head, cfg), cfg['capture_rel'])
        return selftest(cfg, os.path.abspath(cap))
    sd = a.scenes or extract(a.sha or git(cfg, 'ls-remote', 'origin', f"refs/heads/{cfg['live_branch']}", text=True).stdout.split()[0], cfg)
    F, c, tot = evaluate(sd, cfg, scope)
    if not a.counts_only:
        for f in [f for f in F if f['in_scope']][:a.limit]: print(json.dumps(f))
    if a.base:
        bF, _, btot, bids = evaluate_b(extract(a.base, cfg), cfg, scope)
        allow = merge_allow(new_beat_allow(F, bids),
                            new_keys_allow(F, bF, json.loads(a.new_keys) if a.new_keys else None))
        worse = compare(tot, btot, allow)
        print(json.dumps({'summary': 'structure_gate', 'mode': 'no-regress', 'base': a.base, 'scope': a.units,
                          'in_scope_totals': tot, 'base_totals': btot, 'allow': allow, 'worse': worse, 'per_unit': c, 'fail': bool(worse)}))
        return 1 if worse else 0
    fail = any(tot.values())
    print(json.dumps({'summary': 'structure_gate', 'mode': 'strict', 'scope': a.units, 'in_scope_totals': tot,
                      'per_unit': c, 'findings_in_scope': sum(1 for f in F if f['in_scope']), 'fail': fail}))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
