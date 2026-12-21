#!/usr/bin/env python3
"""Shared helpers for the content edit-ops (swap_asset, add_asset, add_object, add_object_state, retime_to_word,
camera_key). Video-agnostic: every path comes from the per-video structure config (plans/context/structure.json:
root, unit_file) or from --tree; every id is an argument.

Writing rule (Ravi ruling 2026-12-21 00:31 + house style): a file already in canon.py form is rewritten with
canon.dumps; a file whose bytes one json.dumps style reproduces is rewritten in that style (jstyle/jwrite, as
migration_acceptance.py); any other file (e.g. the root) is patched SURGICALLY at the exact value span and the result
is re-parsed and compared to the intended object, so no other byte moves. Nothing is written with --dry-run.
"""
import difflib, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.abspath(os.path.join(HERE, '..', '..'))
CHECKS = os.path.join(PLANS, 'core', 'checks')
sys.path.insert(0, CHECKS)
import canon  # noqa: E402

INC = '$include'


class Refuse(SystemExit):
    """Refusal: message printed, exit code 2 (3 = BLOCKED by a named row)."""
    def __init__(self, msg, code=2):
        print(('BLOCKED ' if code == 3 else 'REFUSED ') + msg, file=sys.stderr)
        super().__init__(code)


def load_cfg(p=None):
    p = p or os.path.join(PLANS, 'context', 'structure.json')
    c = json.load(open(p))
    return {k: (os.path.expanduser(v) if isinstance(v, str) and v.startswith('~') else v) for k, v in c.items()}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


# ------------------------------------------------------------------ surgical JSON text patching
_ws = re.compile(r'[ \t\n\r]*')
_dec = json.JSONDecoder()


def _skip(t, i):
    return _ws.match(t, i).end()


def _children(t, i):
    """t[i] is '{' or '['. Yield (key|index, value_start, value_end) for each member."""
    o = t[i]; i = _skip(t, i + 1); n = 0
    if t[i] in '}]':
        return
    while True:
        if o == '{':
            k, i = json.decoder.scanstring(t, i + 1); i = _skip(t, i); assert t[i] == ':'; i = _skip(t, i + 1)
        else:
            k = n
        _, e = _dec.raw_decode(t, i)
        yield k, i, e
        n += 1; i = _skip(t, e)
        if t[i] == ',':
            i = _skip(t, i + 1); continue
        assert t[i] in '}]', f'bad json at {i}'
        return


def locate(t, path):
    """(start, end) of the value at path (list of keys/indices) in JSON text t."""
    s = _skip(t, 0); e = _dec.raw_decode(t, s)[1]
    for p in path:
        for k, a, b in _children(t, s):
            if k == p:
                s, e = a, b; break
        else:
            raise KeyError(f'path {path}: no {p!r}')
    return s, e


def _indent_at(t, pos):
    ls = t.rfind('\n', 0, pos) + 1
    return len(t[ls:pos]) - len(t[ls:pos].lstrip(' '))


def _unit(t):
    """indent step of a text: smallest positive leading-space count."""
    m = [len(x) - len(x.lstrip(' ')) for x in t[:20000].split('\n') if x.strip()]
    m = [x for x in m if x > 0]
    return min(m) if m else 1


def ser(v, ind, step, ea=False):
    s = json.dumps(v, indent=step, ensure_ascii=ea)
    return s.replace('\n', '\n' + ' ' * ind)


def patch_value(t, path, new):
    a, b = locate(t, path)
    return t[:a] + ser(new, _indent_at(t, a), _unit(t)) + t[b:]


def insert_key(t, path, key, value, first=False):
    """add key: value to the object at path (last member by default)."""
    s, e = locate(t, path); assert t[s] == '{'
    step = _unit(t); mem = list(_children(t, s))
    if not mem:
        ind = _indent_at(t, s)
        return t[:s] + '{\n' + ' ' * (ind + step) + json.dumps(key) + ': ' + ser(value, ind + step, step) + '\n' + ' ' * ind + '}' + t[e:]
    if first:
        k0, a0, _ = mem[0]
        ka = t.rfind(json.dumps(k0, ensure_ascii=False) if isinstance(k0, str) else '', s, a0)
        ind = _indent_at(t, ka)
        txt = json.dumps(key, ensure_ascii=False) + ': ' + ser(value, ind, step) + ',\n' + ' ' * ind
        return t[:ka] + txt + t[ka:]
    _, _, bl = mem[-1]
    k0, a0, _ = mem[-1]
    ind = _indent_at(t, t.rfind('"', s, a0 - 1) if False else a0)
    # indentation of the last member's key line
    ls = t.rfind('\n', 0, a0) + 1; ind = len(t[ls:]) - len(t[ls:].lstrip(' '))
    return t[:bl] + ',\n' + ' ' * ind + json.dumps(key, ensure_ascii=False) + ': ' + ser(value, ind, step) + t[bl:]


# ------------------------------------------------------------------ tree
class Tree:
    """A scenes dir. Loads JSON files lazily, tracks edits, writes each touched file once in its own style."""

    def __init__(self, scenes, cfg=None):
        self.scenes = os.path.abspath(os.path.expanduser(scenes))
        self.cfg = cfg or load_cfg()
        self.root = self.cfg['root']
        self.docs, self.orig, self.new_files, self.copies = {}, {}, set(), []
        if not os.path.isfile(self.p(self.root)):
            raise Refuse(f'{self.scenes}: no root {self.root}')

    def p(self, rel):
        return os.path.join(self.scenes, rel)

    def doc(self, rel):
        if rel not in self.docs:
            raw = open(self.p(rel), encoding='utf-8').read()
            self.orig[rel] = raw; self.docs[rel] = json.loads(raw)
        return self.docs[rel]

    # -- include graph (same semantics as player.js resolveIncludes: paths relative to the ROOT file)
    def loaded_files(self):
        seen, order, todo = set(), [], [self.root]
        while todo:
            f = todo.pop(0)
            if f in seen or not os.path.isfile(self.p(f)):
                continue
            seen.add(f); order.append(f)
            def refs(v):
                if isinstance(v, dict):
                    if INC in v:
                        for r in (v[INC] if isinstance(v[INC], list) else [v[INC]]):
                            todo.append(os.path.normpath(str(r).partition('#')[0]))
                    for x in v.values(): refs(x)
                elif isinstance(v, list):
                    for x in v: refs(x)
            refs(self.doc(f))
        return order

    def unit_files(self):
        out = {}
        for f in self.loaded_files():
            d = self.doc(f)
            if isinstance(d, dict) and isinstance(d.get('unit'), list) and d['unit'] and isinstance(d['unit'][0], dict):
                out[d['unit'][0].get('id')] = f
        return out

    def find_beat(self, bid):
        for uid, f in self.unit_files().items():
            for i, b in enumerate(self.doc(f).get('beats', [])):
                if b.get('id') == bid:
                    return f, i, uid
        raise Refuse(f'beat {bid} is in no unit file (ops edit only unit files: {sorted(self.unit_files().values())})')

    def unit_of_file(self, f):
        for uid, uf in self.unit_files().items():
            if uf == f:
                return uid
        return 'film' if f == self.root else None

    # -- assets
    def asset_owner(self, aid):
        hits = []
        for f in self.loaded_files():
            d = self.doc(f)
            a = d.get('assets') if isinstance(d, dict) else None
            if isinstance(a, dict) and aid in a and aid != INC:
                hits.append(f)
        if not hits:
            raise Refuse(f'asset {aid}: not registered in any loaded file')
        if len(hits) > 1:
            raise Refuse(f'asset {aid}: registered in {hits} (one owner rule broken; fix that first)')
        return hits[0]

    def consumers(self, aid):
        """every reference to asset id aid outside the asset registries: (file, json path)."""
        out = []
        for f in self.loaded_files():
            def walk(v, path):
                if isinstance(v, dict):
                    for k, x in v.items():
                        if (k == 'assets' and len(path) == 0) or k == 'id':
                            continue   # the registry itself; a node id that happens to equal an asset id
                        walk(x, path + [k])
                elif isinstance(v, list):
                    for i, x in enumerate(v): walk(x, path + [i])
                elif v == aid:
                    out.append((f, path))
            walk(self.doc(f), [])
        return out

    # -- objects
    def objects_dir(self):
        return self.cfg.get('objects_dir', 'objects')

    def object_file(self, oid):
        return os.path.join(self.objects_dir(), oid + '.json')

    def root_objects(self):
        return self.doc(self.root).get('objects') or {}

    def all_objects(self):
        objs = {k: v for k, v in self.root_objects().items() if isinstance(v, dict)}
        od = self.p(self.objects_dir())
        if os.path.isdir(od):
            for fn in sorted(os.listdir(od)):
                if fn.endswith('.json') and fn != '_index.json':
                    objs.update(self.doc(os.path.join(self.objects_dir(), fn)))
        return objs

    def all_assets(self):
        out = {}
        for f in self.loaded_files():
            a = self.doc(f).get('assets') if isinstance(self.doc(f), dict) else None
            if isinstance(a, dict):
                out.update({k: v for k, v in a.items() if k != INC})
        return out

    # -- nodes
    def find_nodes(self, rel, node_id):
        hits = []
        def walk(v, path):
            if isinstance(v, dict):
                if v.get('id') == node_id and ('type' in v or 'time' in v or 'tracks' in v):
                    hits.append((v, path))
                for k, x in v.items():
                    if k not in ('assets', 'objects'): walk(x, path + [k])
            elif isinstance(v, list):
                for i, x in enumerate(v): walk(x, path + [i])
        walk(self.doc(rel), [])
        return hits

    # -- writing
    def new_file(self, rel, obj):
        self.docs[rel] = obj; self.new_files.add(rel)

    def touch(self, rel):
        self.doc(rel)

    def render(self, rel, ops=None):
        """bytes to write for rel. ops: list of ('patch', path, value) / ('insert', path, key, value) for surgical files."""
        obj = self.docs[rel]
        if rel in self.new_files:
            return canon.dumps(obj) + '\n'
        raw = self.orig[rel]
        if canon.is_canonical(raw.encode()):
            return canon.dumps(obj) + '\n'
        for ind in (1, 2, None, 4, 0):
            for ea in (False, True):
                o0 = json.loads(raw); s = json.dumps(o0, indent=ind, ensure_ascii=ea)
                if s == raw or s + '\n' == raw:
                    return json.dumps(obj, indent=ind, ensure_ascii=ea) + ('\n' if s != raw else '')
        if not ops:
            raise Refuse(f'{rel}: no json style reproduces its bytes and no surgical patch was given; refusing to rewrite it')
        t = raw
        for op in ops:
            t = patch_value(t, op[1], op[2]) if op[0] == 'patch' else insert_key(t, op[1], op[2], op[3], first=op[4] if len(op) > 4 else False)
        if json.loads(t) != obj:
            raise Refuse(f'{rel}: surgical patch does not reproduce the intended object; nothing written')
        return t

    def commit(self, edits, dry=False):
        """edits: {rel: [surgical ops] or None}. Prints files + changed lines. Returns {rel: (added, removed)}."""
        rep = {}
        for rel, ops in edits.items():
            new = self.render(rel, ops)
            old = '' if rel in self.new_files else self.orig[rel]
            if old == new:
                continue
            d = [l for l in difflib.unified_diff(old.split('\n'), new.split('\n'), lineterm='', n=0)]
            hunks = [l for l in d if l.startswith('@@')]
            add = sum(1 for l in d if l.startswith('+') and not l.startswith('+++'))
            rem = sum(1 for l in d if l.startswith('-') and not l.startswith('---'))
            rep[rel] = (add, rem)
            print(f"{'DRY ' if dry else ''}{'NEW ' if rel in self.new_files else 'EDIT'} {rel}: +{add} -{rem} lines  "
                  + ' '.join(h.split('@@')[1].strip() for h in hunks[:6]) + (' ...' if len(hunks) > 6 else ''))
            if not dry:
                os.makedirs(os.path.dirname(self.p(rel)), exist_ok=True)
                with open(self.p(rel), 'w', encoding='utf-8') as f:
                    f.write(new)
        for src, dst in self.copies:
            print(f"{'DRY ' if dry else ''}COPY {src} -> {os.path.relpath(dst, self.scenes)}")
            if not dry:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                import shutil; shutil.copyfile(src, dst)
        return rep

    def regen_index(self, dry=False):
        import importlib.util
        spec = importlib.util.spec_from_file_location('objects_index', os.path.join(CHECKS, 'objects_index.py'))
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        rel = os.path.join(self.objects_dir(), '_index.json')
        if dry:
            print(f'DRY INDEX {rel} (objects_index.py would regenerate it)')
            return
        b = m.build(self.scenes, self.objects_dir())
        old = open(self.p(rel), 'rb').read() if os.path.isfile(self.p(rel)) else b''
        if b != old:
            open(self.p(rel), 'wb').write(b); print(f'INDEX {rel}: regenerated by objects_index.py')


def is_film_seconds(v):
    """a bare number (or [cue, off]) used as a time = a stored film-clock literal."""
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def is_beat_pointer(v):
    return isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0].startswith('@') and \
        (isinstance(v[1], (int, float)) or v[1] == 'beat_end')


def common_args(ap):
    ap.add_argument('--tree', required=True, help='scenes dir to edit in place (a copy or a checkout)')
    ap.add_argument('--config', help='per-video structure config (default plans/context/structure.json)')
    ap.add_argument('--dry-run', action='store_true')
    return ap
