#!/usr/bin/env python3
"""ab_checks — close proofs for AB-BUILD and AB-PICK (Noema r2 2026-12-15).

jobs.py children proved only that one AB-FORK was DONE (a CANCELLED sibling
also passed), the build record was read by no check, and AB-PICK grepped
three prefixes (empty values, a non-variant winner and an invented hadi_ref
all passed). This checker binds the records to the spec and to each other:

Usage (exit 0 ok, 3 refused with reason, 2 usage/unreadable):
  ab_checks.py build --instance ID --record build_record.json
      --spec spec.json --spec-sha256 HEX --base-file F --base-sha256 HEX
  ab_checks.py pick --record pick_record.json --build-record build_record.json
      --build-sha256 HEX --spec spec.json --spec-sha256 HEX --hadi-ref REF
      --verdict-record verdict.json --verdict-sha256 HEX
  ab_checks.py note --note NOTE --instance ID --record build_or_pick.json
  ab_checks.py --selftest

Spec JSON (AB-SPEC): {variants: [name | {name|id|variant}], metric,
decision_rule, hadi_ref}. Build record JSON: {maker, base_sha256, variants:
[{variant, fork, score, score_record}]}; each score_record is a JSON file
{variant, fork, fork_sha256, score, scorer} written when that fork was scored, so a
score is tied to the exact fork bytes and to the AB-FORK child whose
target_files name that fork. Pick record JSON: {winner, losers: [name],
scores: {name: score}, rule, hadi_ref, rule_evidence?}. The verdict record
{hadi_ref, winner, writer} is written by the lead (writer) from Hadi's verdict and sha-pinned
at mint, before the pick runs. AB-FORK children name their variant in
objective as `variant: <name>` (AB-BUILD mints them so). Instances:
$JOBS_INST_DIR or plans/job_instances (jobs.py convention). hadi_ref format
is stamp_check.py's: a message id, never a placeholder. Noema r3: scores,
fork paths, spec/build files and hadi_ref were all maker-supplied and
unopened; every one is now opened or sha-pinned.
"""
import glob, hashlib, json, math, os, re, sys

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
    # Noema r3: NaN passed (isinstance float) and poisoned every comparison.
    return (isinstance(x, (int, float)) and not isinstance(x, bool)
            and math.isfinite(x))


def file_sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def check_pin(path, pin, what):
    """None if the file's sha256 equals the mint-time pin, else a refusal."""
    if not HEX64.match(pin or ""):
        return f"--{what}-sha256 is not a sha256"
    digest = file_sha(path)
    if digest != pin:
        return (f"{what} file sha256 {digest[:12]} != pinned {pin[:12]} "
                "(file moved or doctored since mint)")
    return None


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
    err = check_pin(a["spec"], a["spec_sha256"], "spec")
    if err:
        return refuse(err)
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
    digest = file_sha(a["base_file"])
    if digest != a["base_sha256"]:
        return refuse(f"base file changed: sha256 {digest[:12]} != {a['base_sha256'][:12]}")
    kids = [fm for fm in (read_inst(p) for p in sorted(glob.glob(os.path.join(INST, "*.md"))))
            if fm.get("parent_instance") == a["instance"]]
    if len(kids) != len(variants):
        return refuse(f"{len(kids)} AB-FORK children for {len(variants)} spec variants")
    seen, child_of = [], {}
    for k in kids:
        if k.get("type_id") != "AB-FORK":
            return refuse(f"child {k.get('instance_id')} is {k.get('type_id')}, not AB-FORK")
        if k.get("lifecycle") not in DONE:
            return refuse(f"child {k.get('instance_id')} is {k.get('lifecycle')}, not DONE; "
                          "a CANCELLED/INVALIDATED/BLOCKED fork refuses close")
        # Noema AB-BUILD r8: honest spaced names "big red"/"small blue"
        # minted as objective `variant: <name>` refused because the capture
        # was one whitespace-free token (['big', 'small']). The variant is
        # the exact rest of the `variant:` line, stripped of quotes/space.
        m = re.search(r"variant:\s*(.+?)\s*$", str(k.get("objective") or "").strip())
        if not m or not m.group(1).strip("\"' "):
            return refuse(f"child {k.get('instance_id')} objective names no variant")
        name = m.group(1).strip().strip("\"'")
        seen.append(name); child_of[name] = k
    if sorted(seen) != sorted(variants):
        return refuse(f"child variants {sorted(seen)} != spec variants {sorted(variants)}")
    # Noema r3: fork paths and scores were self-reported (nowhere/does-not-exist
    # and score 999 passed). Open every fork, tie it to its AB-FORK child's
    # target_files, and tie the score to the score record for those bytes.
    # Noema AB-BUILD r5: one shared fork file closed two variants; invented
    # scores with self-written records passed. Forks distinct in path and
    # bytes, never byte-identical to base; score record names its scorer.
    forks = [row["fork"] for row in record["variants"]]
    if len(set(forks)) != len(forks):
        return refuse(f"fork files not distinct per variant: {forks}")
    for row in record["variants"]:
        v, fork = row["variant"], row["fork"]
        targets = [str(t) for t in (child_of[v].get("target_files") or [])]
        if fork not in targets:
            return refuse(f"variant {v}: fork {fork!r} is not in AB-FORK child "
                          f"{child_of[v].get('instance_id')} target_files {targets}")
        if not os.path.isfile(fork):
            return refuse(f"variant {v}: fork file {fork!r} does not exist")
        sr_path = row.get("score_record")
        if not isinstance(sr_path, str) or not os.path.isfile(sr_path):
            return refuse(f"variant {v}: score_record {sr_path!r} does not exist")
        sr = load_json(sr_path)
        if sr.get("variant") != v or sr.get("fork") != fork:
            return refuse(f"variant {v}: score record names {sr.get('variant')!r}/{sr.get('fork')!r}")
        if sr.get("fork_sha256") != file_sha(fork):
            return refuse(f"variant {v}: score record fork_sha256 != the fork file's sha256 "
                          "(score was not taken on these bytes)")
        if file_sha(fork) == a["base_sha256"]:
            return refuse(f"variant {v}: fork is byte-identical to base (no variant applied)")
        if not isinstance(sr.get("scorer"), str) or not sr["scorer"].strip():
            return refuse(f"variant {v}: score record names no scorer (parent self-score)")
        # Noema AB-BUILD r6: maker omitted let scorer=maker exit 0.
        if not isinstance(record.get("maker"), str) or not record["maker"].strip():
            return refuse("build record names no maker (scorer cannot be checked "
                          "against the maker)")
        # Noema AB-BUILD r7: scorer "maker-1 " (trailing space) exited 0;
        # strip both names before comparing.
        if sr["scorer"].strip() == record["maker"].strip():
            return refuse(f"variant {v}: scorer {sr['scorer']!r} is the build maker")
        if not is_score(sr.get("score")) or sr["score"] != row["score"]:
            return refuse(f"variant {v}: build score {row['score']!r} != score record "
                          f"{sr.get('score')!r}")
    shas = [file_sha(row["fork"]) for row in record["variants"]]
    if len(set(shas)) != len(shas):
        return refuse("two variant forks are byte-identical (one fork closes two variants)")
    print(f"AB BUILD OK {len(variants)} variants, base unchanged")
    return 0


def evidence_cites(evidence, scores):
    """rule_evidence must cite every variant's metric value as a
    variant-score pair (Noema r3: 'banana' passed; r7: swapped scores
    'A 30 B 10 C 20' passed because variant and score presence were
    checked independently anywhere). A pair is the variant word-boundary
    token, an optional separator (=, :, score/metric/value), then that
    variant's own score. Noema AB-PICK r8: "-" is NOT a separator, it is
    the score's sign — "A -10" cites -10 only and refuses for a true +10,
    while an honest -10 passes on the literal signed score. Returns the
    variants not cited as a pair."""
    ev = str(evidence or "")
    missing = []
    for v, s in scores.items():
        forms = {str(s), str(int(s)) if float(s).is_integer() else str(s)}
        paired = any(re.search(
            r"(?<![\w-])" + re.escape(v) + r"(?![\w-])"
            r"(?:\s*(?:=|:|score|metric|value))*\s*"
            r"(?<![\w.])" + re.escape(f) + r"(?![\w.])", ev)
            for f in forms)
        if not paired:
            missing.append(v)
    return missing


def cmd_pick(a):
    for path, pin, what in ((a["build_record"], a["build_sha256"], "build"),
                            (a["spec"], a["spec_sha256"], "spec"),
                            (a["verdict_record"], a["verdict_sha256"], "verdict")):
        err = check_pin(path, pin, what)
        if err:
            return refuse(err)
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
    # A pure rule is "highest score"; anything more ("highest score unless
    # cost doubles") is qualified and must carry evidence addressing it
    # (Noema r3: the qualifier was silently ignored, plain highest applied).
    pure = re.match(r"\s*(highest|max|lowest|min)(\s+([A-Za-z][\w-]*))?\s*\.?\s*$", rule, re.I)
    if pure and pure.group(3):
        # Noema AB-PICK r5: "highest banana" recomputed as highest score.
        metric = str(spec.get("metric") or "")
        if pure.group(3).lower() != metric.lower():
            return refuse(f"pure rule metric {pure.group(3)!r} != spec metric {metric!r}")
    if m:
        best = (max if m.group(1).lower() in ("highest", "max") else min)(scores.values())
        top = [v for v, s in scores.items() if s == best]
        if len(top) != 1:
            return refuse(f"tie at {best} among {sorted(top)}; HELD on Hadi, never pick by taste")
        if winner != top[0] and pure:
            return refuse(f"rule {rule!r} recomputes winner {top[0]}, not {winner}")
    if not pure:
        ev = str(record.get("rule_evidence") or "")
        if not ev.strip():
            return refuse(f"decision rule {rule!r} is not a pure highest/lowest rule and the "
                          "pick record has no rule_evidence; the reviewer re-applies it "
                          "from that evidence")
        missing = evidence_cites(ev, scores)
        if missing:
            return refuse(f"rule_evidence does not cite the metric values of {missing}; "
                          "cite every variant and its score, not a bare claim")
        # Noema AB-PICK r8: qualifier addressing only triggered on
        # unless/except/if/when keywords, so "highest score, cost must not
        # double" sealed a non-highest winner with evidence never
        # mentioning cost. Address EVERY qualifier word in a non-pure
        # rule: all rule words except the decision/metric words and
        # function words below. Noema r7: whole words only, so "costly
        # undoubles" does not address "cost doubles".
        stop = {"the", "a", "an", "is", "are", "to", "of", "than", "then",
                "it", "and", "or", "unless", "except", "provided", "subject",
                "if", "when", "but", "must", "not", "no", "never", "highest",
                "lowest", "max", "min", "best", "worst", "score", "metric",
                "value", str(spec.get("metric") or "").lower()}
        qwords = []
        for w in re.findall(r"[A-Za-z][\w-]*", rule.lower()):
            if w not in stop and len(w) > 2 and w not in qwords:
                qwords.append(w)
        unaddressed = [w for w in qwords
                       if not re.search(r"(?<![\w-])" + re.escape(w) +
                                        r"(?![\w-])", ev.lower())]
        if unaddressed:
            return refuse(f"rule_evidence does not address every qualifier "
                          f"word of rule {rule!r}: missing {unaddressed}")
    ref = record.get("hadi_ref") or ""
    if ref != a["hadi_ref"]:
        return refuse("pick hadi_ref != instance hadi_ref")
    if not REF_RE.match(ref) or any(w in ref.lower() for w in REF_DENY):
        return refuse(f"hadi_ref {ref!r} is not a message id (stamp_check format)")
    # Noema r3: a plausible invented hadi_ref passed when the instance fill
    # carried the same string. The verdict record, sha-pinned at mint, is the
    # recorded source: it must name this hadi_ref and this winner.
    verdict = load_json(a["verdict_record"])
    if verdict.get("hadi_ref") != ref:
        return refuse(f"verdict record hadi_ref {verdict.get('hadi_ref')!r} != pick hadi_ref "
                      f"{ref!r} (no recorded Hadi verdict for this ref)")
    if verdict.get("winner") != winner:
        return refuse(f"verdict record winner {verdict.get('winner')!r} != pick winner {winner!r}")
    # Noema AB-PICK r6: no-writer verdict exited 0; writer claimed named, never read.
    if not isinstance(verdict.get("writer"), str) or not verdict["writer"].strip():
        return refuse("verdict record names no writer (lead who recorded Hadi's verdict)")
    print(f"AB PICK OK winner {winner} by {rule!r}")
    return 0


def cmd_note(a):
    """Submit note bound to the record it announces (Noema r3: a one-letter
    note passed the bare non-whitespace grep). Build note lines: instance,
    variant_count, result (>=3 distinct words). Pick note: instance, winner,
    hadi_ref, result. Values must equal the record's."""
    txt = open(a["note"]).read()
    vals = {}
    for line in txt.splitlines():
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m:
            if m.group(1) in vals:
                return refuse(f"note repeats key {m.group(1)} (contradictory duplicates refused)")
            vals[m.group(1)] = m.group(2).strip("\"'")
    record = load_json(a["record"])
    want = {"instance": a["instance"]}
    if "winner" in record:
        want.update(winner=str(record.get("winner")), hadi_ref=str(record.get("hadi_ref")))
    else:
        want["variant_count"] = str(len(record.get("variants") or []))
    for k, v in want.items():
        if vals.get(k) != v:
            return refuse(f"note {k} {vals.get(k)!r} != record {v!r}")
    words = {w.lower() for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9'.-]*", vals.get("result", ""))}
    if len(words) < 3:
        return refuse("note result has fewer than 3 distinct words")
    print(f"AB NOTE OK instance {a['instance']} bound to record")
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
        rec = {"maker": "maker-1", "base_sha256": sha, "variants": []}
        for v, s in (("A", 10), ("B", 30), ("C", 20)):
            fork = os.path.join(d, f"fork-{v}.json")
            open(fork, "w").write(json.dumps({"variant": v}))
            sr = os.path.join(d, f"score-{v}.json")
            json.dump({"variant": v, "fork": fork, "score": s, "scorer": "reviewer-1",
                       "fork_sha256": file_sha(fork)}, open(sr, "w"))
            rec["variants"].append({"variant": v, "fork": fork, "score": s,
                                    "score_record": sr})
        rp = os.path.join(d, "build.json"); json.dump(rec, open(rp, "w"))
        def kid(i, variant, lifecycle="DONE"):
            fork = os.path.join(d, f"fork-{variant}.json")
            open(os.path.join(INST, f"K{i}.md"), "w").write(
                f"---\ninstance_id: K{i}\ntype_id: AB-FORK\nlifecycle: {lifecycle}\n"
                f"parent_instance: P1\nobjective: \"variant: {variant}\"\n"
                f"target_files: ['{fork}']\n---\n")
        for i, v in enumerate("ABC"):
            kid(i, v)
        b = {"instance": "P1", "record": rp, "spec": sp, "spec_sha256": file_sha(sp),
             "base_file": base, "base_sha256": sha}
        check("build ok", cmd_build(b), 0)
        # Noema AB-BUILD r5 planted: shared fork, identical fork bytes, no scorer
        bad = json.loads(json.dumps(rec)); bad["variants"][1]["fork"] = bad["variants"][0]["fork"]
        json.dump(bad, open(rp, "w")); check("shared fork file refused (r5)", cmd_build(b), 3)
        json.dump(rec, open(rp, "w"))
        fb = os.path.join(d, "fork-B.json"); orig_b = open(fb).read()
        open(fb, "w").write(open(os.path.join(d, "fork-A.json")).read())
        srb = os.path.join(d, "score-B.json"); srbj = json.load(open(srb)); srbj["fork_sha256"] = file_sha(fb)
        json.dump(srbj, open(srb, "w")); check("byte-identical forks refused (r5)", cmd_build(b), 3)
        open(fb, "w").write(orig_b); srbj["fork_sha256"] = file_sha(fb); del srbj["scorer"]
        json.dump(srbj, open(srb, "w")); check("unnamed scorer refused (r5)", cmd_build(b), 3)
        srbj["scorer"] = "reviewer-1"; json.dump(srbj, open(srb, "w"))
        # Noema AB-BUILD r6 planted: maker omitted, scorer=maker
        bad = json.loads(json.dumps(rec)); del bad["maker"]
        json.dump(bad, open(rp, "w")); check("maker omitted refused (r6)", cmd_build(b), 3)
        srbj["scorer"] = "maker-1"; json.dump(srbj, open(srb, "w"))
        json.dump(rec, open(rp, "w")); check("scorer=maker refused (r6)", cmd_build(b), 3)
        # Noema AB-BUILD r7 planted: scorer is the maker plus a trailing space
        srbj["scorer"] = "maker-1 "; json.dump(srbj, open(srb, "w"))
        check("scorer=maker+space refused (r7)", cmd_build(b), 3)
        srbj["scorer"] = "reviewer-1"; json.dump(srbj, open(srb, "w"))
        kid(2, "C", "CANCELLED")
        check("cancelled sibling refused", cmd_build(b), 3)
        os.remove(os.path.join(INST, "K2.md"))
        check("one done fork of three refused", cmd_build(b), 3)
        kid(2, "C")
        bad = json.loads(json.dumps(rec)); bad["variants"] = bad["variants"][:2]
        json.dump(bad, open(rp, "w")); check("record missing variant refused", cmd_build(b), 3)
        bad = json.loads(json.dumps(rec)); bad["variants"][0]["score"] = "high"
        json.dump(bad, open(rp, "w")); check("non-numeric score refused", cmd_build(b), 3)
        # Noema r3 planted: self-reported scores/forks, NaN, shrunk spec
        bad = json.loads(json.dumps(rec))
        for row in bad["variants"]:
            row["score"] = 999; row["fork"] = "nowhere/does-not-exist.json"
        json.dump(bad, open(rp, "w"))
        check("score 999 + nowhere fork refused (r3)", cmd_build(b), 3)
        bad = json.loads(json.dumps(rec)); bad["variants"][0]["score"] = float("nan")
        json.dump(bad, open(rp, "w")); check("NaN score refused (r3)", cmd_build(b), 3)
        bad = json.loads(json.dumps(rec)); bad["variants"][1]["score"] = float("inf")
        json.dump(bad, open(rp, "w")); check("infinite score refused (r3)", cmd_build(b), 3)
        json.dump({"variants": ["A", "B"], "decision_rule": "highest score"}, open(sp, "w"))
        check("shrunk spec refused by spec sha pin (r3)", cmd_build(b), 3)
        json.dump(spec, open(sp, "w"))
        json.dump(rec, open(rp, "w")); open(base, "w").write('{"x":2}')
        check("base changed refused", cmd_build(b), 3)
        open(base, "w").write('{"x":1}')
        # Noema AB-BUILD r8 planted: spaced variant names minted exactly as
        # objective `variant: big red` must pass whole, never truncated;
        # a truncated objective `variant: big` must refuse.
        sspec = {"variants": ["big red", "small blue"], "metric": "score",
                 "decision_rule": "highest score", "hadi_ref": "msg-12345678"}
        json.dump(sspec, open(sp, "w"))
        srec = {"maker": "maker-1", "base_sha256": sha, "variants": []}
        for v, s in (("big red", 10), ("small blue", 30)):
            fork = os.path.join(d, f"fork-{v}.json")
            open(fork, "w").write(json.dumps({"variant": v}))
            sr = os.path.join(d, f"score-{v}.json")
            json.dump({"variant": v, "fork": fork, "score": s,
                       "scorer": "reviewer-1", "fork_sha256": file_sha(fork)},
                      open(sr, "w"))
            srec["variants"].append({"variant": v, "fork": fork, "score": s,
                                     "score_record": sr})
        json.dump(srec, open(rp, "w"))
        kid(0, "big red"); kid(1, "small blue")
        os.remove(os.path.join(INST, "K2.md"))
        sb = dict(b, spec_sha256=file_sha(sp))
        check("spaced variant names accepted whole (r8)", cmd_build(sb), 0)
        kid(0, "big")
        check("truncated spaced variant objective refused (r8)", cmd_build(sb), 3)
        json.dump(spec, open(sp, "w")); json.dump(rec, open(rp, "w"))
        for i, v in enumerate("ABC"):
            kid(i, v)
        pick = {"winner": "B", "losers": ["A", "C"],
                "scores": {"A": 10, "B": 30, "C": 20},
                "rule": "highest score", "hadi_ref": "msg-12345678"}
        pp = os.path.join(d, "pick.json"); json.dump(pick, open(pp, "w"))
        vp = os.path.join(d, "verdict.json")
        json.dump({"hadi_ref": "msg-12345678", "winner": "B", "writer": "lead-ravi"}, open(vp, "w"))
        p = {"record": pp, "build_record": rp, "build_sha256": file_sha(rp),
             "spec": sp, "spec_sha256": file_sha(sp), "hadi_ref": "msg-12345678",
             "verdict_record": vp, "verdict_sha256": file_sha(vp)}
        check("pick ok", cmd_pick(p), 0)
        # Noema AB-PICK r6 planted: verdict record with no writer
        json.dump({"hadi_ref": "msg-12345678", "winner": "B"}, open(vp, "w"))
        check("verdict no writer refused (r6)",
              cmd_pick(dict(p, verdict_sha256=file_sha(vp))), 3)
        json.dump({"hadi_ref": "msg-12345678", "winner": "B", "writer": "lead-ravi"},
                  open(vp, "w"))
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
        json.dump(q, open(pp, "w"))
        check("tie refused", cmd_pick(dict(p, build_sha256=file_sha(rp))), 3)
        # Noema AB-PICK r5: highest banana; evidence substring citation
        json.dump(rec, open(rp, "w"))
        spec2 = dict(spec); spec2["decision_rule"] = "highest banana"
        json.dump(spec2, open(sp, "w"))
        q = dict(pick); q["rule"] = "highest banana"; json.dump(q, open(pp, "w"))
        check("highest banana refused (r5)", cmd_pick(dict(p, spec_sha256=file_sha(sp), build_sha256=file_sha(rp))), 3)
        spec2["decision_rule"] = "highest score unless cost doubles"; json.dump(spec2, open(sp, "w"))
        q = dict(pick); q["rule"] = spec2["decision_rule"]
        q["rule_evidence"] = "banana 10 B 30 C 20 cost doubles checked"
        json.dump(q, open(pp, "w"))
        check("evidence substring variant refused (r5)", cmd_pick(dict(p, spec_sha256=file_sha(sp), build_sha256=file_sha(rp))), 3)
        json.dump(spec, open(sp, "w")); json.dump(pick, open(pp, "w"))
        json.dump(rec, open(rp, "w")); json.dump(pick, open(pp, "w"))
        # Noema r3 planted: doctored build record, invented hadi_ref in both
        # fill and pick, banana evidence, ignored qualifier, one-letter note
        doctored = json.loads(json.dumps(rec))
        doctored["variants"][0]["score"], doctored["variants"][1]["score"] = 30, 10
        json.dump(doctored, open(rp, "w"))
        check("doctored build record refused by sha pin (r3)", cmd_pick(p), 3)
        json.dump(rec, open(rp, "w"))
        q = dict(pick); q["hadi_ref"] = "msg-99999999"; json.dump(q, open(pp, "w"))
        check("invented hadi_ref refused vs verdict record (r3)",
              cmd_pick(dict(p, hadi_ref="msg-99999999")), 3)
        json.dump(pick, open(pp, "w"))
        spec2 = dict(spec, decision_rule="best clarity and cost")
        json.dump(spec2, open(sp, "w"))
        q = dict(pick, rule="best clarity and cost", rule_evidence="banana", winner="A",
                 losers=["B", "C"])
        json.dump(q, open(pp, "w"))
        p2 = dict(p, spec_sha256=file_sha(sp))
        check("banana rule_evidence refused (r3)", cmd_pick(p2), 3)
        q["rule_evidence"] = "A 10 B 30 C 20 on clarity and cost, A clearest cheapest"
        json.dump({"hadi_ref": "msg-12345678", "winner": "A", "writer": "lead-ravi"}, open(vp, "w"))
        json.dump(q, open(pp, "w"))
        check("evidence citing every metric value accepted (r3)",
              cmd_pick(dict(p2, verdict_sha256=file_sha(vp))), 0)
        spec3 = dict(spec, decision_rule="highest score unless cost doubles")
        json.dump(spec3, open(sp, "w"))
        q = dict(pick, rule="highest score unless cost doubles",
                 rule_evidence="A 10 B 30 C 20 highest is B")
        json.dump({"hadi_ref": "msg-12345678", "winner": "B", "writer": "lead-ravi"}, open(vp, "w"))
        json.dump(q, open(pp, "w"))
        p3 = dict(p, spec_sha256=file_sha(sp), verdict_sha256=file_sha(vp))
        check("qualifier unaddressed in evidence refused (r3)", cmd_pick(p3), 3)
        q["rule_evidence"] = "A 10 B 30 C 20; B cost does not doubles, qualifier checked"
        json.dump(q, open(pp, "w"))
        check("qualifier addressed in evidence accepted (r3)", cmd_pick(p3), 0)
        # Noema AB-PICK r7 planted: scores swapped between variants, and
        # qualifier words present only as substrings of other words
        q["rule_evidence"] = "A 30 B 10 C 20; cost doubles checked"
        json.dump(q, open(pp, "w"))
        check("swapped variant-score evidence refused (r7)", cmd_pick(p3), 3)
        q["rule_evidence"] = "A 10 B 30 C 20; costly undoubles checked"
        json.dump(q, open(pp, "w"))
        check("substring qualifier evidence refused (r7)", cmd_pick(p3), 3)
        # Noema AB-PICK r8 planted (1): minus eaten as a pair separator, so
        # "A -10" / "A = -10" cited a true +10; honest -10 must keep passing
        for ev in ("A -10 B 30 C 20 cost doubles checked",
                   "A = -10 B 30 C 20 cost doubles checked"):
            q["rule_evidence"] = ev; json.dump(q, open(pp, "w"))
            check(f"negative citation {ev.split(' B')[0]!r} for true +10 refused (r8)",
                  cmd_pick(p3), 3)
        neg = json.loads(json.dumps(rec)); neg["variants"][0]["score"] = -10
        json.dump(neg, open(rp, "w"))
        q = dict(pick, rule="highest score unless cost doubles",
                 scores={"A": -10, "B": 30, "C": 20},
                 rule_evidence="A -10 B 30 C 20 cost doubles checked")
        json.dump(q, open(pp, "w"))
        check("honest negative score citation accepted (r8)",
              cmd_pick(dict(p3, build_sha256=file_sha(rp))), 0)
        json.dump(rec, open(rp, "w"))
        # Noema AB-PICK r8 planted (2): comma qualifier with no keyword
        # ("highest score, cost must not double") sealed a non-highest
        # winner with evidence never mentioning cost
        spec4 = dict(spec, decision_rule="highest score, cost must not double")
        json.dump(spec4, open(sp, "w"))
        json.dump({"hadi_ref": "msg-12345678", "winner": "A",
                   "writer": "lead-ravi"}, open(vp, "w"))
        q = dict(pick, rule=spec4["decision_rule"], winner="A",
                 losers=["B", "C"], rule_evidence="A 10 B 30 C 20")
        json.dump(q, open(pp, "w"))
        p4 = dict(p, spec_sha256=file_sha(sp), verdict_sha256=file_sha(vp),
                  build_sha256=file_sha(rp))
        check("comma qualifier unaddressed refused (r8)", cmd_pick(p4), 3)
        q["rule_evidence"] = "A 10 B 30 C 20; cost checked, does not double"
        json.dump(q, open(pp, "w"))
        check("comma qualifier addressed accepted (r8)", cmd_pick(p4), 0)
        json.dump(spec, open(sp, "w")); json.dump(pick, open(pp, "w"))
        note = os.path.join(d, "note.md"); open(note, "w").write("x\n")
        check("one-letter submit note refused (r3)",
              cmd_note({"note": note, "instance": "P1", "record": pp}), 3)
        open(note, "w").write("instance: P1\nwinner: B\nhadi_ref: msg-12345678\n"
                              "result: winner picked by rule\n")
        check("note bound to pick record accepted (r3)",
              cmd_note({"note": note, "instance": "P1", "record": pp}), 0)
        open(note, "w").write("instance: P1\nvariant_count: 3\n"
                              "result: three variants built scored\n")
        check("note bound to build record accepted (r3)",
              cmd_note({"note": note, "instance": "P1", "record": rp}), 0)
    print(f"ab_checks selftest {ok}/{total}")
    return 0 if ok == total else 1


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--selftest"]:
        sys.exit(selftest())
    if not args or args[0] not in ("build", "pick", "note"):
        print(__doc__); sys.exit(2)
    a = {}
    it = iter(args[1:])
    for flag in it:
        if not flag.startswith("--"):
            print(__doc__); sys.exit(2)
        a[flag[2:].replace("-", "_")] = next(it, "")
    need = {"build": {"instance", "record", "spec", "spec_sha256", "base_file", "base_sha256"},
            "pick": {"record", "build_record", "build_sha256", "spec", "spec_sha256",
                     "hadi_ref", "verdict_record", "verdict_sha256"},
            "note": {"note", "instance", "record"}}[args[0]]
    if set(a) != need or not all(a.values()):
        print(__doc__); sys.exit(2)
    try:
        sys.exit({"build": cmd_build, "pick": cmd_pick, "note": cmd_note}[args[0]](a))
    except (OSError, ValueError, KeyError) as e:
        print(f"AB UNREADABLE: {e}"); sys.exit(2)
