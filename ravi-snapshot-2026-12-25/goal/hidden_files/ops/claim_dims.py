"""Dimensions-manifest gate for class build claims (SYS-CLAIM-GATE-ENUM-SOURCE).

Source spec: CLAIMPROOF-QUALITY-U3.md round 3, ONLY the parts kept by the
17:07 rescope of SYS-CLAIMPROOF-QUALITY-U3-3:
  G1  AST field scan of the files under test (+ parameters of the kit
      functions they call); every field needs valid/missing/malformed cases;
      each named survivor cites a file:line whose text contains the field.
  G2  edited-line prefix grep: every file in the scope roots that carries an
      edited line's prefix is a point needing a joint case.
  G3  live register value census for every register field read (small
      vocabularies only), census files for process/footage inputs;
      G3b pinned values cite file:line inside a file named in
      claim_proof.reference and the line contains the value.
  G4  every pair of record parameters one function reads together needs
      agree/disagree/missing_a/missing_b.
  G5  code that writes persistent output needs fresh/unchanged/changed:<input>
      reruns; .blend/media/bpy inputs need a dependency census.
NOT built (rescope): the G2 same-record-source scope rule and G2b.

The builder never chooses the dimensions: the gate derives the required item
ids itself and refuses the claim, naming each uncovered item. Every case id
the manifest names must occur as a literal in one of its test files, so a
manifest cannot point at cases that do not exist. not_applicable ids must
equal a derived id exactly (the reason is prose, judged by review).

Manifest (JSON, path in claim_proof.dimensions; '~' or absolute, relative =
relative to $HOME):
  files_under_test: [path]            required, each must exist
  functions_under_test: ["path::fn"]  optional narrowing (+ same-file callees)
  tests: [path]                       required, each must exist
  characteristics: [{id, cases:{partition:[case ids]}}]
  edits: [{file, prefix}]             G2 (prefix must occur in that file)
  points: {prefix: [files]}           G2, must equal the grep hit set
  census: [{kind: process|media, output: path}]          G3
  dependency_census: path  (JSON with libraries, files, scripts lists)  G5
  pins: [{value, cite:"path:line"}]   G3b
  survivors: [{label, field, consumer:"path:line"}]       G1
  not_applicable: [{id, reason}]
"""
import ast
import json
import math
import os
import re
from datetime import datetime, timezone

HOME = os.path.expanduser("~")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(HOME, "workspace/projects/section-zero-blender")
KIT_DIR = os.path.join(PROJECT, "kit")
SKILLS_DIR = os.path.join(HOME, "workspace/custom-skills")

# Jobs whose started_at is before this moment launched under the old gate
# and are listed by name (manifest_needed) instead of refused retroactively.
CUTOVER = "2026-12-25T17:45:00-05:00"

VOCAB_MAX = 30          # G3: fields with more distinct live values are free text
G1_PARTS = ("valid", "missing", "malformed")
G4_PARTS = ("agree", "disagree", "missing_a", "missing_b")
MEDIA_EXT = (".blend", ".wav", ".mp4", ".mov", ".exr", ".flac", ".mp3")
WRITE_FUNCS = {"dump", "write_text", "write_bytes", "replace", "rename",
               "copy", "copy2", "copyfile", "move", "save_as_mainfile",
               "savez", "to_csv"}
SCAN_EXT = (".py", ".md", ".json", ".sh", ".txt", ".yaml")
SKIP_DIRS = {"scratch", "runs", "snapshots", "voice", "archive", "__pycache__",
             "backup_src", "assets", ".git", "dump", "render-gen"}
SKIP_FILES = {"jobs.json"}
MAX_PROBLEMS = 25
MANIFEST_KEYS = {"files_under_test", "functions_under_test", "tests",
                 "characteristics", "edits", "points", "census",
                 "dependency_census", "pins", "survivors", "not_applicable"}
ENTRY_KEYS = {"characteristics": {"id", "cases", "note"},
              "edits": {"file", "prefix"},
              "census": {"kind", "output", "command"},
              "pins": {"value", "cite"},
              "survivors": {"label", "field", "consumer"},
              "not_applicable": {"id", "reason"}}
# G2 auto-derivation: a capitalised label at line start in a non-Python
# file under test ("RENDER POLICY:", "- DRAFT STEP:") is an edited-line
# prefix whether or not the manifest declares it.
LABEL_RE = re.compile(r"^\s*(?:[-*]\s+)?([A-Z][A-Z0-9 _-]{2,}[A-Z0-9]:)"
                      r"|(?<![A-Za-z0-9])([A-Z][A-Z0-9_-]+(?: [A-Z][A-Z0-9_-]+)+:)", re.M)

_ast_cache = {}
_text_cache = {}


def _path(p):
    if not isinstance(p, str) or not p.strip():
        return None
    p = os.path.expanduser(p.strip())
    if not os.path.isabs(p):
        p = os.path.join(HOME, p)
    return os.path.normpath(p)


def _text(p):
    try:
        st = os.stat(p)
    except OSError:
        return None
    k = (p, st.st_mtime_ns, st.st_size)
    if k not in _text_cache:
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                _text_cache[k] = fh.read()
        except OSError:
            return None
    return _text_cache[k]


def _tree(p):
    t = _text(p)
    if t is None:
        return None
    k = (p, hash(t))
    if k not in _ast_cache:
        try:
            _ast_cache[k] = ast.parse(t)
        except SyntaxError:
            _ast_cache[k] = False
    return _ast_cache[k]


def parse_ts(v):
    """Epoch seconds for tz ISO text or finite epoch number; None otherwise."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        try:
            f = float(v)
        except OverflowError:
            return None
        return f if math.isfinite(f) and 0 < f < 1e11 else None
    if isinstance(v, str):
        try:
            d = datetime.fromisoformat(v.strip())
        except ValueError:
            return None
        if d.tzinfo is None:
            return None
        return d.timestamp()
    return None


CUTOVER_TS = parse_ts(CUTOVER)


def grandfathered(j):
    """True when the job launched before CUTOVER (old gate applies)."""
    t = parse_ts(j.get("started_at")) if isinstance(j, dict) else None
    return t is not None and t < CUTOVER_TS


# ---------------------------------------------------------------- AST scan
def _funcs(tree):
    out = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.setdefault(n.name, n)
    return out


def _scope_nodes(path, tree, wanted):
    """Nodes to scan: whole module, or wanted functions + same-file callees."""
    if not wanted:
        return [tree]
    fns = _funcs(tree)
    todo, seen = list(wanted), set()
    while todo:
        name = todo.pop()
        if name in seen or name not in fns:
            continue
        seen.add(name)
        for c in ast.walk(fns[name]):
            if isinstance(c, ast.Call) and isinstance(c.func, ast.Name):
                todo.append(c.func.id)
    return [fns[n] for n in sorted(seen)]


def _str_key(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, str):
        return n.value
    return None


def _environ(n):
    return isinstance(n, ast.Attribute) and n.attr == "environ" or \
        isinstance(n, ast.Name) and n.id == "environ"


def read_keys(nodes):
    keys = set()
    for root in nodes:
        for n in ast.walk(root):
            if isinstance(n, ast.Subscript) and not _environ(n.value):
                k = _str_key(n.slice)
                if k is not None and not isinstance(n.value, ast.Dict):
                    keys.add(k)
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
                    and n.func.attr == "get" and n.args \
                    and not _environ(n.func.value):
                k = _str_key(n.args[0])
                if k is not None:
                    keys.add(k)
    return keys


def _kit_imports(tree):
    """name -> (kit file, function or None for module alias)."""
    m = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module:
            mod = n.module.split(".")[-1]
            f = os.path.join(KIT_DIR, mod + ".py")
            if os.path.isfile(f):
                for a in n.names:
                    m[a.asname or a.name] = (f, a.name)
        elif isinstance(n, ast.Import):
            for a in n.names:
                mod = a.name.split(".")[-1]
                f = os.path.join(KIT_DIR, mod + ".py")
                if os.path.isfile(f):
                    m[a.asname or mod] = (f, None)
    return m


def kit_params(tree, nodes):
    out = set()
    imp = _kit_imports(tree)
    for root in nodes:
        for n in ast.walk(root):
            if not isinstance(n, ast.Call):
                continue
            target = None
            if isinstance(n.func, ast.Name) and n.func.id in imp \
                    and imp[n.func.id][1]:
                target = imp[n.func.id]
            elif isinstance(n.func, ast.Attribute) \
                    and isinstance(n.func.value, ast.Name) \
                    and n.func.value.id in imp and imp[n.func.value.id][1] is None:
                target = (imp[n.func.value.id][0], n.func.attr)
            if not target:
                continue
            kt = _tree(target[0])
            fn = _funcs(kt).get(target[1]) if kt else None
            if fn is None:
                continue
            a = fn.args
            for arg in a.posonlyargs + a.args + a.kwonlyargs:
                if arg.arg not in ("self", "cls"):
                    out.add(f"{target[1]}.{arg.arg}")
    return out


def _record_params(fn):
    params = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
    used = set()
    for n in ast.walk(fn):
        base = None
        if isinstance(n, ast.Subscript) and _str_key(n.slice) is not None:
            base = n.value
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
                and n.func.attr == "get" and n.args and _str_key(n.args[0]) is not None:
            base = n.func.value
        if isinstance(base, ast.Name) and base.id in params:
            used.add(base.id)
    return sorted(used)


def pairs(nodes, rel):
    out = set()
    for root in nodes:
        fns = [root] if isinstance(root, (ast.FunctionDef, ast.AsyncFunctionDef)) \
            else [n for n in ast.walk(root)
                  if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for fn in fns:
            rp = _record_params(fn)
            for i in range(len(rp)):
                for k in range(i + 1, len(rp)):
                    out.add(f"pair:{rel}::{fn.name}:{rp[i]}+{rp[k]}")
    return out


def writes_and_inputs(nodes):
    writes, inputs, media, bpy_used, proc = False, set(), False, False, False
    for root in nodes:
        for n in ast.walk(root):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                s = n.value.lower()
                if s.endswith(MEDIA_EXT):
                    media = True
                if "/proc" in s or s.strip() in ("ps", "pgrep"):
                    proc = True
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in n.names] + [getattr(n, "module", "") or ""]
                if any(x.split(".")[0] == "bpy" for x in names):
                    bpy_used = True
            if isinstance(n, ast.Name) and n.id == "bpy":
                bpy_used = True
            if isinstance(n, ast.Assign) and any(
                    isinstance(t, ast.Attribute) and t.attr == "filepath"
                    for t in n.targets):
                writes = True   # a render/output path set: frames are written
            if isinstance(n, ast.Call):
                f = n.func
                name = f.attr if isinstance(f, ast.Attribute) else \
                    f.id if isinstance(f, ast.Name) else None
                if name == "open":
                    mode = None
                    if len(n.args) > 1:
                        mode = _str_key(n.args[1])
                    for kw in n.keywords:
                        if kw.arg == "mode":
                            mode = _str_key(kw.value)
                    if mode and any(c in mode for c in "wax"):
                        writes = True
                    elif n.args and _str_key(n.args[0]):
                        inputs.add("file:" + os.path.basename(_str_key(n.args[0])))
                elif name in WRITE_FUNCS:
                    writes = True
                elif name == "render" and any(
                        kw.arg in ("write_still", "animation") for kw in n.keywords):
                    writes = True
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for p in _record_params(n):
                    inputs.add("param:" + p)
    return writes, inputs, (media or bpy_used), proc


# ---------------------------------------------------------------- G2 grep
def _scope_roots(files):
    roots = [HERE, KIT_DIR, SKILLS_DIR]
    for f in files:
        d = os.path.dirname(f)
        if d not in roots:
            roots.append(d)
    return roots


def grep_prefix(prefix, roots):
    hits = set()
    for r in roots:
        if not os.path.isdir(r):
            continue
        for dp, dn, fn in os.walk(r):
            dn[:] = [d for d in dn if d not in SKIP_DIRS and not d.startswith(".")]
            for f in fn:
                if f in SKIP_FILES or not f.endswith(SCAN_EXT):
                    continue
                p = os.path.join(dp, f)
                try:
                    if os.path.getsize(p) > 2_000_000:
                        continue
                except OSError:
                    continue
                t = _text(p)
                if t and prefix in t:
                    hits.add(os.path.normpath(p))
    return hits


# ---------------------------------------------------------------- register
def _id_shape(s):
    return re.sub(r"[0-9]+", "9", re.sub(r"[A-Za-z]+", "A", s))


def live_values(reg, field):
    """Distinct live string values of a register job field (id -> shapes).
    None when the field is free text (more than VOCAB_MAX values)."""
    vals = {}
    for j in (reg or {}).get("jobs", []):
        if not isinstance(j, dict) or field not in j:
            continue
        v = j[field]
        if not isinstance(v, str):
            continue
        key = _id_shape(v) if field == "id" else v
        vals.setdefault(key, v)
    if not vals or len(vals) > VOCAB_MAX:
        return None
    return vals      # key -> one example literal


def _register_fields(reg):
    f = set()
    for j in (reg or {}).get("jobs", []):
        if isinstance(j, dict):
            f.update(j.keys())
    return f


# ---------------------------------------------------------------- derive
def derive(m, reg, problems):
    """Required items {id: partitions tuple} plus side requirements."""
    req = {}
    files = []
    for p in m.get("files_under_test") or []:
        q = _path(p)
        if q is None or not os.path.isfile(q):
            problems.append(f"files_under_test {p!r} does not exist")
            continue
        files.append(q)
    if not files:
        problems.append("files_under_test must list at least one existing file")
    wanted = {}
    for s in m.get("functions_under_test") or []:
        if not isinstance(s, str) or "::" not in s:
            problems.append(f"functions_under_test {s!r} must be 'path::function'")
            continue
        p, fn = s.rsplit("::", 1)
        q = _path(p)
        wanted.setdefault(q, []).append(fn)
        if q not in files:
            problems.append(f"functions_under_test {s!r} names a file not in files_under_test")
    keys, writes, inputs, media, proc = set(), False, set(), False, False
    for f in files:
        rel = os.path.relpath(f, HOME)
        if not f.endswith(".py"):
            continue
        t = _tree(f)
        if not t:
            problems.append(f"{rel} does not parse (gate cannot derive G1)")
            continue
        fns = _funcs(t)
        for fn in wanted.get(f, []):
            if fn not in fns:
                problems.append(f"functions_under_test {rel}::{fn} not defined")
        nodes = _scope_nodes(f, t, wanted.get(f))
        k = read_keys(nodes)
        keys |= k
        for key in k:
            req[f"field:{key}"] = G1_PARTS
        for kp in kit_params(t, nodes):
            req[f"param:{kp}"] = G1_PARTS
        for pid in pairs(nodes, rel):
            req[pid] = G4_PARTS
        w, ins, me, pr = writes_and_inputs(nodes)
        writes |= w
        inputs |= ins
        media |= me
        proc |= pr
    # G3 live register values
    regf = _register_fields(reg)
    for key in sorted(keys & regf):
        vals = live_values(reg, key)
        if vals:
            for shape, lit in vals.items():
                req[f"live:{key}={shape}"] = (("live",), lit)
    if proc:
        req["census:process"] = ("census",)
    if media:
        req["census:media"] = ("census",)
    # G5 lifecycle
    if writes:
        req["lifecycle:fresh"] = ("run",)
        req["lifecycle:unchanged"] = ("run",)
        for i in sorted(inputs):
            req[f"lifecycle:changed:{i}"] = ("run",)
        if media:
            req["dependency_census"] = ("census",)
    # G2 edited-line prefixes
    roots = _scope_roots(files)
    # The claim's own manifest and test files carry the prefix because they
    # test it; they are not enforcement points.
    own = {_path(x) for x in (m.get("tests") or []) if _path(x)}
    if m.get("_manifest_path"):
        own.add(m["_manifest_path"])
    pts = m.get("points") or {}
    if not isinstance(pts, dict):
        problems.append("points must be an object {prefix: [files]}")
        pts = {}
    done_pre = set()
    prefixes = {}
    for f in files:
        if not f.endswith(".py"):
            for g1, g2 in LABEL_RE.findall(_text(f) or ""):
                prefixes.setdefault(g1 or g2, f)
    for e in m.get("edits") or []:
        if isinstance(e, dict) and _path(e.get("file")) not in files:
            problems.append(f"edits file {e.get('file')!r} must be in files_under_test")
    for e in [{"file": f, "prefix": p, "_auto": True} for p, f in sorted(prefixes.items())] \
            + [e for e in (m.get("edits") or [])]:
        if not isinstance(e, dict):
            problems.append(f"edits entry {e!r} must be {{file, prefix}}")
            continue
        ef, pre = _path(e.get("file")), e.get("prefix")
        if not isinstance(pre, str) or len(pre.strip()) < 4:
            problems.append(f"edits prefix {pre!r} too short to grep")
            continue
        t = _text(ef) if ef else None
        if t is None or pre not in t:
            problems.append(f"edits prefix {pre!r} not found in {e.get('file')!r}")
            continue
        if pre in done_pre:
            continue
        done_pre.add(pre)
        hits = grep_prefix(pre, roots) - own
        listed = {_path(x) for x in (pts.get(pre) or [])}
        for h in sorted(hits):
            req[f"point:{pre}@{os.path.relpath(h, HOME)}"] = ("joint",)
        if listed != hits:
            miss = sorted(os.path.relpath(x, HOME) for x in hits - listed)
            extra = sorted(os.path.relpath(x, HOME) for x in listed - hits if x)
            problems.append(f"G2 points for {pre!r} differ from grep: "
                            f"missing {miss} extra {extra}")
    for k in pts:
        if k not in done_pre:
            problems.append(f"points key {k!r} is not a derived or declared edit prefix")
    return req, files


def _case_texts(m, problems):
    texts = []
    for p in m.get("tests") or []:
        q = _path(p)
        t = _text(q) if q else None
        if t is None:
            problems.append(f"tests {p!r} does not exist")
        else:
            texts.append(t)
    if not texts:
        problems.append("tests must list at least one existing test file")
    return "\n".join(texts)


def _cite(c):
    if not isinstance(c, str) or ":" not in c:
        return None, None
    p, ln = c.rsplit(":", 1)
    try:
        n = int(ln)
    except ValueError:
        return None, None
    q = _path(p)
    t = _text(q) if q else None
    if t is None:
        return q, None
    lines = t.splitlines()
    if not 1 <= n <= len(lines):
        return q, None
    return q, lines[n - 1]


def _job_start(j):
    return parse_ts(j.get("started_at")) if isinstance(j, dict) else None


def problems(j, cp, reg=None):
    """Named problems for a class build claim's dimensions manifest."""
    out = []
    mp = _path(cp.get("dimensions"))
    raw = _text(mp) if mp else None
    if raw is None:
        return [f"dimensions manifest {cp.get('dimensions')!r} not found"]
    try:
        m = json.loads(raw)
    except ValueError as e:
        return [f"dimensions manifest is not JSON ({str(e)[:60]})"]
    if not isinstance(m, dict):
        return ["dimensions manifest must be a JSON object"]
    unknown = sorted(set(m) - MANIFEST_KEYS)
    if unknown:
        return [f"dimensions: unknown manifest key(s) {unknown} (known: "
                f"{', '.join(sorted(MANIFEST_KEYS))})"]
    m["_manifest_path"] = mp
    if reg is None:
        try:
            with open(os.path.join(HERE, "jobs.json")) as fh:
                reg = json.load(fh)
        except (OSError, ValueError):
            return ["dimensions gate needs the register (G3) and none could be read"]
    req, files = derive(m, reg, out)
    text = _case_texts(m, out)
    for k, allowed in ENTRY_KEYS.items():
        v = m.get(k)
        if v is not None and not isinstance(v, list):
            out.append(f"{k} must be a list")
            continue
        for e in v or []:
            if isinstance(e, dict) and set(e) - allowed:
                out.append(f"{k} entry has unknown key(s) {sorted(set(e) - allowed)}")
    chars = {}
    for c in m.get("characteristics") or []:
        if isinstance(c, dict) and isinstance(c.get("id"), str):
            if c["id"] in chars:
                out.append(f"characteristic {c['id']!r} listed twice")
            chars[c["id"]] = c.get("cases")
        else:
            out.append(f"characteristic {str(c)[:60]!r} needs an id")
    na = {}
    for e in m.get("not_applicable") or []:
        if not isinstance(e, dict) or not isinstance(e.get("id"), str):
            out.append(f"not_applicable entry {str(e)[:60]!r} needs an id")
            continue
        if e["id"] not in req:
            out.append(f"not_applicable {e['id']!r} is not a gate-derived item")
            continue
        r = e.get("reason")
        if not isinstance(r, str) or len(r.strip()) < 12:
            out.append(f"not_applicable {e['id']!r} needs a reason")
            continue
        na[e["id"]] = r
    for rid in sorted(req):
        if rid in na:
            continue
        spec = req[rid]
        parts, lit = (spec[0], spec[1]) if spec and isinstance(spec[0], tuple) \
            else (spec, None)
        cases = chars.get(rid)
        if rid == "dependency_census":
            dc = _path(m.get("dependency_census"))
            ok = False
            if dc and _text(dc) is not None:
                try:
                    d = json.loads(_text(dc))
                    ok = isinstance(d, dict) and all(
                        isinstance(d.get(k), list) for k in ("libraries", "files", "scripts"))
                except ValueError:
                    ok = False
            if not ok:
                out.append("G5 dependency_census (libraries, files, scripts) missing or malformed")
            continue
        if rid.startswith("census:"):
            kind = rid.split(":", 1)[1]
            ent = [c for c in (m.get("census") or [])
                   if isinstance(c, dict) and c.get("kind") == kind]
            st = _job_start(j)
            good = False
            for c in ent:
                q = _path(c.get("output"))
                try:
                    mt = os.path.getmtime(q) if q else None
                except OSError:
                    mt = None
                if mt and os.path.getsize(q) > 0 and (st is None or mt >= st):
                    good = True
            if not good:
                out.append(f"G3 {rid}: census output missing, empty or older than the job start")
            continue
        if not isinstance(cases, dict):
            out.append(f"uncovered {rid} (needs {'/'.join(parts)})")
            continue
        extra = sorted(set(cases) - set(parts))
        if extra:
            out.append(f"{rid}: unknown partition(s) {extra} (expected {'/'.join(parts)})")
        used = {}
        for p in parts:
            ids = cases.get(p)
            for cid in ids if isinstance(ids, list) else []:
                if isinstance(cid, str) and cid in used and used[cid] != p:
                    out.append(f"{rid}: case {cid!r} claimed for both "
                               f"{used[cid]} and {p} (one case, one partition)")
                if isinstance(cid, str):
                    used.setdefault(cid, p)
            if not isinstance(ids, list) or not ids:
                out.append(f"uncovered {rid} partition {p}")
                continue
            for cid in ids:
                if not isinstance(cid, str) or not cid.strip() or cid not in text:
                    out.append(f"{rid} {p}: case {cid!r} not found in tests")
        if lit is not None and (f'"{lit}"' not in text and f"'{lit}'" not in text):
            out.append(f"G3 {rid}: live value {lit!r} never appears as a literal in tests")
    ref = cp.get("reference") if isinstance(cp.get("reference"), str) else ""
    for pin in m.get("pins") or []:
        if not isinstance(pin, dict):
            out.append(f"pin {str(pin)[:60]!r} must be {{value, cite}}")
            continue
        q, line = _cite(pin.get("cite"))
        if line is None:
            out.append(f"G3b pin cite {pin.get('cite')!r} not a real file:line")
        elif str(pin.get("value")) not in line:
            out.append(f"G3b pin {pin.get('value')!r}: cited line does not contain it")
        elif not (os.path.relpath(q, HOME) in ref or os.path.basename(q) in ref):
            out.append(f"G3b pin cites {os.path.basename(q)} which claim_proof.reference does not name")
    for s in m.get("survivors") or []:
        if not isinstance(s, dict) or not isinstance(s.get("field"), str):
            out.append(f"survivor {str(s)[:60]!r} needs label, field, consumer")
            continue
        q, line = _cite(s.get("consumer"))
        if line is None:
            out.append(f"survivor {s.get('label')!r}: consumer {s.get('consumer')!r} not a real file:line")
        elif s["field"] not in line:
            out.append(f"survivor {s.get('label')!r}: consumer line does not contain {s['field']!r}")
    if len(out) > MAX_PROBLEMS:
        out = out[:MAX_PROBLEMS] + [f"... and {len(out) - MAX_PROBLEMS} more"]
    return ["dimensions: " + p for p in out]


def required_items(manifest, reg):
    """For builders: the gate-derived item ids (to write the manifest)."""
    probs = []
    req, _ = derive(manifest, reg, probs)
    return sorted(req), probs


def manifest_needed(reg, is_class_build):
    """Open class build claims without a manifest, by name (rollout list)."""
    out = []
    for j in (reg or {}).get("jobs", []):
        if not isinstance(j, dict) or j.get("status") not in (
                "scheduled", "running", "code-done", "waiting_blender_admission",
                "held"):
            continue
        cp = j.get("claim_proof")
        if not isinstance(cp, dict) or cp.get("dimensions") is not None:
            continue
        if is_class_build(j):
            out.append((j["id"], j.get("status"),
                        "grandfathered" if grandfathered(j) else "needs manifest before launch"))
    return out


if __name__ == "__main__":
    import sys
    with open(os.path.join(HERE, "jobs.json")) as fh:
        R = json.load(fh)
    if len(sys.argv) > 1:
        with open(_path(sys.argv[1])) as fh:
            ids, pr = required_items(json.load(fh), R)
        print("\n".join(ids))
        for p in pr:
            print("PROBLEM", p)
    else:
        import focus
        for row in manifest_needed(R, focus.is_class_build):
            print(*row)
