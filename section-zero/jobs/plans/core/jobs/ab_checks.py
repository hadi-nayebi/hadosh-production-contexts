#!/usr/bin/env python3
"""ab_checks — close proofs for AB-BUILD and AB-PICK (Noema r2 2026-12-15).

jobs.py children proved only that one AB-FORK was DONE (a CANCELLED sibling
also passed), the build record was read by no check, and AB-PICK grepped
three prefixes (empty values, a non-variant winner and an invented hadi_ref
all passed). This checker binds the records to the spec and to each other:

Usage (exit 0 ok, 3 refused with reason, 2 usage/unreadable):
  ab_checks.py build --instance ID --record build_record.json
      --spec spec.json --base-file F --base-sha256 HEX
  ab_checks.py pick --record pick_record.json --build-record build_record.json
      --spec spec.json --hadi-ref REF
  ab_checks.py --selftest

Spec JSON (AB-SPEC): {variants: [name | {name|id|variant}], metric,
decision_rule, hadi_ref}. Build record JSON: {base_sha256, variants:
[{variant, fork, score}]}. Pick record JSON: {winner, losers: [name],
scores: {name: score}, rule, hadi_ref, rule_evidence?}. AB-FORK children
name their variant in objective as `variant: <name>` (AB-BUILD mints them
so). Instances: $JOBS_INST_DIR or plans/job_instances (jobs.py convention).
hadi_ref format is stamp_check.py's: a message id, never a placeholder.
"""
import glob, hashlib, json, os, re, sys

INST = os.environ.get("JOBS_INST_DIR", "plans/job_instances")
DONE = ("DONE", "LANDED", "CONDENSED")
REF_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")  # stamp_check.py
REF_DENY = ("invent", "placeholder", "tbd", "todo", "xxx", "dummy", "fake",
            "example", "lorem", "sample")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def refuse(msg):
    print(f"AB REFUSED: {msg}"); return 3


def load_json(path):
    with open(path) as f:
        return json.load(f)


def spec_variants(spec):
    out = []
    for v in spec.get("variants") or []:
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, dict):
            out.append(v.get("name") or v.get("id") or v.get("variant") or "")
        else:
            out.append("")
    return out


def is_score(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def build_scores(record):
    """{variant: score} or None if the record shape is wrong."""
    rows = record.get("variants")
    if not isinstance(rows, list):
        return None
    out = {}
    for r in rows:
        if not isinstance(r, dict) or not r.get("variant"):
            return None
        if r["variant"] in out or not is_score(r.get("score")):
            return None
        if not isinstance(r.get("fork"), str) or not r["fork"].strip():
            return None
        out[r["variant"]] = r["score"]
    return out


def read_inst(path):
    t = open(path).read()
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", t, re.S)
    if not m:
        raise ValueError(f"{path}: no front matter")
    import yaml
    return yaml.safe_load(m.group(1)) or {}


def cmd_build(a):
    spec, record = load_json(a["spec"]), load_json(a["record"])
    variants = spec_variants(spec)
    if len(variants) < 2 or "" in variants or len(set(variants)) != len(variants):
        return refuse(f"spec variants {variants} are not >=2 distinct names")
    scores = build_scores(record)
    if scores is None:
        return refuse("build record variants must be [{variant, fork, numeric score}], no duplicates")
    if set(scores) != set(variants):
        return refuse(f"build record variants {sorted(scores)} != spec variants {sorted(variants)}")
    if not HEX64.match(a["base_sha256"] or ""):
        return refuse("--base-sha256 is not a sha256")
    if record.get("base_sha256") != a["base_sha256"]:
        return refuse("build record base_sha256 != instance base_sha256")
    digest = hashlib.sha256(open(a["base_file"], "rb").read()).hexdigest()
    if digest != a["base_sha256"]:
        return refuse(f"base file changed: sha256 {digest[:12]} != {a['base_sha256'][:12]}")
    kids = [fm for fm in (read_inst(p) for p in sorted(glob.glob(os.path.join(INST, "*.md"))))
            if fm.get("parent_instance") == a["instance"]]
    if len(kids) != len(variants):
        return refuse(f"{len(kids)} AB-FORK children for {len(variants)} spec variants")
    seen = []
    for k in kids:
        if k.get("type_id") != "AB-FORK":
            return refuse(f"child {k.get('instance_id')} is {k.get('type_id')}, not AB-FORK")
        if k.get("lifecycle") not in DONE:
            return refuse(f"child {k.get('instance_id')} is {k.get('lifecycle')}, not DONE; "
                          "a CANCELLED/INVALIDATED/BLOCKED fork refuses close")
        m = re.search(r"variant:\s*(\S+)", str(k.get("objective") or ""))
        if not m:
            return refuse(f"child {k.get('instance_id')} objective names no variant")
        seen.append(m.group(1))
    if sorted(seen) != sorted(variants):
        return refuse(f"child variants {sorted(seen)} != spec variants {sorted(variants)}")
    print(f"AB BUILD OK {len(variants)} variants, base unchanged")
    return 0


def cmd_pick(a):
    spec = load_json(a["spec"])
    build, record = load_json(a["build_record"]), load_json(a["record"])
    scores = build_scores(build)
    if scores is None or len(scores) < 2:
        return refuse("build record is not a scored variant set")
    winner, losers = record.get("winner"), record.get("losers")
    if not isinstance(winner, str) or winner not in scores:
        return refuse(f"winner {winner!r} is not a build-record variant")
    if (not isinstance(losers, list) or len(set(losers)) != len(losers)
            or set(losers) | {winner} != set(scores) or winner in losers):
        return refuse(f"winner+losers {winner}+{losers} do not partition {sorted(scores)}")
    if record.get("scores") != scores:
        return refuse(f"pick scores {record.get('scores')} != build scores {scores}")
    rule = spec.get("decision_rule") or ""
    if not rule.strip() or record.get("rule") != rule:
        return refuse("pick rule is not the spec decision_rule verbatim")
    m = re.match(r"\s*(highest|max|lowest|min)\b", rule, re.I)
    if m:
        best = (max if m.group(1).lower() in ("highest", "max") else min)(scores.values())
        top = [v for v, s in scores.items() if s == best]
        if len(top) != 1:
            return refuse(f"tie at {best} among {sorted(top)}; HELD on Hadi, never pick by taste")
        if winner != top[0]:
            return refuse(f"rule {rule!r} recomputes winner {top[0]}, not {winner}")
    elif not str(record.get("rule_evidence") or "").strip():
        return refuse("decision rule is not highest/lowest and pick record has no rule_evidence; "
                      "the reviewer re-applies it from that evidence")
    ref = record.get("hadi_ref") or ""
    if ref != a["hadi_ref"]:
        return refuse("pick hadi_ref != instance hadi_ref")
    if not REF_RE.match(ref) or any(w in ref.lower() for w in REF_DENY):
        return refuse(f"hadi_ref {ref!r} is not a message id (stamp_check format)")
    print(f"AB PICK OK winner {winner} by {rule!r}")
    return 0


def selftest():
    import tempfile
    ok = total = 0
    def check(name, got, want):
        nonlocal ok, total
        total += 1
        if got == want:
            ok += 1
        else:
            print(f"SELFTEST FAIL {name}: exit {got}, want {want}")
    with tempfile.TemporaryDirectory() as d:
        global INST
        INST = os.path.join(d, "inst"); os.makedirs(INST)
        base = os.path.join(d, "base.json"); open(base, "w").write('{"x":1}')
        sha = hashlib.sha256(open(base, "rb").read()).hexdigest()
        spec = {"variants": ["A", "B", "C"], "metric": "score",
                "decision_rule": "highest score", "hadi_ref": "msg-12345678"}
        sp = os.path.join(d, "spec.json"); json.dump(spec, open(sp, "w"))
        rec = {"base_sha256": sha, "variants": [
            {"variant": v, "fork": f"fork-{v}.json", "score": s}
            for v, s in (("A", 10), ("B", 30), ("C", 20))]}
        rp = os.path.join(d, "build.json"); json.dump(rec, open(rp, "w"))
        def kid(i, variant, lifecycle="DONE"):
            open(os.path.join(INST, f"K{i}.md"), "w").write(
                f"---\ninstance_id: K{i}\ntype_id: AB-FORK\nlifecycle: {lifecycle}\n"
                f"parent_instance: P1\nobjective: \"variant: {variant}\"\n---\n")
        for i, v in enumerate("ABC"):
            kid(i, v)
        b = {"instance": "P1", "record": rp, "spec": sp,
             "base_file": base, "base_sha256": sha}
        check("build ok", cmd_build(b), 0)
        kid(2, "C", "CANCELLED")
        check("cancelled sibling refused", cmd_build(b), 3)
        os.remove(os.path.join(INST, "K2.md"))
        check("one done fork of three refused", cmd_build(b), 3)
        kid(2, "C")
        bad = json.loads(json.dumps(rec)); bad["variants"] = bad["variants"][:2]
        json.dump(bad, open(rp, "w")); check("record missing variant refused", cmd_build(b), 3)
        bad = json.loads(json.dumps(rec)); bad["variants"][0]["score"] = "high"
        json.dump(bad, open(rp, "w")); check("non-numeric score refused", cmd_build(b), 3)
        json.dump(rec, open(rp, "w")); open(base, "w").write('{"x":2}')
        check("base changed refused", cmd_build(b), 3)
        open(base, "w").write('{"x":1}')
        pick = {"winner": "B", "losers": ["A", "C"],
                "scores": {"A": 10, "B": 30, "C": 20},
                "rule": "highest score", "hadi_ref": "msg-12345678"}
        pp = os.path.join(d, "pick.json"); json.dump(pick, open(pp, "w"))
        p = {"record": pp, "build_record": rp, "spec": sp, "hadi_ref": "msg-12345678"}
        check("pick ok", cmd_pick(p), 0)
        for name, mut in [
                ("empty winner", {"winner": ""}),
                ("banana winner", {"winner": "banana-not-a-variant"}),
                ("loser missing", {"losers": ["A"]}),
                ("score mismatch", {"scores": {"A": 10, "B": 30, "C": 99}}),
                ("taste pick, lower score", {"winner": "A", "losers": ["B", "C"]}),
                ("invented hadi_ref", {"hadi_ref": "invented-ref-1"}),
                ("rule not spec rule", {"rule": "taste"})]:
            q = dict(pick); q.update(mut); json.dump(q, open(pp, "w"))
            check(name + " refused", cmd_pick(p), 3)
        q = dict(pick); q["hadi_ref"] = "invented-ref-1"; json.dump(q, open(pp, "w"))
        check("invented hadi_ref format refused",
              cmd_pick(dict(p, hadi_ref="invented-ref-1")), 3)
        tie = json.loads(json.dumps(rec)); tie["variants"][2]["score"] = 30
        json.dump(tie, open(rp, "w"))
        q = dict(pick); q["scores"] = {"A": 10, "B": 30, "C": 30}
        json.dump(q, open(pp, "w")); check("tie refused", cmd_pick(p), 3)
    print(f"ab_checks selftest {ok}/{total}")
    return 0 if ok == total else 1


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--selftest"]:
        sys.exit(selftest())
    if not args or args[0] not in ("build", "pick"):
        print(__doc__); sys.exit(2)
    a = {}
    it = iter(args[1:])
    for flag in it:
        if not flag.startswith("--"):
            print(__doc__); sys.exit(2)
        a[flag[2:].replace("-", "_")] = next(it, "")
    need = ({"instance", "record", "spec", "base_file", "base_sha256"}
            if args[0] == "build" else {"record", "build_record", "spec", "hadi_ref"})
    if set(a) != need or not all(a.values()):
        print(__doc__); sys.exit(2)
    try:
        sys.exit(cmd_build(a) if args[0] == "build" else cmd_pick(a))
    except (OSError, ValueError, KeyError) as e:
        print(f"AB UNREADABLE: {e}"); sys.exit(2)
