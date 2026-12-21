#!/usr/bin/env python3
"""Shared library for the JSON-layer edit operations (Hadi 2026-12-21 00:43: later units are built and edited with the
same atomic operations as Units 1-4, so every op is a generic tool).

Video-agnostic: paths come from the per-video structure config (plans/context/structure.json: root, unit_file,
skip_dirs, archive_dir); ids are always CLI arguments. Proof functions are IMPORTED from
plans/core/checks/migration_acceptance.py (resolver twin, player, file diff, timing classifier, structure gate),
never copied.

Write rule: a file already in canonical form (canon.is_canonical) is written with canon.dumps; any other file keeps
its own byte style (migration_acceptance.jstyle/jwrite) so diffs stay line-local. A file neither form reproduces is
refused (root: edited only by text-span insertion, see insert_after_element).
"""
import copy, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = os.path.join(os.path.dirname(HERE), 'checks')
sys.path.insert(0, CHECKS)
import canon                       # noqa: E402
import migration_acceptance as MA  # noqa: E402

EPS = MA.EPS


class Refuse(Exception):
    """An op refused: nothing was written. Exit code 2."""


# ------------------------------------------------------------------ io
def read(path):
    raw = open(path, 'rb').read()
    if canon.is_canonical(raw):
        return json.loads(raw), 'canon'
    return MA.jstyle(path)          # raises SystemExit when no style reproduces the bytes


def write(path, obj, style):
    if style == 'canon':
        open(path, 'wb').write((canon.dumps(obj) + '\n').encode('utf-8'))
    else:
        MA.jwrite(path, obj, style)


# ------------------------------------------------------------------ tree
class Tree:
    """Root + every unit file + every other file the root includes (chunks)."""

    def __init__(self, scenes, cfg=None):
        self.scenes = os.path.abspath(os.path.expanduser(scenes))
        self.cfg = cfg or MA.load_cfg()
        self.root_path = os.path.join(self.scenes, self.cfg['root'])
        self._cache = {}

    # unit file naming from the config pattern only
    def unit_rel(self, uid):
        return self.cfg['unit_file'].format(nn=re.sub(r'\D', '', uid).zfill(2))

    def unit_path(self, uid):
        return os.path.join(self.scenes, self.unit_rel(uid))

    def unit_files(self):
        d = os.path.join(self.scenes, os.path.dirname(self.cfg['unit_file']))
        pat = os.path.basename(self.cfg['unit_file']).replace('.', r'\.').replace('{nn}', r'\d+')
        return [os.path.join(d, f) for f in sorted(os.listdir(d)) if re.fullmatch(pat, f)]

    def root_text(self):
        return open(self.root_path, encoding='utf-8').read()

    def root(self):
        return json.loads(self.root_text())

    def included_files(self):
        """relative paths the root $includes (any key), in first-seen order."""
        out = []
        def walk(v):
            if isinstance(v, dict):
                inc = v.get('$include')
                for s in ([inc] if isinstance(inc, str) else inc or []):
                    f = s.split('#')[0]
                    if f not in out:
                        out.append(f)
                for x in v.values():
                    walk(x)
            elif isinstance(v, list):
                for x in v:
                    walk(x)
        walk(self.root())
        return out

    def loaded_unit_files(self):
        inc = set(self.included_files())
        return [p for p in self.unit_files() if os.path.relpath(p, self.scenes) in inc]

    def load(self, path):
        if path not in self._cache:
            self._cache[path] = json.load(open(path, encoding='utf-8'))
        return self._cache[path]

    def all_files(self):
        """root + every included file (what the player loads)."""
        return [self.root_path] + [os.path.join(self.scenes, f) for f in self.included_files()
                                  if os.path.exists(os.path.join(self.scenes, f))]

    # find by id, never by index
    def find_beat(self, bid):
        for p in self.loaded_unit_files():
            for b in self.load(p).get('beats', []):
                if b.get('id') == bid:
                    return p
        raise Refuse(f'beat {bid} is in no loaded unit file')

    def find_scene(self, sid):
        for p in self.loaded_unit_files():
            for s in self.load(p).get('scenes', []):
                if s.get('id') == sid:
                    return p
        raise Refuse(f'scene {sid} is in no loaded unit file')

    def unit_of_file(self, path):
        u = self.load(path).get('unit')
        u = u[0] if isinstance(u, list) else u
        return (u or {}).get('id')


def by_id(lst, i):
    for k, x in enumerate(lst):
        if isinstance(x, dict) and x.get('id') == i:
            return k
    raise Refuse(f'id {i} not found')


# ------------------------------------------------------------------ consumers
def _refs(v, ident, path, out, word_prefix):
    if isinstance(v, str):
        if v == ident or v == '@' + ident or v.split('#')[0] == ident or (word_prefix and v.startswith(ident + '.w')):
            out.append((path, v))
    elif isinstance(v, list):
        for i, x in enumerate(v):
            _refs(x, ident, f'{path}[{i}]', out, word_prefix)
    elif isinstance(v, dict):
        for k, x in v.items():
            if k == 'id' and x == ident:
                continue                      # the definition itself, not a consumer
            if k in ('why', 'src', '_readme', 'mention', 'note', 'notes'):
                continue                      # prose, never resolved
            _refs(x, ident, f'{path}/{k}', out, word_prefix)


def consumers(tree, ident, word_prefix=True, files=None):
    """every reference to an id (beat / asset / object / signal / node / scene) across root + all loaded files.
    Returns [(rel_file, json_path, value)]. Prose keys (why/src/_readme/mention/note) are skipped."""
    out = []
    for p in files or tree.all_files():
        hits = []
        _refs(tree.load(p), ident, '', hits, word_prefix)
        out += [(os.path.relpath(p, tree.scenes), jp, v) for jp, v in hits]
    return out


# ------------------------------------------------------------------ root text edit (style-preserving)
_DEC = json.JSONDecoder()


def _ws(t, i):
    while t[i] in ' \t\r\n':
        i += 1
    return i


def value_span(text, path):
    """(start, end) of the JSON value at path (list of keys / int indexes) inside text, without re-serialising."""
    i = _ws(text, 0)
    for step in path:
        if text[i] == '{':
            i = _ws(text, i + 1)
            while True:
                key, i = _DEC.raw_decode(text, i); i = _ws(text, i); assert text[i] == ':'; i = _ws(text, i + 1)
                if key == step:
                    break
                _, i = _DEC.raw_decode(text, i); i = _ws(text, i)
                if text[i] == '}':
                    raise Refuse(f'root text: key {step} not found')
                i = _ws(text, i + 1)
        elif text[i] == '[':
            i = _ws(text, i + 1)
            for _ in range(step):
                _, i = _DEC.raw_decode(text, i); i = _ws(text, i); assert text[i] == ','; i = _ws(text, i + 1)
        else:
            raise Refuse(f'root text: cannot step into {step}')
    _, e = _DEC.raw_decode(text, i)
    return i, e


def insert_after_element(text, list_path, index, new_text):
    """insert new_text as a new list element after element `index` of the list at list_path, copying that element's
    indentation; the rest of the file keeps its bytes."""
    s, e = value_span(text, list_path + [index])
    ls = text.rfind('\n', 0, s) + 1
    indent = text[ls:s]
    body = new_text.replace('\n', '\n' + indent)
    return text[:e] + ',\n' + indent + body + text[e:]


# ------------------------------------------------------------------ resolve + proofs (imported, not copied)
def player(scenes, work):
    cfg = MA.load_cfg()
    os.makedirs(work, exist_ok=True)
    r, err = MA.js_resolve(scenes, cfg, work)
    if r is None:
        raise Refuse('player resolve failed: ' + (err or '')[-300:])
    return r


def node_tracks(layers):
    """yield (layer_key, node_id, track, keys) for every resolved node track in every layer."""
    def walk(L, ns):
        for n in ns or []:
            for tk, keys in (n.get('tracks') or {}).items():
                if isinstance(keys, list):
                    yield MA.lkey(L), n.get('id'), tk, keys, L.get('S', 0)
            yield from walk(L, n.get('children'))
    for L in layers:
        yield from walk(L, L.get('nodes'))


def file_diff(base_scenes, scenes):
    return MA.file_diff(base_scenes, scenes)


def gate(scenes, base_scenes):
    return MA.gate(scenes, MA.load_cfg(), base_scenes)


def timing_proof(base_scenes, scenes, info, work):
    """python twin + player: every leaf same, shifted by d after the edit point, or edit-local. Returns dict."""
    cfg = MA.load_cfg()
    pyb, pya = MA.py_resolve(base_scenes, cfg), MA.py_resolve(scenes, cfg)
    info = dict(info)
    info.setdefault('edited_beats', []); info.setdefault('new', {})
    info['local_clips'] = {c['id'] for c in pya['audio'] if c.get('beat') in info['edited_beats']}
    bb = [{'id': b['id'], 'start': b['start'], 'end': b['end']} for b in pyb['beats']]
    cl = MA.classify(MA.timemap(pyb, False), MA.timemap(pya, False), info, bb)
    jb, ja = player(base_scenes, work), player(scenes, work)
    jbb = [{'id': b['id'], 'start': b['start'], 'end': b['end']} for b in jb['beats']]
    jc = MA.classify(MA.timemap(jb, True), MA.timemap(ja, True), info, jbb)
    scope = tuple('/layers/scene:' + s + '/' for s in info.get('edited_scenes', []))
    def other(c):
        return [o for o in c['other'] if not (scope and o[0].startswith(scope))]
    return {'python': {'same': cl['same'], 'shifted': cl['shifted'], 'other_n': len(other(cl)), 'other': other(cl)[:8],
                       'removed': cl['removed'][:8], 'removed_n': len(cl['removed'])},
            'player': {'same': jc['same'], 'shifted': jc['shifted'], 'other_n': len(other(jc)), 'other': other(jc)[:8],
                       'removed': jc['removed'][:8], 'removed_n': len(jc['removed'])},
            'player_after': ja}


# ------------------------------------------------------------------ transaction (dry-run + post-edit refusals)
class Txn:
    """snapshot files before an op; rollback() restores bytes (dry-run, or a refusal found after the edit)."""

    def __init__(self, paths):
        self.snap = {p: (open(p, 'rb').read() if os.path.exists(p) else None) for p in paths}

    def changed(self):
        out = []
        for p, b in self.snap.items():
            now = open(p, 'rb').read() if os.path.exists(p) else None
            if now != b:
                ol = (b or b'').decode('utf-8').splitlines(); nl = (now or b'').decode('utf-8').splitlines()
                import difflib
                d = [l for l in difflib.unified_diff(ol, nl, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
                out.append((p, sum(1 for l in d if l[0] == '-'), sum(1 for l in d if l[0] == '+'),
                            len(now or b'') - len(b or b'')))
        return out

    def rollback(self):
        for p, b in self.snap.items():
            if b is None:
                if os.path.exists(p):
                    os.remove(p)
            else:
                open(p, 'wb').write(b)


def finish(tree, txn, notes, dry):
    for p, rm, add, db in txn.changed():
        print(f'TOUCH {os.path.relpath(p, tree.scenes)}: -{rm}/+{add} lines, {db:+d} B')
    for n in notes:
        print('NOTE ' + n)
    if dry:
        txn.rollback(); print('DRY-RUN: rolled back')
    return 0


def scene_refs_to(u, scene_id, beats):
    """refs inside one scene's own nodes to any of `beats`: [(json_path, value)]."""
    s = u['scenes'][by_id(u['scenes'], scene_id)]
    out = []
    for b in beats:
        _refs(s.get('visual') or {}, b, f'scenes/{scene_id}/visual', out, True)
    return out


def contiguous_scenes(u):
    """every scene's [first,last] covers a contiguous run of beats[] and every beat sits in exactly the scene it names."""
    ids = [b['id'] for b in u['beats']]
    bad = []
    for s in u['scenes']:
        f, l = s['beats'][0], s['beats'][-1]
        if f not in ids or l not in ids or ids.index(f) > ids.index(l):
            bad.append(f'scene {s["id"]} range {f}-{l} not in order'); continue
        for b in u['beats'][ids.index(f):ids.index(l) + 1]:
            if b.get('scene_id') != s['id']:
                bad.append(f'beat {b["id"]} inside {s["id"]} range but scene_id={b.get("scene_id")}')
    return bad


# ------------------------------------------------------------------ CLI helpers
def report(touched, notes):
    for f, what in touched:
        print(f'TOUCH {f}: {what}')
    for n in notes:
        print('NOTE ' + n)


def main_wrap(fn):
    try:
        rc = fn()
    except Refuse as e:
        print('REFUSE ' + str(e)); rc = 2
    except SystemExit as e:
        if isinstance(e.code, str):
            print('REFUSE ' + e.code); rc = 2
        else:
            rc = e.code or 0
    sys.exit(rc)
