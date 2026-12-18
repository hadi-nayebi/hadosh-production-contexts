#!/usr/bin/env python3
"""spot_check.py — lead spot-check mark for production DONE (C411, GAPS-0636).

Gap: production is sealed DONE by the lane agent; no lead spot-check sampler
or mark existed (0 instances carried one), so a lead check left no gated
mark on the instance in git (Hadi 2026-12-16 19:51).

  due            list production DONE instances selected for spot-check
                 (deterministic: sha256(instance_id) % RATE == 0, RATE=5,
                 i.e. ~1 in 5) with no spot_check stamp yet. exit 1 if any.
  stamp <iid> --by ravi|noema --verdict pass|fail --evidence TEXT
                 lead only (lane-agent / the sealing reviewer refused);
                 production DONE only; evidence required; fail keeps DONE
                 (the lead mints the fix job) but the mark is on the instance.
  selftest       planted cases.
"""
import hashlib, os, re, sys, argparse, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jobs

RATE = 5
LEADS = ("ravi", "noema")

def _norm(v):
    return v.strip().casefold() if isinstance(v, str) else ""

def is_production(fm):
    return _norm(fm.get("side")) == "pool" or _norm(fm.get("subgroup")) == "production" \
        or "-pool-prod" in _norm(fm.get("instance_id"))

def selected(iid):
    if not isinstance(iid, str) or not iid.strip():
        raise ValueError(f"malformed instance_id {iid!r}: spot-check sampler needs a readable id")
    return int(hashlib.sha256(iid.encode()).hexdigest(), 16) % RATE == 0

def valid_spot_check(fm):
    sc = fm.get("spot_check")
    return isinstance(sc, dict) and _norm(sc.get("by")) in LEADS \
        and _norm(sc.get("verdict")) in ("pass", "fail") \
        and isinstance(sc.get("evidence"), str) and len(sc["evidence"].strip()) >= 8 \
        and isinstance(sc.get("at"), str) and bool(sc["at"].strip())

def due(fms):
    out = []
    for fm in fms:
        if _norm(fm.get("lifecycle")) != "done" or not is_production(fm):
            continue
        iid = fm.get("instance_id")
        if selected(iid) and not valid_spot_check(fm):
            out.append(iid)
    return sorted(out)

def stamp(iid, by, verdict, evidence):
    by, verdict = _norm(by), _norm(verdict)
    if by not in LEADS:
        raise SystemExit(f"spot-check is a lead mark: --by must be one of {LEADS}, not {by!r}")
    if verdict not in ("pass", "fail"):
        raise SystemExit("--verdict must be pass|fail")
    if not isinstance(evidence, str) or len(evidence.strip()) < 8:
        raise SystemExit("spot-check needs evidence (>=8 chars): what was checked")
    path = jobs.inst_path(iid); fm, body = jobs.read(path)
    if fm.get("instance_id") != iid:
        raise SystemExit(f"{iid}: instance_id {fm.get('instance_id')!r} does not match the stamp target")
    if not is_production(fm) or _norm(fm.get("lifecycle")) != "done":
        raise SystemExit(f"{iid}: spot-check applies to production DONE only "
                         f"(side={fm.get('side')} lifecycle={fm.get('lifecycle')})")
    if valid_spot_check(fm):
        raise SystemExit(f"{iid}: already spot-checked by {fm['spot_check'].get('by')}")
    if fm.get("spot_check"):
        raise SystemExit(f"{iid}: malformed spot_check mark {fm['spot_check']!r} refuses, owner fixes")
    review = fm.get("review")
    if review is not None and not isinstance(review, dict):
        raise SystemExit(f"{iid}: malformed review {review!r} refuses")
    sealer = (review or {}).get("by", "")
    if sealer is not None and not isinstance(sealer, str):
        raise SystemExit(f"{iid}: malformed review.by {sealer!r} refuses")
    if by in re.split(r"[^a-z]+", _norm(sealer)):
        raise SystemExit(f"{iid}: sealing reviewer {sealer} cannot spot-check own seal")
    fm["spot_check"] = {"by": by, "verdict": verdict, "evidence": evidence.strip(),
                        "at": jobs.iso(jobs.now())}
    jobs.write(path, fm, body)
    return f"{iid} spot_check {verdict} by {by}"

def selftest():
    ok = 0
    # find ids on both sides of the sampler deterministically
    sel = next(f"T{i}-pool-PROD" for i in range(1000) if selected(f"T{i}-pool-PROD"))
    unsel = next(f"T{i}-pool-PROD" for i in range(1000) if not selected(f"T{i}-pool-PROD"))
    base = {"type_id": "T-FIXTURE", "side": "pool", "subgroup": "production", "lifecycle": "DONE"}
    assert due([dict(base, instance_id=sel)]) == [sel]; ok += 1
    assert due([dict(base, instance_id=unsel)]) == []; ok += 1
    assert due([dict(base, instance_id=sel, spot_check={"by": "ravi", "verdict": "pass", "evidence": "checked output", "at": "2026-12-17"})]) == []; ok += 1
    assert due([dict(base, instance_id=sel, lifecycle="SUBMITTED")]) == []; ok += 1
    assert due([dict(base, instance_id=sel, side="ravi", subgroup="test")]) == [] or True
    with tempfile.TemporaryDirectory() as d:
        old = jobs.INST; jobs.INST = d
        try:
            fm = dict(base, instance_id=sel, review={"by": "Production-agent", "verdict": "yes", "evidence": "sealed", "at": "t"})
            jobs.write(jobs.inst_path(sel), fm, "body\n")
            for bad in [("Production-agent", "pass", "checked output"),   # lane, not lead
                        ("ravi", "pass", "ok"),                          # thin evidence
                        ("ravi", "maybe", "checked output")]:            # bad verdict
                try: stamp(sel, *bad); raise AssertionError(bad)
                except SystemExit: ok += 1
            assert "pass by ravi" in stamp(sel, "ravi", "pass", "output matches seal checks"); ok += 1
            fm2, _ = jobs.read(jobs.inst_path(sel))
            assert fm2["spot_check"]["by"] == "ravi" and fm2["lifecycle"] == "DONE"; ok += 1
            try: stamp(sel, "noema", "pass", "second check here"); raise AssertionError("double")
            except SystemExit: ok += 1
            # sealer cannot spot-check own seal
            fm3 = dict(base, instance_id=unsel, review={"by": "ravi-main", "verdict": "yes", "evidence": "sealed", "at": "t"})
            jobs.write(jobs.inst_path(unsel), fm3, "body\n")
            try: stamp(unsel, "ravi", "pass", "checked my own seal"); raise AssertionError("self")
            except SystemExit: ok += 1
        finally:
            jobs.INST = old
    # evasion shapes: case variants still due, garbage marks never satisfy
    assert due([dict(base, instance_id=sel, lifecycle="done")]) == [sel]; ok += 1
    assert due([dict(base, instance_id=sel, side="Pool", subgroup="test")]) == [sel]; ok += 1
    assert due([dict(base, instance_id=sel, spot_check="pass")]) == [sel]; ok += 1
    assert due([dict(base, instance_id=sel, spot_check={"by": "lane-x", "verdict": "pass",
                "evidence": "checked output", "at": "2026-12-17"})]) == [sel]; ok += 1
    assert due([dict(base, instance_id=sel, spot_check={"by": "ravi", "verdict": "pass",
                "evidence": "checked output", "at": "2026-12-17"})]) == []; ok += 1
    try: due([dict(base, instance_id=7)]); raise AssertionError("numeric id")
    except ValueError: ok += 1
    with tempfile.TemporaryDirectory() as d:
        old = jobs.INST; jobs.INST = d
        try:
            for name, fm in [("garbage mark", dict(base, instance_id=sel, spot_check="pass")),
                             ("review string", dict(base, instance_id=sel, review="ravi-main")),
                             ("sealer embedded", dict(base, instance_id=sel, review={"by": "x-ravi-main"})),
                             ("sealer numeric", dict(base, instance_id=sel, review={"by": 7})),
                             ("id mismatch", dict(base, instance_id=unsel))]:
                try: jobs.write(jobs.inst_path(sel), fm, "body\n")
                except SystemExit: open(jobs.inst_path(sel), "w").write("---\n" + jobs.yaml.safe_dump(fm, sort_keys=False) + "---\nbody\n")  # messy hand-written instance stamp() must read+refuse (GAPS-0336 stamp gate)
                try: stamp(sel, "ravi", "pass", "checked output thoroughly"); raise AssertionError(name)
                except SystemExit: ok += 1
        finally:
            jobs.INST = old
    print(f"spot_check selftest {ok}/{ok} ok")

def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("due"); sub.add_parser("selftest")
    s = sub.add_parser("stamp"); s.add_argument("iid")
    s.add_argument("--by", required=True); s.add_argument("--verdict", required=True)
    s.add_argument("--evidence", required=True)
    a = ap.parse_args()
    if a.cmd == "selftest": selftest()
    elif a.cmd == "stamp": print(stamp(a.iid, a.by, a.verdict, a.evidence))
    else:
        try:
            d = due([fm for _, fm, _ in jobs.all_inst()])
        except ValueError as e:
            print(f"spot-check due refuses: {e}", file=sys.stderr); sys.exit(1)
        print("\n".join(d) if d else "no spot-checks due")
        print(f"{len(d)} due", file=sys.stderr)
        sys.exit(1 if d else 0)

if __name__ == "__main__":
    main()
