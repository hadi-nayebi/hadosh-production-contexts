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
C419 gate: a binding numeric value (status absent) must carry a sourced
range {min and/or max, unit} containing the value; unsourced/proposed
numbers presented as binding refuse, approved anchors never fail.
Exit 0 ok, 1 refusal (duplicate/malformed row, stale projection), 2 usage.
"""
import hashlib, json, os, sys

GROUPS = ("transcript", "audio", "visual", "structure")

def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def _no_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate JSON key {k!r} refuses (last-wins would silently replace a group/row)")
        obj[k] = v
    return obj

def _no_constant(name):
    raise ValueError(f"non-finite JSON constant {name} refuses (projection must stay strict JSON)")

STATUSES = ("proposed", "needs-measurement", "approved")

def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)

def _check_sourced_range(rid, r, source):
    """C419 (Hadi 2026-12-16 17:59): sourced ranges, never arbitrary numbers.
    A binding numeric value (no status, i.e. not labelled proposed /
    needs-measurement) must carry a range {min and/or max, unit} grounded in
    its source, and the value must sit inside that range; an unsourced or
    merely 'proposed' number presented as binding refuses. Approved anchors
    (status approved, source naming Hadi/approved) never fail: the approval
    is the source. Non-binding rows stay usable but visibly labelled."""
    status = r.get("status")
    if status is not None and status not in STATUSES:
        raise ValueError(f"{rid}: unknown status {status!r} refuses (a typo must not make a binding number look non-binding)")
    rng = r.get("range")
    if rng is not None and not isinstance(rng, dict):
        raise ValueError(f"{rid}: range is not an object refuses")
    value = r.get("value")
    if isinstance(value, str):
        try:
            value = float(value.strip())
        except ValueError:
            value = None  # a named value (font, tool), not a number
    numeric = _is_num(value) or (isinstance(value, list) and value
                                  and all(_is_num(x) for x in value))
    if not numeric or status in ("proposed", "needs-measurement"):
        return
    if status == "approved":
        if "approved" not in source.lower() and "hadi" not in source.lower():
            raise ValueError(f"{rid}: status approved but source names no approval refuses (approved anchors pass, claimed ones do not)")
        return
    if source.strip().lower().startswith("proposed"):
        raise ValueError(f"{rid}: binding numeric value {value} whose source says 'proposed' refuses (label it status proposed or source a range, C419)")
    if not rng:
        raise ValueError(f"{rid}: binding numeric value {value} without a sourced range refuses (C419: ranges from studies/approved anchors, never arbitrary numbers)")
    lo, hi, unit = rng.get("min"), rng.get("max"), rng.get("unit")
    if not (_is_num(lo) or _is_num(hi)):
        raise ValueError(f"{rid}: range without a numeric min/max refuses")
    if _is_num(lo) and _is_num(hi) and lo > hi:
        raise ValueError(f"{rid}: range min {lo} above max {hi} refuses")
    if not isinstance(unit, str) or not unit.strip():
        raise ValueError(f"{rid}: range without a unit refuses")
    vals = value if isinstance(value, list) else [value]
    if (_is_num(lo) and min(vals) < lo) or (_is_num(hi) and max(vals) > hi):
        raise ValueError(f"{rid}: value {value} outside its sourced range [{lo}, {hi}] refuses")

def project(data):
    try:
        doc = json.loads(data.decode("utf-8"), object_pairs_hook=_no_dup_keys,
                         parse_constant=_no_constant)
    except ValueError:
        raise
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
            if rid != rid.strip() or any(c.isspace() for c in rid):
                raise ValueError(f"{group}: id {rid!r} carries whitespace refuses (duplicate-id check must not be evadable by padding)")
            if rid in seen:
                raise ValueError(f"duplicate standard id {rid} refuses")
            seen.add(rid)
            if not isinstance(rule, str) or len(rule.split()) < 3:
                raise ValueError(f"{rid}: rule missing/thin refuses")
            if not isinstance(source, str) or not source.strip():
                raise ValueError(f"{rid}: source missing refuses (provenance)")
            _check_sourced_range(rid, r, source)
            out.append(r)
        standards[group] = out
        counts[group] = len(out)
    return json.dumps({
        "meta": {"generated_by": "core/jobs/standards_gen.py",
                 "generated_from": "context/STANDARDS.draft.json",
                 "source_blob_sha": blob_sha(data),
                 "counts": counts, "total": len(seen)},
        "standards": standards,
    }, indent=1, ensure_ascii=False, allow_nan=False) + "\n"

def _read(path, what):
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError as e:
        raise ValueError(f"{what} {path} unreadable: {e.strerror or e}")

def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if len(argv) == 3 and argv[0] == "--check":
        try:
            want = project(_read(argv[1], "standards source"))
            have = _read(argv[2], "standards projection").decode("utf-8")
        except (ValueError, UnicodeDecodeError) as e:
            print(f"REFUSED: {e}"); return 1
        if have != want:
            print("REFUSED: STANDARDS.json stale vs source; regenerate, "
                  "never hand-edit the projection"); return 1
        print("OK standards fresh"); return 0
    if len(argv) == 2 and not argv[0].startswith("--"):
        if os.path.realpath(argv[0]) == os.path.realpath(argv[1]):
            print("REFUSED: output is the source file; generating would destroy the draft collection"); return 1
        try:
            out = project(_read(argv[0], "standards source"))
        except ValueError as e:
            print(f"REFUSED: {e}"); return 1
        try:
            with open(argv[1], "w") as f:
                f.write(out)
        except OSError as e:
            print(f"REFUSED: output {argv[1]} unwritable: {e.strerror or e}"); return 1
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
    raw = enc(good).decode()
    cases.append(("duplicate key", (raw[:-1] + ',"audio":[{"id":"A9","rule":"sneaky replacement rule","source":"x"}]}').encode(), False))
    d = json.loads(enc(good)); d["audio"] = [row(" T1")]
    cases.append(("whitespace-padded duplicate id", enc(d), False))
    d = json.loads(enc(good)); d["audio"][0]["weight"] = float("nan")
    cases.append(("non-finite constant", enc(d), False))
    def numrow(**kw):
        d = json.loads(enc(good))
        d["visual"] = [dict({"id": "V9", "rule": "a numeric rule here",
                             "source": "study X 2020", "key": "k"}, **kw)]
        return enc(d)
    cases.append(("unsourced binding number", numrow(value=42), False))
    cases.append(("sourced binding range", numrow(
        value=42, range={"min": 40, "max": 50, "unit": "px"}), True))
    cases.append(("approved anchor no range", numrow(
        value=4, status="approved", source="approved Units 1-5 format"), True))
    cases.append(("claimed approved no approval", numrow(
        value=4, status="approved", source="Ravi guess"), False))
    cases.append(("proposed number labelled", numrow(
        value=42, status="proposed", source="proposed default, Ravi"), True))
    cases.append(("proposed source binding", numrow(
        value=42, source="proposed default, Ravi"), False))
    cases.append(("value outside range", numrow(
        value=99, range={"min": 40, "max": 50, "unit": "px"}), False))
    cases.append(("range without unit", numrow(
        value=42, range={"min": 40, "max": 50}), False))
    cases.append(("unknown status typo", numrow(
        value=42, status="bindng"), False))
    cases.append(("string-number evasion", numrow(value="42"), False))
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
        before = open(src).read(); same = main([src, src]) == 1 and open(src).read() == before
        missing = main([os.path.join(td, "nope.json"), out]) == 1
        check_missing = main(["--check", src, os.path.join(td, "nope.json")]) == 1
    for name, got in (("check-fresh", fresh), ("check-stale", stale),
                      ("same-file refused", same), ("missing source refused", missing),
                      ("check missing projection refused", check_missing)):
        ok += got; print(("PASS " if got else "FAIL ") + name)
    total = len(cases) + 5
    print(f"selftest {ok}/{total}")
    return 0 if ok == total else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
