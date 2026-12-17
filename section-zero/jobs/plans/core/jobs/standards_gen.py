#!/usr/bin/env python3
"""standards_gen.py — canonical standards projection for OPS-CONDENSE (objquest15).

objquest13's condense-inputs preflight refuses STANDARDS.draft.json by name:
rulings carried into a draft scheduled for replacement do not survive.
objquest14 closed the rulings layer the same way this closes standards:
context/STANDARDS.json is a generated projection of the draft collection
(groups transcript/audio/visual/structure, {id,rule,source} rows), never
hand-kept, carrying meta{generated_from, source_blob_sha, counts} so the
canonical file names its source bytes. --check refuses a stale projection
(regen diff), same stale-truth class as ledger quoting. When video.json
standards{} lands, it becomes the generator input and this projection is
regenerated from it; the condense join never changes shape.

Usage:
  standards_gen.py STANDARDS.draft.json OUT.json   generate
  standards_gen.py --check STANDARDS.draft.json STANDARDS.json
  standards_gen.py --selftest
Exit 0 ok, 1 refusal (duplicate/malformed row, stale projection), 2 usage.
"""
import hashlib, json, sys

GROUPS = ("transcript", "audio", "visual", "structure")

def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def project(data):
    try:
        doc = json.loads(data.decode("utf-8"))
    except Exception as e:
        raise ValueError(f"standards source is not strict JSON: {e}")
    if not isinstance(doc, dict):
        raise ValueError("standards source is not a JSON object of groups")
    extra = sorted(set(doc) - set(GROUPS) - {"_about"})
    if extra:
        raise ValueError(f"unknown standards groups {extra} refuse")
    seen, standards, counts = set(), {}, {}
    for group in GROUPS:
        rows = doc.get(group)
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"standards group {group!r} missing/empty refuses")
        out = []
        for r in rows:
            if not isinstance(r, dict):
                raise ValueError(f"{group}: row is not an object")
            rid, rule, source = r.get("id"), r.get("rule"), r.get("source")
            if not isinstance(rid, str) or not rid.strip():
                raise ValueError(f"{group}: row without id refuses")
            if rid in seen:
                raise ValueError(f"duplicate standard id {rid} refuses")
            seen.add(rid)
            if not isinstance(rule, str) or len(rule.split()) < 3:
                raise ValueError(f"{rid}: rule missing/thin refuses")
            if not isinstance(source, str) or not source.strip():
                raise ValueError(f"{rid}: source missing refuses (provenance)")
            out.append(r)
        standards[group] = out
        counts[group] = len(out)
    return json.dumps({
        "meta": {"generated_by": "core/jobs/standards_gen.py",
                 "generated_from": "context/STANDARDS.draft.json",
                 "source_blob_sha": blob_sha(data),
                 "counts": counts, "total": len(seen)},
        "standards": standards,
    }, indent=1, ensure_ascii=False) + "\n"

def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if len(argv) == 3 and argv[0] == "--check":
        try:
            want = project(open(argv[1], "rb").read())
        except ValueError as e:
            print(f"REFUSED: {e}"); return 1
        if open(argv[2]).read() != want:
            print("REFUSED: STANDARDS.json stale vs source; regenerate, "
                  "never hand-edit the projection"); return 1
        print("OK standards fresh"); return 0
    if len(argv) == 2:
        try:
            out = project(open(argv[0], "rb").read())
        except ValueError as e:
            print(f"REFUSED: {e}"); return 1
        open(argv[1], "w").write(out)
        print(f"OK standards generated ({json.loads(out)['meta']['total']} rows)")
        return 0
    print(__doc__); return 2

def selftest():
    row = lambda i: {"id": i, "rule": "a real rule here", "source": "Hadi"}
    good = {g: [row(g[0].upper() + "1")] for g in GROUPS}
    cases = []
    def enc(d): return json.dumps(d).encode()
    cases.append(("honest", enc(good), True))
    d = json.loads(enc(good)); d["audio"] = [row("T1")]
    cases.append(("duplicate id", enc(d), False))
    d = json.loads(enc(good)); d["visual"] = [{"id": "V1", "rule": "", "source": "x"}]
    cases.append(("empty rule", enc(d), False))
    d = json.loads(enc(good)); d["structure"] = [{"id": "S1", "rule": "a b c"}]
    cases.append(("no source", enc(d), False))
    d = json.loads(enc(good)); d["bogus"] = [row("B1")]
    cases.append(("unknown group", enc(d), False))
    d = json.loads(enc(good)); del d["audio"]
    cases.append(("missing group", enc(d), False))
    cases.append(("not json", b"nope", False))
    ok = 0
    for name, data, want in cases:
        try:
            project(data); got = True
        except ValueError:
            got = False
        ok += got == want
        print(("PASS " if got == want else "FAIL ") + name)
    # stale check plant: projection of good, then source moves
    import os, tempfile
    with tempfile.TemporaryDirectory() as td:
        src, out = os.path.join(td, "s.draft.json"), os.path.join(td, "S.json")
        open(src, "wb").write(enc(good)); open(out, "w").write(project(enc(good)))
        fresh = main(["--check", src, out]) == 0
        d = json.loads(enc(good)); d["audio"][0]["rule"] = "a changed rule here"
        open(src, "wb").write(enc(d))
        stale = main(["--check", src, out]) == 1
    for name, got in (("check-fresh", fresh), ("check-stale", stale)):
        ok += got; print(("PASS " if got else "FAIL ") + name)
    total = len(cases) + 2
    print(f"selftest {ok}/{total}")
    return 0 if ok == total else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
