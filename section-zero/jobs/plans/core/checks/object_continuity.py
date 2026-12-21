#!/usr/bin/env python3
"""Object continuity gate (generic, video-agnostic).

Why (Hadi 2026-12-20 20:37, E13): "assets should be continuous even across units, scenes, beats ... identified
at their accepted level, and every beat or unit or smaller component captures what that part does". A colour
change Hadi chose (E3: three size keys light/medium/dark) reverted one beat later because the same object also
existed as pixels inside a pre-rendered picture (the B021 tilt frames). The JSON had no idea those pixels were
the same object, so nothing could notice. This gate makes that class of fault fail before publish.

Model (scene JSON, root "objects"; the player resolves node "object_id" -> asset, see player.js header "Objects"):
  "objects": {"<id>": {"asset": "<asset id>", "states": {...}, "superseded": ["<old asset id>", ...],
                       "baked_into": [{"node": "<node id>", "assets_prefix": "<asset id prefix>",
                                       "baked_from_sha256": "<sha256 of the object asset the bake shows>"}]}}

Rules (each a FAIL):
  O1 a node "object_id" names a declared object (and state); a node never carries both "object_id" and "asset".
  O2 a node draws an object-owned asset (current, state or superseded) directly with "asset" instead of
     "object_id" -> a second definition of the object that will not follow the next change.
  O3 every baked_into entry exists (node in the tree, >=1 asset with the prefix) and its baked_from_sha256 equals
     the sha256 of the object's current asset -> a pre-rendered copy left behind when the object changed.
  O4 (needs the base = current live) a node whose drawn asset changed A -> A' while another node still draws A
     and the pair is not registered as separate objects -> a swap applied at some references only.
Warnings (listed, not failing): pre-rendered picture nodes (views/sequence/atlas) with no object registry entry,
so the inventory of where objects may be baked stays visible.

CLI:
  object_continuity.py check-sha <sha> [--base <sha>]          scan the tree at a commit in the repo mirror
  object_continuity.py check-tree <system_dir> [--base <sha>]  scan a local system/ tree (publish load_tree)
  object_continuity.py history <from_sha> <to_sha>             O4 over every consecutive commit pair (first-parent)
  object_continuity.py --selftest                              planted tests (synthetic + this repo's E3/E13 case)
Exit 0 PASS, 2 FAIL.
"""
import json, os, re, subprocess, sys, copy

MIRROR = os.path.expanduser("~/workspace/section-zero/repo")
SYS = "section-zero/muse-polish/system/"
ROOT = "section-zero-b001-035.final.json"
INC = "$include"
PICTURE_TYPES = {"views", "sequence", "atlas"}


# ---------- loading: same include semantics as player.js resolveIncludes ----------
def _ptr(doc, ptr, ref):
    v = doc
    for p in ptr.split("/")[1:] if ptr else []:
        k = p.replace("~1", "/").replace("~0", "~")
        if not isinstance(v, (dict, list)):
            raise ValueError(f"include {ref}: no {k!r}")
        v = v[int(k)] if isinstance(v, list) else v[k]
    return copy.deepcopy(v)


def resolve(root_rel, read):
    """read(rel_path_under_scenes) -> parsed JSON. Returns the resolved scene (includes expanded)."""
    files = {}
    base_dir = os.path.dirname(root_rel)

    def at(ref):
        f, _, ptr = str(ref).partition("#")
        rel = os.path.normpath(os.path.join(base_dir, f))
        if rel not in files:
            files[rel] = read(rel)
        return _ptr(files[rel], ptr, ref)

    def expand(v):
        if isinstance(v, list):
            out = []
            for e in v:
                if isinstance(e, dict) and INC in e and len(e) == 1:
                    g = at(e[INC])
                    if not isinstance(g, list):
                        raise ValueError(f"include {e[INC]} in an array must point at an array")
                    out.extend(expand(g))
                else:
                    out.append(expand(e))
            return out
        if isinstance(v, dict):
            out = {k: expand(x) for k, x in v.items() if k != INC}
            if INC in v:
                for r in (v[INC] if isinstance(v[INC], list) else [v[INC]]):
                    g = expand(at(r))
                    for k, x in g.items():
                        if k in out:
                            raise ValueError(f"include {r}: {k!r} defined twice")
                        out[k] = x
            return out
        return v

    return expand(read(root_rel))


def walk_nodes(spec):
    """Yield every dict that looks like a drawable node (has id, type or asset/object_id), skipping registries."""
    stack = [v for k, v in spec.items() if k not in ("assets", "objects")]
    while stack:
        v = stack.pop()
        if isinstance(v, list):
            stack.extend(v)
        elif isinstance(v, dict):
            if "asset" in v or "object_id" in v or "type" in v:
                yield v
            stack.extend(x for k, x in v.items() if k not in ("assets", "objects"))


def drawn_asset(n, objs):
    if isinstance(n.get("object_id"), str):
        o = objs.get(n["object_id"]) or {}
        st = n.get("object_state")
        return (o.get("states") or {}).get(st) if st else o.get("asset")
    a = n.get("asset")
    return a if isinstance(a, str) else None


# ---------- the check ----------
def check(spec, base=None):
    errs, warns = [], []
    objs = {k: v for k, v in (spec.get("objects") or {}).items() if isinstance(v, dict)}
    assets = spec.get("assets") or {}
    sha = lambda aid: (assets.get(aid) or {}).get("sha256")
    owned = {}
    for oid, o in objs.items():
        for a in [o.get("asset")] + list((o.get("states") or {}).values()) + list(o.get("superseded") or []):
            if isinstance(a, str):
                owned.setdefault(a, set()).add(oid)
    nodes = list(walk_nodes(spec))
    ids = {n.get("id") for n in nodes if isinstance(n.get("id"), str)}
    # O1
    for n in nodes:
        if "object_id" in n:
            o = objs.get(n["object_id"])
            if o is None:
                errs.append(f"O1 node {n.get('id')}: object_id {n['object_id']!r} not declared in root objects")
            elif "asset" in n:
                errs.append(f"O1 node {n.get('id')}: has both object_id and asset (one owner)")
            elif n.get("object_state") and n["object_state"] not in (o.get("states") or {}):
                errs.append(f"O1 node {n.get('id')}: object {n['object_id']} has no state {n['object_state']!r}")
    for oid, o in objs.items():
        if not isinstance(o.get("asset"), str) or o["asset"] not in assets:
            errs.append(f"O1 object {oid}: asset {o.get('asset')!r} not in assets")
    # O2
    for n in nodes:
        a = n.get("asset")
        if isinstance(a, str) and a in owned and "object_id" not in n:
            errs.append(f"O2 node {n.get('id')}: draws {a!r} directly, but it belongs to object(s) "
                        f"{sorted(owned[a])} -> use object_id (a second copy will not follow the next change)")
    # O3
    for oid, o in objs.items():
        cur = sha(o.get("asset"))
        for b in o.get("baked_into") or []:
            node, pre, bs = b.get("node"), b.get("assets_prefix", ""), b.get("baked_from_sha256")
            if node not in ids:
                errs.append(f"O3 object {oid}: baked_into node {node!r} not in the tree")
            if pre and not any(k.startswith(pre) for k in assets):
                errs.append(f"O3 object {oid}: baked_into assets_prefix {pre!r} matches no asset")
            if bs != cur:
                errs.append(f"O3 object {oid}: pre-rendered copy in {node} ({pre}*) shows sha {str(bs)[:12]} but the "
                            f"object is now {o.get('asset')} sha {str(cur)[:12]} -> stale bake, re-render/recolour it")
    # O4
    if base is not None:
        errs += swap_errors(base, spec)
    # inventory warnings
    baked_nodes = {b.get("node") for o in objs.values() for b in (o.get("baked_into") or [])}
    pics = sorted({n.get("id") for n in nodes if n.get("type") in PICTURE_TYPES and n.get("id")} - baked_nodes)
    if pics:
        warns.append(f"W1 {len(pics)} pre-rendered picture nodes carry no object registry entry (inventory): "
                     + ", ".join(pics[:40]) + (" ..." if len(pics) > 40 else ""))
    return errs, warns


def _drawn(spec):
    objs = {k: v for k, v in (spec.get("objects") or {}).items() if isinstance(v, dict)}
    m = {}
    for n in walk_nodes(spec):
        i, a = n.get("id"), drawn_asset(n, objs)
        if isinstance(i, str) and a:
            m.setdefault(i, []).append((a, "object_id" in n))
    return m


def swap_errors(base, new):
    b, n = _drawn(base), _drawn(new)
    still = {}
    for i, lst in n.items():
        for a, reg in lst:
            still.setdefault(a, []).append((i, reg))
    errs = []
    for i, lst in n.items():
        if i not in b or len(lst) != 1 or len(b[i]) != 1:
            continue
        old, new_a, reg = b[i][0][0], lst[0][0], lst[0][1]
        if old == new_a:
            continue
        others = [j for j, r in still.get(old, []) if j != i and not (r and reg)]
        if others:
            errs.append(f"O4 node {i}: asset swapped {old} -> {new_a}, but {len(others)} other node(s) still draw "
                        f"{old} ({', '.join(sorted(others)[:6])}) and they are not registered as separate objects")
    return errs


# ---------- readers ----------
def reader_sha(sha):
    def read(rel):
        r = subprocess.run(["git", "-C", MIRROR, "show", f"{sha}:{SYS}scenes/{rel}"], capture_output=True)
        if r.returncode:
            raise FileNotFoundError(f"{sha[:11]}:{rel}")
        return json.loads(r.stdout)
    return read


def reader_tree(system_dir, fallback_sha=None):
    fb = reader_sha(fallback_sha) if fallback_sha else None
    def read(rel):
        p = os.path.join(system_dir, "scenes", rel)
        if os.path.isfile(p):
            return json.load(open(p))
        if fb:
            return fb(rel)
        raise FileNotFoundError(p)
    return read


def report(errs, warns, label):
    for e in errs:
        print("  FAIL " + e)
    for w in warns:
        print("  warn " + w[:600])
    print(("REFUSED" if errs else "PASS") + f" object_continuity {label}: {len(errs)} fail, {len(warns)} warn")
    return 2 if errs else 0


# ---------- planted tests ----------
def _syn():
    return {"assets": {"k": {"sha256": "aa"}, "kL": {"sha256": "bb"}, "kD": {"sha256": "cc"}, "rail1": {"sha256": "r"}},
            "root": {"id": "film", "type": "group", "children": [
                {"id": "key-a", "type": "image", "asset": "k"}, {"id": "key-b", "type": "image", "asset": "k"},
                {"id": "rail", "type": "views", "views": [["rail1", 0, 0, 1, 1]]}]}}


def selftest(real=True):
    ok = True
    def expect(name, cond):
        nonlocal ok
        ok &= bool(cond); print(("  ok   " if cond else "  BAD  ") + name)
    # S1 partial swap without registry (E3 shape): fail
    base = _syn(); new = copy.deepcopy(base); new["root"]["children"][0]["asset"] = "kL"
    e, _ = check(new, base); expect("S1 swap at one ref while another keeps the old file -> O4 FAIL", any(x.startswith("O4") for x in e))
    # S2 registered objects, both via object_id, bake fresh: pass
    reg = copy.deepcopy(new); reg["objects"] = {
        "oa": {"asset": "kL", "superseded": ["k"], "baked_into": [{"node": "rail", "assets_prefix": "rail", "baked_from_sha256": "bb"}]},
        "ob": {"asset": "k", "baked_into": [{"node": "rail", "assets_prefix": "rail", "baked_from_sha256": "aa"}]}}
    reg["root"]["children"][0] = {"id": "key-a", "type": "image", "object_id": "oa"}
    reg["root"]["children"][1] = {"id": "key-b", "type": "image", "object_id": "ob"}
    e, _ = check(reg, base); expect("S2 registered objects + fresh bake -> PASS", not e)
    # S3 stale bake (object changed after the picture was rendered): fail
    st = copy.deepcopy(reg); st["objects"]["oa"]["baked_into"][0]["baked_from_sha256"] = "aa"
    e, _ = check(st); expect("S3 stale bake -> O3 FAIL", any(x.startswith("O3") for x in e))
    # S4 leftover direct copy of an object-owned asset: fail
    lo = copy.deepcopy(reg); lo["root"]["children"].append({"id": "old-copy", "type": "image", "asset": "kL"})
    e, _ = check(lo); expect("S4 leftover direct copy -> O2 FAIL", any(x.startswith("O2") for x in e))
    # S5 undeclared object / both keys: fail
    bad = copy.deepcopy(reg); bad["root"]["children"].append({"id": "z", "type": "image", "object_id": "nope"})
    bad["root"]["children"].append({"id": "y", "type": "image", "object_id": "oa", "asset": "kL"})
    e, _ = check(bad); expect("S5 undeclared object / both object_id+asset -> O1 FAIL", sum(x.startswith("O1") for x in e) >= 2)
    if real and os.path.isdir(MIRROR):
        # R1: the exact E3 publish (efb5ab5 -> fa37224): canoe/galleon swapped while yacht kept the old teal file
        try:
            b = resolve(ROOT, reader_sha("efb5ab5a6dd")); n = resolve(ROOT, reader_sha("fa3722452b8"))
            e = swap_errors(b, n)
            expect("R1 real E3 publish efb5ab5->fa37224 -> O4 FAIL on recap-green-canoe/galleon",
                   any("recap-green-canoe" in x for x in e) and any("recap-green-galleon" in x for x in e))
        except FileNotFoundError as x:
            print("  skip R1 (mirror lacks commit):", x)
        # R2: the exact B020/B021 discontinuity: live 67963f4 (keys recoloured, tilt frames not), registry as
        #     the bake truly was (all three keys baked from the original teal) -> O3 FAIL for canoe and galleon only
        try:
            n = resolve(ROOT, reader_sha("67963f471ad"))
            n["objects"] = {
                "u02-size-key-canoe": {"asset": "recap-key-green-light", "superseded": ["recap-key-green"], "baked_into": [
                    {"node": "two-size-rail", "assets_prefix": "cer-b21-size-rail", "baked_from_sha256": n["assets"]["recap-key-green"]["sha256"]}]},
                "u02-size-key-yacht": {"asset": "recap-key-green", "baked_into": [
                    {"node": "two-size-rail", "assets_prefix": "cer-b21-size-rail", "baked_from_sha256": n["assets"]["recap-key-green"]["sha256"]}]},
                "u02-size-key-galleon": {"asset": "recap-key-green-dark", "superseded": ["recap-key-green"], "baked_into": [
                    {"node": "two-size-rail", "assets_prefix": "cer-b21-size-rail", "baked_from_sha256": n["assets"]["recap-key-green"]["sha256"]}]}}
            e, _ = check(n)
            o3 = [x for x in e if x.startswith("O3")]
            expect("R2 real B020/B021 key-colour discontinuity (67963f4) -> O3 FAIL canoe+galleon, not yacht",
                   any("canoe" in x for x in o3) and any("galleon" in x for x in o3) and not any("yacht" in x for x in o3))
            expect("R2b same tree: nodes still draw recap-key-green* directly -> O2 FAIL", any(x.startswith("O2") for x in e))
        except FileNotFoundError as x:
            print("  skip R2 (mirror lacks commit):", x)
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def history(a, b):
    revs = subprocess.run(["git", "-C", MIRROR, "rev-list", "--first-parent", "--reverse", f"{a}..{b}"],
                          capture_output=True, text=True).stdout.split()
    prev, prev_spec, found = a, resolve(ROOT, reader_sha(a)), 0
    for r in revs:
        try:
            spec = resolve(ROOT, reader_sha(r))
        except Exception as x:
            print(f"  {r[:11]} unreadable ({x})"); continue
        for e in swap_errors(prev_spec, spec):
            found += 1; print(f"  {prev[:11]}->{r[:11]} {e}")
        prev, prev_spec = r, spec
    print(f"history {a[:11]}..{b[:11]}: {len(revs)} commits, {found} partial swaps")
    return 2 if found else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        sys.exit(selftest())
    base = None
    if "--base" in a:
        i = a.index("--base"); base = a[i + 1]; a = a[:i] + a[i + 2:]
    if len(a) == 2 and a[0] == "check-sha":
        spec = resolve(ROOT, reader_sha(a[1]))
        e, w = check(spec, resolve(ROOT, reader_sha(base)) if base else None)
        sys.exit(report(e, w, a[1][:11]))
    if len(a) == 2 and a[0] == "check-tree":
        spec = resolve(ROOT, reader_tree(a[1], base))
        e, w = check(spec, resolve(ROOT, reader_sha(base)) if base else None)
        sys.exit(report(e, w, a[1]))
    if len(a) == 3 and a[0] == "history":
        sys.exit(history(a[1], a[2]))
    print(__doc__); sys.exit(2)
