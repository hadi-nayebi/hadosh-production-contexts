"""U4-DOF-KEEP fill applier + checker (pure, spec-copy only).

Ops (every op checked against `was`, refuse by name):
  set_value            spec/<file> dotted path: assert == was, set value
  add_key              spec/<file> dotted path must be absent, set value
  replace_difference   intended-differences.json differences[id==match.id]:
                       assert entry == was, replace with value (same position)
"""
import copy, math

DECLARED_PATHS = {
    "camera.json:data.dof",
    "camera.json:dof_settings",
    "intended-differences.json:differences[dof-off->dof-keep]",
}


def _get(doc, path):
    cur = doc
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            raise ValueError(f"missing path {path} at {part!r}")
        cur = cur[part]
    return cur


def _parent(doc, path):
    parts = path.split(".")
    cur = doc
    for part in parts[:-1]:
        if not isinstance(cur, dict) or part not in cur:
            raise ValueError(f"missing path {path} at {part!r}")
        cur = cur[part]
    if not isinstance(cur, dict):
        raise ValueError(f"path {path} parent is not an object")
    return cur, parts[-1]


def apply_fill(spec, fill):
    """spec: {filename: parsed json}; returns new dict, input untouched."""
    if not isinstance(fill, dict) or not isinstance(fill.get("entries"), list) or not fill["entries"]:
        raise ValueError("fill.entries missing or not a non-empty list")
    out = copy.deepcopy(spec)
    for e in fill["entries"]:
        if not isinstance(e, dict):
            raise ValueError(f"fill entry not an object: {e!r}")
        target = e.get("target", "")
        fname = target[len("spec/"):] if isinstance(target, str) and target.startswith("spec/") else None
        if fname not in out:
            raise ValueError(f"fill target {target!r} not in spec copy")
        doc = out[fname]
        op = e.get("op")
        if op == "set_value":
            parent, leaf = _parent(doc, e["path"])
            if leaf not in parent:
                raise ValueError(f"{fname}:{e['path']} absent, set_value refuses")
            if parent[leaf] != e["was"]:
                raise ValueError(f"{fname}:{e['path']} was mismatch: {parent[leaf]!r} != {e['was']!r}")
            parent[leaf] = copy.deepcopy(e["value"])
        elif op == "add_key":
            parent, leaf = _parent(doc, e["path"])
            if leaf in parent:
                raise ValueError(f"{fname}:{e['path']} already present, add_key refuses")
            parent[leaf] = copy.deepcopy(e["value"])
        elif op == "replace_difference":
            diffs = doc.get("differences")
            if not isinstance(diffs, list):
                raise ValueError(f"{fname}:differences missing or not a list")
            mid = (e.get("match") or {}).get("id")
            hits = [i for i, d in enumerate(diffs) if isinstance(d, dict) and d.get("id") == mid]
            if len(hits) != 1:
                raise ValueError(f"{fname}:differences id {mid!r} hits {len(hits)}, need exactly 1")
            i = hits[0]
            if diffs[i] != e["was"]:
                raise ValueError(f"{fname}:differences[{mid}] was mismatch")
            diffs[i] = copy.deepcopy(e["value"])
        else:
            raise ValueError(f"unknown fill op {op!r}")
    return out


def deep_diff(before, after, prefix=""):
    """All leaf/container paths that differ, as 'file:path' strings (caller adds file)."""
    diffs = []
    if type(before) is not type(after) and not (
            isinstance(before, (int, float)) and isinstance(after, (int, float))
            and not isinstance(before, bool) and not isinstance(after, bool)):
        return [prefix or "."]
    if isinstance(before, dict):
        for k in sorted(set(before) | set(after)):
            p = f"{prefix}.{k}" if prefix else k
            if k not in before or k not in after:
                diffs.append(p)
            else:
                diffs += deep_diff(before[k], after[k], p)
    elif isinstance(before, list):
        if len(before) != len(after):
            diffs.append(prefix or ".")
        else:
            for i, (a, b) in enumerate(zip(before, after)):
                # intended-differences entries are judged by id, not index
                if isinstance(a, dict) and isinstance(b, dict) and "id" in a and "id" in b:
                    if a != b:
                        diffs.append(f"{prefix}[{a['id']}->{b['id']}]")
                else:
                    diffs += deep_diff(a, b, f"{prefix}[{i}]")
    elif before != after:
        diffs.append(prefix or ".")
    return diffs


def eval_bezier(keys, frame):
    """Blender BEZIER fcurve value at frame from exact keys (hl/co/hr/ipo).
    Constant extrapolation outside the key span (extend 0 in v3 dump)."""
    if frame <= keys[0]["co"][0]:
        return keys[0]["co"][1]
    if frame >= keys[-1]["co"][0]:
        return keys[-1]["co"][1]
    for a, b in zip(keys, keys[1:]):
        if a["co"][0] <= frame <= b["co"][0]:
            if a.get("ipo") == "CONSTANT":
                return a["co"][1]
            p0, p1, p2, p3 = a["co"], a["hr"], b["hl"], b["co"]
            lo, hi = 0.0, 1.0
            for _ in range(60):
                t = (lo + hi) / 2
                x = ((1-t)**3*p0[0] + 3*(1-t)**2*t*p1[0]
                     + 3*(1-t)*t*t*p2[0] + t**3*p3[0])
                if x < frame:
                    lo = t
                else:
                    hi = t
            t = (lo + hi) / 2
            return ((1-t)**3*p0[1] + 3*(1-t)**2*t*p1[1]
                    + 3*(1-t)*t*t*p2[1] + t**3*p3[1])
    raise ValueError(f"frame {frame} outside keys")


def check_applied(before, after, fill):
    """Problems list; empty = applied spec is exactly the declared DOF change."""
    p = []
    # 1. census: every diff path declared, every declared path actually differs
    diffs = []
    for fname in sorted(set(before) | set(after)):
        if fname not in before or fname not in after:
            diffs.append(f"{fname}:<file>")
        else:
            diffs += [f"{fname}:{d}" for d in deep_diff(before[fname], after[fname])]
    for d in diffs:
        if d not in DECLARED_PATHS:
            p.append(f"unjudged diff {d}")
    for d in sorted(DECLARED_PATHS):
        if d not in diffs:
            p.append(f"declared path did not change {d}")
    # 2. camera values exactly as fill declares
    cam = after.get("camera.json", {})
    if not isinstance(cam, dict):
        return p + ["camera.json not an object"]
    data = cam.get("data") if isinstance(cam.get("data"), dict) else {}
    if data.get("dof") is not True:
        p.append(f"camera.json:data.dof is not true: {data.get('dof')!r}")
    ds = cam.get("dof_settings")
    want_ds = fill["values"]["dof_settings"]
    if ds != want_ds:
        p.append("camera.json:dof_settings != fill values.dof_settings")
    if isinstance(ds, dict):
        if ds.get("focus") != "distance":
            p.append(f"dof_settings.focus is not distance: {ds.get('focus')!r}")
        for name in ("fstop_keys", "focus_keys"):
            ks = ds.get(name)
            if not (isinstance(ks, list) and ks and all(
                    isinstance(k, list) and len(k) == 2
                    and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                            and math.isfinite(x) for x in k) and k[1] > 0
                    for k in ks)):
                p.append(f"dof_settings.{name} malformed: {ks!r}")
    # 3. intended-differences: dof-keep present, dof-off gone
    diffs_list = after.get("intended-differences.json", {}).get("differences", [])
    ids = [d.get("id") for d in diffs_list if isinstance(d, dict)]
    if "dof-off" in ids:
        p.append("intended-differences dof-off still standing")
    if ids.count("dof-keep") != 1:
        p.append(f"intended-differences dof-keep count {ids.count('dof-keep')}, need 1")
    # 4. no dof channels smuggled into anim.json
    for ch in after.get("anim.json", {}).get("channels", []):
        if isinstance(ch, dict) and "dof" in str(ch.get("path", "")):
            p.append(f"anim.json dof channel present: {ch.get('owner')} {ch.get('path')}")
    return p
