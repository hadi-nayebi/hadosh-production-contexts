#!/usr/bin/env python3
"""reviews_land_gate.py — mechanical land gate (watchdog n-1488, dl11:40).

Root cause rev1118-1214: land.py asserted AFTER writing out/48252.md, the
assert failed on fresh LESSONS, and the commit then used a stale-base
LESSONS, losing 19 lines (L-784/L-785 + applied rows); GH6/5 repair.

Gate, in code:
1. prepare() runs EVERY assert before ANY out/ write. A failed assert
   leaves out/ byte-identical (planted test proves it).
2. The manifest carries base_head (the head every source was fetched at);
   check_manifest() refuses commit when base_head != expected head, so a
   stale-base file set cannot land even if prepare() was run earlier.
Usage: reviews_land_gate.py --test
token rev1128-1214
"""
import hashlib, json, pathlib

def prepare(sources, asserts, outputs, manifest_path, base_head):
    """sources: {name: text}; asserts: [(label, fn(sources)->bool)];
    outputs: {repo_path: (local_path, text)}. All asserts first; only
    then write outputs + manifest stamped with base_head."""
    for label, fn in asserts:
        if not fn(sources):
            raise AssertionError(f"LAND-GATE REFUSED before any write: {label}")
    if not base_head or len(base_head) != 40:
        raise AssertionError("LAND-GATE REFUSED: manifest needs 40-char base_head")
    for _repo, (local, text) in outputs.items():
        p = pathlib.Path(local); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    manifest = {"base_head": base_head,
                "files": {repo: str(local) for repo, (local, _t) in outputs.items()},
                "sha256": {repo: hashlib.sha256(text.encode()).hexdigest()
                           for repo, (_l, text) in outputs.items()}}
    pathlib.Path(manifest_path).write_text(json.dumps(manifest, indent=1))
    return manifest

def check_manifest(manifest, expected_head):
    """None if ok, else refusal. Called at commit time, before any GH call."""
    if manifest.get("base_head") != expected_head:
        return (f"LAND-GATE REFUSED stale base: manifest base_head "
                f"{manifest.get('base_head')} != expected head {expected_head}; "
                f"refetch fresh, never commit stale-base files (n-1488)")
    return None

def _test():
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td); out = td / "out.md"; out.write_text("ORIGINAL")
        # planted rev1118 class: second assert fails -> out untouched
        try:
            prepare({"a": "x", "lessons": "L-784 already landed"},
                    [("a ok", lambda s: s["a"] == "x"),
                     ("lessons fresh", lambda s: "L-784" not in s["lessons"])],
                    {"repo/a.md": (out, "NEW")}, td / "manifest.json", "a" * 40)
            raise SystemExit("FAIL planted assert-fail did not refuse")
        except AssertionError as e:
            assert "before any write" in str(e), e
        assert out.read_text() == "ORIGINAL", "out written before asserts!"
        assert not (td / "manifest.json").exists()
        # clean prepare stamps base_head; stale expected head refused
        m = prepare({"a": "x"}, [("a ok", lambda s: True)],
                    {"repo/a.md": (out, "NEW")}, td / "manifest.json", "a" * 40)
        assert out.read_text() == "NEW" and m["base_head"] == "a" * 40
        assert check_manifest(m, "a" * 40) is None
        assert "stale base" in check_manifest(m, "b" * 40)
        try:
            prepare({"a": "x"}, [], {"r": (out, "Z")}, td / "m2.json", "short")
            raise SystemExit("FAIL short base_head accepted")
        except AssertionError:
            pass
    print("reviews_land_gate --test PASS planted assert-fail leaves out "
          "byte-identical + no manifest; base_head stamped; stale-base "
          "commit refused; short base_head refused (n-1488 rev1128-1214)")

if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--test"]:
        _test()
    else:
        print(__doc__); raise SystemExit(1)
