#!/usr/bin/env python3
"""asset_reuse_gate.py -- C473 (Hadi 2026-12-19 15:22, r-2537): "if you
already have units assets use them especially for early units, don't remake
assets if you don't have to". Ask A-1466.

An asset build/mint that remakes an asset already pinned in a registry is
refused, unless it is explicitly variant-flagged (A/B variant of the pinned
asset) or declares it is reusing/pinning the existing asset. Deterministic,
video-agnostic: registries and requests are plain JSON.

  asset_reuse_gate.py check <request.json> [--registry F ...]
      request: {"assets": [{"id": ..., "unit": "U1"|"unit-01",
                 "variant_of": <pinned id>, "ab_variant": true,
                 "reuse_existing": true}, ...]}
               or a mint fill naming asset_id / asset_ids /
               assets_to_build / build_assets (strings or objects).
      Default registry: plans/context/assets/registry.json (canonical,
      entries[] with id/unit/asset_path/asset_sha256). Per-unit asset-line
      registries (bare list, id/class REUSED|NEW/sha256) are accepted too.
      Exit 0 = no remake, 1 = refused (each fault named), 2 = usage.
  asset_reuse_gate.py census [--out STATUS.json] <registry.json ...>
      Per-unit reused-vs-new counts from real registry data: per-unit
      registries count their class field; the canonical registry counts
      origin adopted/scene-merge-* as reused, asset-line/new as new.
      Sources are cited with sha256; the two bases are never summed.
  asset_reuse_gate.py --selftest   planted remake/variant/reuse/new cases

Mint wiring: mint_input_gate.errors() rule (i) calls remake_errors() for
every run_kind, so jobs.mint refuses a remake fill before it seals.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.dirname(os.path.dirname(HERE))
DEFAULT_REGISTRY = os.path.join(PLANS, "context", "assets", "registry.json")
BUILD_KEYS = ("asset_id", "asset_ids", "assets_to_build", "build_assets",
              "assets")
REUSED_ORIGINS = ("adopted",)


def _norm_unit(u):
    m = re.search(r"(\d+)", str(u or ""))
    return f"U{int(m.group(1))}" if m else None


def _stem(path):
    base = os.path.basename(str(path or ""))
    return os.path.splitext(base)[0].lower()


def load_registry(path):
    """-> list of {id, unit, path, sha, cls} for pinned entries only."""
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    rows = doc.get("entries") if isinstance(doc, dict) else doc
    if not isinstance(rows, list):
        raise ValueError(f"{path}: no entries[] list")
    out = []
    for e in rows:
        if not isinstance(e, dict) or not e.get("id"):
            continue
        sha = e.get("asset_sha256") or e.get("sha256") or e.get("sha") \
            or e.get("pin_sha256")
        path_v = e.get("asset_path") or e.get("path") or e.get("file") \
            or e.get("pin_file")
        if not sha:  # unpinned = not an existing asset to protect
            continue
        cls = str(e.get("class") or "").upper()
        if cls not in ("REUSED", "NEW"):
            origin = str(e.get("origin") or "")
            cls = "REUSED" if origin in REUSED_ORIGINS \
                or origin.startswith("scene-merge") else "NEW"
        out.append({"id": str(e["id"]), "unit": _norm_unit(e.get("unit")),
                    "path": path_v, "sha": sha, "cls": cls,
                    "status": e.get("status")})
    return out


def _index(entries):
    by_id, by_stem = {}, {}
    for e in entries:
        by_id.setdefault(e["id"].lower(), e)
        # u01-attempt-mark in a per-unit registry == attempt-mark stem of
        # the pinned file; both spellings must hit the same asset.
        bare = re.sub(r"^u\d+-", "", e["id"].lower())
        by_id.setdefault(bare, e)
        if e["path"]:
            by_stem.setdefault(_stem(e["path"]), e)
    return by_id, by_stem


def request_assets(doc):
    """Normalise a request/fill to [{id, unit, variant_of, ab_variant,
    reuse_existing}]. Only explicit build declarations count."""
    if not isinstance(doc, dict):
        return []
    raw = []
    for k in BUILD_KEYS:
        v = doc.get(k)
        if k == "assets" and not isinstance(v, list):
            continue  # a pins dict is reuse, not a build declaration
        if isinstance(v, (str, dict)):
            raw.append(v)
        elif isinstance(v, list):
            raw.extend(v)
    out = []
    for r in raw:
        if isinstance(r, str):
            r = {"id": r}
        if not isinstance(r, dict):
            continue
        aid = r.get("id") or r.get("asset_id")
        if not aid:
            continue
        out.append({
            "id": str(aid),
            "unit": _norm_unit(r.get("unit") or doc.get("unit")
                               or doc.get("unit_num")),
            "variant_of": r.get("variant_of") or doc.get("variant_of"),
            "ab_variant": bool(r.get("ab_variant") or doc.get("ab_variant")),
            "reuse_existing": bool(r.get("reuse_existing")
                                   or doc.get("reuse_existing")),
        })
    return out


def remake_errors(doc, registry_paths=None):
    """Faults for every declared build that remakes a pinned asset."""
    paths = registry_paths or [DEFAULT_REGISTRY]
    entries = []
    for p in paths:
        if os.path.isfile(p):
            entries.extend(load_registry(p))
    if not entries:
        return []  # no registry on this tree: nothing pinned to protect
    by_id, by_stem = _index(entries)
    errs = []
    for a in request_assets(doc):
        hit = by_id.get(a["id"].lower()) \
            or by_id.get(re.sub(r"^u\d+-", "", a["id"].lower())) \
            or by_stem.get(_stem(a["id"]))
        if hit is None:
            continue
        if a["reuse_existing"]:
            continue  # pinning the existing asset is the reuse itself
        if a["variant_of"] and str(a["variant_of"]).lower() in (
                hit["id"].lower(),
                re.sub(r"^u\d+-", "", hit["id"].lower())):
            continue  # declared A/B variant of exactly this pinned asset
        errs.append(
            f"C473 remake refused: asset {a['id']} already pinned in "
            f"registry as {hit['id']} ({hit['unit']}, sha "
            f"{str(hit['sha'])[:12]}, {hit['path']}) -- reuse it, or "
            f"variant-flag the build (variant_of: {hit['id']})")
    return errs


def census(registry_paths):
    units, sources = {}, []
    for p in registry_paths:
        entries = load_registry(p)
        sources.append({
            "path": p,
            "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
            "pinned_entries": len(entries)})
        for e in entries:
            u = units.setdefault(e["unit"] or "unknown",
                                 {"reused": 0, "new": 0, "total": 0})
            u["reused" if e["cls"] == "REUSED" else "new"] += 1
            u["total"] += 1
    tot = {"reused": sum(u["reused"] for u in units.values()),
           "new": sum(u["new"] for u in units.values()),
           "total": sum(u["total"] for u in units.values())}
    return {"concept": "C473", "ask": "A-1466",
            "rule": "Hadi 2026-12-19 15:22: reuse existing unit assets; "
                    "never remake what exists (asset_reuse_gate.py)",
            "units": dict(sorted(units.items(),
                                 key=lambda kv: (len(kv[0]), kv[0]))),
            "totals": tot, "basis": "pinned entries only (sha present); unpinned drafts excluded", "sources": sources}


def selftest():
    import tempfile
    d = tempfile.mkdtemp()
    reg = os.path.join(d, "registry.json")
    json.dump({"entries": [
        {"id": "u01-attempt-mark", "unit": "unit-01", "class": "REUSED",
         "asset_path": "assets/graphite-line.webp",
         "asset_sha256": "a" * 64},
        {"id": "u06-p15-plate", "unit": "unit-06", "class": "NEW",
         "asset_path": "unit-06/u06-p15-plate.png",
         "asset_sha256": "b" * 64},
        {"id": "unpinned-draft", "unit": "unit-06"}]}, open(reg, "w"))
    cases = [
        ("remake of pinned id refused",
         {"assets": [{"id": "u01-attempt-mark"}]}, True),
        ("remake by bare stem refused",
         {"asset_ids": ["attempt-mark"]}, True),
        ("remake by pinned file stem refused",
         {"assets_to_build": ["graphite-line"]}, True),
        ("variant-flagged remake passes",
         {"assets": [{"id": "u01-attempt-mark",
                      "variant_of": "u01-attempt-mark",
                      "ab_variant": True}]}, False),
        ("variant_of a different asset still refused",
         {"assets": [{"id": "u01-attempt-mark",
                      "variant_of": "u06-p15-plate"}]}, True),
        ("reuse_existing pin passes",
         {"assets": [{"id": "u01-attempt-mark",
                      "reuse_existing": True}]}, False),
        ("genuinely new asset passes",
         {"assets": [{"id": "u09-brand-new"}]}, False),
        ("unpinned draft may be built",
         {"assets": [{"id": "unpinned-draft"}]}, False),
        ("no build declaration passes", {"objective": "x"}, False),
    ]
    bad = 0
    for name, doc, want_err in cases:
        errs = remake_errors(doc, [reg])
        ok = bool(errs) == want_err
        bad += not ok
        print(("PASS " if ok else "FAIL ") + name
              + (f" -- {errs[0]}" if errs else ""))
    c = census([reg])
    ok = c["units"] == {"U1": {"reused": 1, "new": 0, "total": 1},
                        "U6": {"reused": 0, "new": 1, "total": 1}} \
        and c["totals"] == {"reused": 1, "new": 1, "total": 2}
    bad += not ok
    print(("PASS " if ok else "FAIL ") + f"census reused-vs-new {c['units']}")
    print(f"asset_reuse_gate selftest: {len(cases) + 1 - bad}/"
          f"{len(cases) + 1} pass")
    return 1 if bad else 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if argv[:1] == ["check"] and len(argv) >= 2:
        regs, rest = [], argv[2:]
        while rest:
            if rest[0] == "--registry" and len(rest) > 1:
                regs.append(rest[1]); rest = rest[2:]
            else:
                print(__doc__); return 2
        doc = json.load(open(argv[1], encoding="utf-8"))
        errs = remake_errors(doc, regs or None)
        for e in errs:
            print("REFUSED " + e)
        if not errs:
            print("asset_reuse_gate: no remake of a pinned asset")
        return 1 if errs else 0
    if argv[:1] == ["census"] and len(argv) >= 2:
        out, regs, rest = None, [], argv[1:]
        while rest:
            if rest[0] == "--out" and len(rest) > 1:
                out = rest[1]; rest = rest[2:]
            else:
                regs.append(rest[0]); rest = rest[1:]
        doc = census(regs)
        text = json.dumps(doc, indent=1) + "\n"
        if out:
            with open(out, "w", encoding="utf-8") as f:
                f.write(text)
        print(text, end="")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
