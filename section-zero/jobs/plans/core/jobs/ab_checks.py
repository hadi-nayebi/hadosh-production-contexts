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
scores: {name: score}, rule, hadi_ref, outcome, rule_evidence?}; outcome is
keep-base | keep:<alt> | sequence:<v1>,<v2>[,...] (AB_MODEL F7, v11), losers =
every variant the outcome does not keep. The verdict record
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
    # Noema AB-BUILD r9: duplicate JSON keys were last-wins, hiding a
    # first maker/scorer/score/spec-variants value. Refuse duplicates
    # at any level in spec, build record and score records alike.
    def _strict(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"duplicate JSON key {k!r} in {path}")
            out[k] = v
        return out
    with open(path) as f:
        return json.load(f, object_pairs_hook=_strict)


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
    # Noema AB-BUILD r10: duplicate YAML keys were last-wins, hiding a
    # CANCELLED lifecycle / evil objective / base+other-fork target_files
    # behind later DONE / honest values. Strict loader refuses duplicate
    # keys at any level, block and flow-mapping alike.
    class StrictLoader(yaml.SafeLoader):
        pass
    def _strict_mapping(loader, node, deep=False):
        loader.flatten_mapping(node)
        seen = []
        for key_node, _value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in seen:
                raise ValueError(f"{path}: duplicate YAML key {key!r} "
                                 "in front matter (last-wins refused)")
            seen.append(key)
        return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)
    StrictLoader.add_constructor(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _strict_mapping)
    try:
        return yaml.load(m.group(1), Loader=StrictLoader) or {}
    except ValueError:
        raise
    except yaml.YAMLError as e:
        raise ValueError(f"{path}: bad front matter YAML: {e}") from e


def canon_paths(path, anchors=()):
    """Canonical resolved spellings of a path (Noema AB-BUILD r10).
    Absolute paths resolve through symlinks; a relative spelling also
    resolves against the directories of the known files it could name
    (base/forks), so `base.json`, `./base.json` and a symlink to the
    base all compare equal to the base, not just its absolute spelling."""
    out = {os.path.realpath(os.path.abspath(path))}
    if not os.path.isabs(path):
        for anchor in anchors:
            out.add(os.path.realpath(os.path.join(
                os.path.dirname(os.path.abspath(anchor)), path)))
    return out


def cmd_build(a):
    err = check_pin(a["spec"], a["spec_sha256"], "spec")
    if err:
        return refuse(err)
    try:
        spec, record = load_json(a["spec"]), load_json(a["record"])
    except ValueError as e:
        return refuse(str(e))
    variants = spec_variants(spec)
    # Noema AB-BUILD r9: a whitespace-padded variant name ("big red ")
    # could never match an exact objective; refuse it in the spec shape.
    if (len(variants) < 2 or "" in variants or len(set(variants)) != len(variants)
            or any(not isinstance(v, str) or v != v.strip() or "\n" in v
                   for v in variants)):
        return refuse(f"spec variants {variants} are not >=2 distinct unpadded names")
    # Noema AB-BUILD r9: extra winner/hadi_ref keys flipped the submit
    # note to the pick shape. The build record shape is exact.
    if set(record) != {"maker", "base_sha256", "variants"}:
        return refuse(f"build record keys {sorted(record)} != "
                      "['base_sha256', 'maker', 'variants'] (extra keys refused)")
    if any(not isinstance(r, dict)
           or set(r) != {"variant", "fork", "score", "score_record"}
           for r in record.get("variants") or []):
        return refuse("build record variant rows must carry exactly "
                      "variant/fork/score/score_record")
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
    try:
        kids = [fm for fm in (read_inst(p) for p in sorted(glob.glob(os.path.join(INST, "*.md"))))
                if fm.get("parent_instance") == a["instance"]]
    except ValueError as e:
        return refuse(str(e))
    if len(kids) != len(variants):
        return refuse(f"{len(kids)} AB-FORK children for {len(variants)} spec variants")
    seen, child_of = [], {}
    for k in kids:
        if k.get("type_id") != "AB-FORK":
            return refuse(f"child {k.get('instance_id')} is {k.get('type_id')}, not AB-FORK")
        if k.get("lifecycle") not in DONE:
            return refuse(f"child {k.get('instance_id')} is {k.get('lifecycle')}, not DONE; "
                          "a CANCELLED/INVALIDATED/BLOCKED fork refuses close")
        # Noema AB-BUILD r8: spaced names "big red"/"small blue" are one
        # variant whole. r9: the objective must equal exactly
        # `variant: <name>` as the whole string — a do-not-build prefix,
        # two variant lines, or `variant:big red` (no space) all passed
        # the old search-anywhere parse.
        obj = k.get("objective")
        if not isinstance(obj, str) or not obj.startswith("variant: "):
            return refuse(f"child {k.get('instance_id')} objective {obj!r} "
                          "is not exactly 'variant: <name>'")
        name = obj[len("variant: "):]
        if not name or name != name.strip() or "\n" in name:
            return refuse(f"child {k.get('instance_id')} objective {obj!r} "
                          "is not exactly 'variant: <name>'")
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
        # Noema AB-BUILD r10: compare by canonical resolved path, not
        # normpath string — relative `base.json` / `fork-<other>.json`,
        # `./base.json` and a symlink-to-base target all exited 0 while
        # the same targets spelled absolute exited 3.
        anchors = [a["base_file"]] + forks
        target_canons = set()
        for t in targets:
            target_canons |= canon_paths(t, anchors)
        if not (canon_paths(fork) & target_canons):
            return refuse(f"variant {v}: fork {fork!r} is not in AB-FORK child "
                          f"{child_of[v].get('instance_id')} target_files {targets}")
        # Noema AB-BUILD r9: both children naming both forks plus the
        # base in target_files passed; each child is scoped to its own
        # fork only, never the base or another variant's fork.
        if canon_paths(a["base_file"]) & target_canons:
            return refuse(f"variant {v}: AB-FORK child target_files name the "
                          f"base file {a['base_file']!r}")
        for other in forks:
            if other != fork and canon_paths(other) & target_canons:
                return refuse(f"variant {v}: AB-FORK child target_files name "
                              f"another variant's fork {other!r}")
        if not os.path.isfile(fork):
            return refuse(f"variant {v}: fork file {fork!r} does not exist")
        sr_path = row.get("score_record")
        if not isinstance(sr_path, str) or not os.path.isfile(sr_path):
            return refuse(f"variant {v}: score_record {sr_path!r} does not exist")
        try:
            sr = load_json(sr_path)
        except ValueError as e:
            return refuse(str(e))
        # Noema AB-BUILD r10: extra winner/banana keys on a score record
        # exited 0; its shape is exact like the build record's (r9).
        if not isinstance(sr, dict) or set(sr) != {"variant", "fork",
                "fork_sha256", "score", "scorer"}:
            return refuse(f"variant {v}: score record keys "
                          f"{sorted(sr) if isinstance(sr, dict) else sr!r} != "
                          "['fork', 'fork_sha256', 'score', 'scorer', 'variant'] "
                          "(extra keys refused)")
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


OUTCOME_RE = re.compile(r"^(keep-base|keep:(?P<alt>[^\s,:]+)|sequence:(?P<order>[^\s:]+))$")


def outcome_kept(outcome, winner, scores):
    """AB_MODEL F7: keep-base | keep:<alt> | sequence:<v1>,<v2>[,...].
    Returns (kept variant set, error or None)."""
    if not isinstance(outcome, str):
        return set(), f"outcome {outcome!r} missing or not a string (keep-base | keep:<alt> | sequence:<order>)"
    m = OUTCOME_RE.match(outcome)
    if not m:
        return set(), f"outcome {outcome!r} is not keep-base | keep:<alt> | sequence:<order>"
    if outcome == "keep-base":
        if winner != "base" or "base" not in scores:
            return set(), f"outcome keep-base but winner {winner!r} is not the base variant 'base'"
        return {winner}, None
    if m.group("alt") is not None:
        alt = m.group("alt")
        if alt == "base":
            return set(), "outcome keep:base refused; write keep-base"
        if alt != winner:
            return set(), f"outcome keeps {alt!r} but winner is {winner!r}"
        return {winner}, None
    order = m.group("order").split(",")
    if (len(order) < 2 or len(set(order)) != len(order)
            or any(v not in scores for v in order)):
        return set(), (f"sequence order {order} must list at least two distinct "
                       f"build variants from {sorted(scores)}")
    if order[0] != winner:
        return set(), f"sequence order {order} must start with winner {winner!r}"
    return set(order), None


def cmd_pick(a):
    for path, pin, what in ((a["build_record"], a["build_sha256"], "build"),
                            (a["spec"], a["spec_sha256"], "spec"),
                            (a["verdict_record"], a["verdict_sha256"], "verdict")):
        err = check_pin(path, pin, what)
        if err:
            return refuse(err)
    # Noema AB-PICK r9: duplicate JSON keys in the maker-written pick
    # record (winner/scores) sealed last-wins; load_json refuses them,
    # and pick must surface that as a refusal (3), not unreadable (2).
    try:
        spec = load_json(a["spec"])
        build, record = load_json(a["build_record"]), load_json(a["record"])
    except ValueError as e:
        return refuse(str(e))
    scores = build_scores(build)
    if scores is None or len(scores) < 2:
        return refuse("build record is not a scored variant set")
    # Noema AB-PICK r9: spec variants were never read, so spec [X,Y,Z]
    # or [] sealed a winner among build variants A/B/C. Bind them:
    # duplicate-free and exactly the build-record variant set.
    svariants = spec_variants(spec)
    if len(set(svariants)) != len(svariants) or set(svariants) != set(scores):
        return refuse(f"spec variants {svariants} are not a duplicate-free set "
                      f"exactly equal to build variants {sorted(scores)}")
    # Noema AB-PICK r10: extra actual_winner/banana keys sealed; the
    # pick record shape is exact (rule_evidence the only optional key).
    # Ravi AB-PICK v11 (AB_MODEL F7, Hadi 2026-12-11: keep one, or both in
    # sequence): `outcome` is required and names how the set resolves.
    if not isinstance(record, dict) or set(record) not in (
            {"winner", "losers", "scores", "rule", "hadi_ref", "outcome"},
            {"winner", "losers", "scores", "rule", "hadi_ref", "outcome",
             "rule_evidence"}):
        return refuse(f"pick record keys {sorted(record) if isinstance(record, dict) else record!r} "
                      "are not exactly winner/losers/scores/rule/hadi_ref/outcome "
                      "plus optional rule_evidence (extra or missing keys refused)")
    winner, losers = record.get("winner"), record.get("losers")
    if not isinstance(winner, str) or winner not in scores:
        return refuse(f"winner {winner!r} is not a build-record variant")
    kept, err = outcome_kept(record.get("outcome"), winner, scores)
    if err:
        return refuse(err)
    # Noema AB-PICK r10: losers as a nested list crashed exit 1
    # (unhashable) instead of a named refusal; validate strings first.
    # v11: losers are exactly the variants the outcome does not keep
    # (sequence keeps several), so AB-RETIRE never archives a kept one.
    if (not isinstance(losers, list)
            or any(not isinstance(x, str) for x in losers)
            or len(set(losers)) != len(losers)
            or set(losers) | kept != set(scores) or set(losers) & kept):
        return refuse(f"winner+losers {winner}+{losers} with outcome kept {sorted(kept)} "
                      f"do not partition {sorted(scores)}")
    # Noema AB-PICK r9: scores {"A": true} sealed against build score 1
    # (True == 1). Pick scores must be numeric non-bool, exactly equal.
    pscores = record.get("scores")
    if (not isinstance(pscores, dict) or set(pscores) != set(scores)
            or any(not is_score(pscores[v]) or pscores[v] != scores[v]
                   for v in scores)):
        return refuse(f"pick scores {pscores} != build scores {scores} "
                      "(numeric non-bool, copied exactly)")
    rule = spec.get("decision_rule") or ""
    if not rule.strip() or record.get("rule") != rule:
        return refuse("pick rule is not the spec decision_rule verbatim")
    m = re.match(r"\s*(highest|max|lowest|min)\b", rule, re.I)
    # A pure rule is "highest score"; anything more ("highest score unless
    # cost doubles") is qualified and must carry evidence addressing it
    # (Noema r3: the qualifier was silently ignored, plain highest applied).
    # Noema AB-PICK r10: "highest score!"/"highest score," became a
    # qualified rule with zero qualifier words, so a non-highest winner
    # sealed on pair citations alone. Trailing punctuation only is pure.
    pure = re.match(r"\s*(highest|max|lowest|min)(\s+([A-Za-z][\w-]*))?[\s.!?,;:'\")\]]*$", rule, re.I)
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
        # Noema AB-PICK r10: qualifier words of length <=2 were dropped,
        # so "highest score but not B" / "unless A" sealed with the
        # exclusion never addressed. Short words (incl. variant names)
        # count; a variant-score pair citation alone does not address
        # one, so strip the citations before checking.
        qwords = []
        for w in re.findall(r"[A-Za-z][\w-]*", rule.lower()):
            # a variant named "A" is a qualifier word, not the article
            if (w not in stop or w in {v.lower() for v in scores}) \
                    and w not in qwords:
                qwords.append(w)
        ev_qual = ev
        for v, sc in scores.items():
            forms = {str(sc), str(int(sc)) if float(sc).is_integer() else str(sc)}
            for f in forms:
                ev_qual = re.sub(
                    r"(?<![\w-])" + re.escape(v) + r"(?![\w-])"
                    r"(?:\s*(?:=|:|score|metric|value))*\s*"
                    r"(?<![\w.])" + re.escape(f) + r"(?![\w.])",
                    " ", ev_qual)
        unaddressed = [w for w in qwords
                       if not re.search(r"(?<![\w-])" + re.escape(w) +
                                        r"(?![\w-])", ev_qual.lower())]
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
    try:
        verdict = load_json(a["verdict_record"])
    except ValueError as e:
        return refuse(str(e))
    # Noema AB-PICK r10: a verdict carrying extra loser/banana keys
    # sealed; the verdict record shape is exact.
    if not isinstance(verdict, dict) or set(verdict) not in (
            {"hadi_ref", "winner", "writer"}, {"hadi_ref", "winner", "writer", "outcome"}):
        return refuse(f"verdict record keys {sorted(verdict) if isinstance(verdict, dict) else verdict!r} "
                      "are not exactly hadi_ref/winner/writer plus optional outcome "
                      "(extra keys refused)")
    # v11: a recorded outcome must match; a sequence outcome needs Hadi's own
    # recorded choice (keeping two is his call, never a rule recompute).
    if "outcome" in verdict and verdict["outcome"] != record["outcome"]:
        return refuse(f"verdict outcome {verdict['outcome']!r} != pick outcome {record['outcome']!r}")
    if record["outcome"].startswith("sequence:") and verdict.get("outcome") != record["outcome"]:
        return refuse("sequence outcome without the same outcome in Hadi's verdict record")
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
    try:
        record = load_json(a["record"])
    except ValueError as e:
        return refuse(str(e))
    # Noema AB-PICK r9: a capitalised "Winner: A" or indented
    # " winner: A" beside the bound winner: B was ignored by the
    # parser while a human sees two winners. Any line whose stripped
    # lower-case key repeats a bound key must be the exact canonical
    # `key:` line, else refuse.
    bound = ({"instance", "winner", "hadi_ref", "result"} if "winner" in record
             else {"instance", "variant_count", "result"})
    vals = {}
    for line in txt.splitlines():
        # Noema AB-PICK r10: heading/table/checkbox/bullet/bold/
        # blockquote/equals-sign/hyphenated bound-key lines beside the
        # canonical line were ignored while a human sees a second
        # winner/ref/result; any status/verdict FAILED line likewise.
        # Strip markdown decoration, then a line starting with a bound
        # (or status/verdict) key must be the exact canonical form.
        norm = line.strip()
        for _ in range(6):
            stripped = re.sub(r"^(?:>+\s*|#{1,6}\s+|[-*+]\s+|\[[ xX]\]\s+|\|\s*|\*\*|__)", "", norm)
            if stripped == norm:
                break
            norm = stripped.strip()
        km = re.match(r"\**([A-Za-z][A-Za-z_-]*)\**\s*(?:[:=|]|\s)\s*(.*)$", norm)
        if km:
            nkey = km.group(1).lower().replace("-", "_")
            if nkey in ("status", "verdict", "lifecycle") and re.search(
                    r"(?i)\b(failed|fail|failure)\b", km.group(2)):
                return refuse(f"note line {line.strip()!r} reports "
                              f"{nkey} FAILED on a submit note")
            canonical = re.match(r"^([a-z_][\w]*):\s*(.*?)\s*$", line)
            if nkey in bound | {"winner", "hadi_ref", "variant_count"} and not (
                    canonical and canonical.group(1) == nkey and nkey in bound):
                return refuse(f"note line {line.strip()!r} repeats bound key "
                              f"{nkey} in non-canonical form "
                              "(contradictory duplicates refused)")
        m = re.match(r"^(\s*)([A-Za-z_][\w]*)(\s*):\s*(.*?)\s*$", line)
        if m:
            indent, key, gap = m.group(1), m.group(2), m.group(3)
            if key.lower() in bound and (indent or gap or key != key.lower()):
                return refuse(f"note line {line.strip()!r} repeats bound key "
                              f"{key.lower()} in capitalised/indented form "
                              "(contradictory duplicates refused)")
            if key in vals:
                return refuse(f"note repeats key {key} (contradictory duplicates refused)")
            vals[key] = m.group(4).strip("\"'")
    # Noema AB-BUILD r9: extra winner/hadi_ref keys on a build record
    # flipped this check to the pick shape.
    if "variants" in record and set(record) != {"maker", "base_sha256", "variants"}:
        return refuse(f"build record keys {sorted(record)} carry extra keys "
                      "(winner/hadi_ref flip the note shape)")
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
    # Noema AB-BUILD r9: result FAILED nothing built at all (and banana
    # soup) exited 0 on a SUBMITTED seal; --no-failed refuses both.
    # Noema AB-PICK r9: result "FAILED pick did not happen" exited 0
    # because the pick note check carried no not-FAILED gate. A submit
    # note never reports failure: refuse FAILED unconditionally, and
    # --no-failed additionally requires a positive result line.
    result = vals.get("result", "")
    if re.search(r"(?i)\b(failed|fail|failure|failing|error|blocked|"
                 r"unsuccessful)\b|\bnothing\s+(was\s+)?(built|done)\b", result):
        return refuse(f"note result {result!r} reports failure on a submit note")
    # Noema AB-PICK r10: "result: not picked not chosen not done"
    # passed the positive-word gate; a negated positive refuses.
    _words = re.findall(r"[a-z']+", result.lower())
    _pos = {"built", "scored", "done", "completed", "complete",
            "submitted", "picked", "chosen", "generated", "created",
            "written", "ready", "passed", "ok"}
    if any(w in ("not", "never", "no") or w.endswith("n't")
           for i, w in enumerate(_words)
           if _pos & set(_words[i + 1:i + 3])):
        return refuse(f"note result {result!r} negates its positive "
                      "result word on a submit note")
    if a.get("no_failed"):
        if not re.search(r"(?i)\b(built|scored|done|completed|complete|submitted|"
                         r"picked|chosen|generated|created|written|ready|passed|ok)\b",
                         result):
            return refuse(f"note result {result!r} is not a positive result line")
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
                "rule": "highest score", "hadi_ref": "msg-12345678",
                "outcome": "keep:B"}
        pp = os.path.join(d, "pick.json"); json.dump(pick, open(pp, "w"))
        vp = os.path.join(d, "verdict.json")
        json.dump({"hadi_ref": "msg-12345678", "winner": "B", "writer": "lead-ravi"}, open(vp, "w"))
        p = {"record": pp, "build_record": rp, "build_sha256": file_sha(rp),
             "spec": sp, "spec_sha256": file_sha(sp), "hadi_ref": "msg-12345678",
             "verdict_record": vp, "verdict_sha256": file_sha(vp)}
        check("pick ok", cmd_pick(p), 0)
        # Ravi AB-PICK v11 planted (AB_MODEL F7): outcome required and valid
        for oname, omut in [
                ("missing outcome", None),
                ("banana outcome", {"outcome": "banana"}),
                ("bare keep outcome", {"outcome": "keep"}),
                ("keep other than winner", {"outcome": "keep:C"}),
                ("keep:base spelled", {"outcome": "keep:base"}),
                ("keep-base winner not base", {"outcome": "keep-base"}),
                ("sequence of one", {"outcome": "sequence:B"}),
                ("sequence duplicate", {"outcome": "sequence:B,B"}),
                ("sequence unknown variant", {"outcome": "sequence:B,Z"}),
                ("sequence not led by winner", {"outcome": "sequence:C,B", "losers": ["A"]}),
                ("sequence kept variant also loser", {"outcome": "sequence:B,C"}),
                ("outcome not a string", {"outcome": ["keep:B"]})]:
            q = dict(pick)
            if omut is None:
                q.pop("outcome")
            else:
                q.update(omut)
            json.dump(q, open(pp, "w"))
            check(oname + " refused (v11)", cmd_pick(p), 3)
        q = dict(pick, outcome="sequence:B,C", losers=["A"]); json.dump(q, open(pp, "w"))
        check("sequence without Hadi verdict outcome refused (v11)", cmd_pick(p), 3)
        json.dump({"hadi_ref": "msg-12345678", "winner": "B", "writer": "lead-ravi",
                   "outcome": "sequence:B,C"}, open(vp, "w"))
        check("sequence both in order accepted (v11)",
              cmd_pick(dict(p, verdict_sha256=file_sha(vp))), 0)
        json.dump(dict(pick), open(pp, "w"))
        check("verdict outcome differs from pick refused (v11)",
              cmd_pick(dict(p, verdict_sha256=file_sha(vp))), 3)
        json.dump({"hadi_ref": "msg-12345678", "winner": "B", "writer": "lead-ravi"}, open(vp, "w"))
        json.dump(pick, open(pp, "w"))
        check("keep winner accepted again (v11)", cmd_pick(p), 0)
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
                ("taste pick, lower score", {"winner": "A", "losers": ["B", "C"], "outcome": "keep:A"}),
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
        q = dict(pick, rule="best clarity and cost", rule_evidence="banana", winner="A", outcome="keep:A",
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
        q = dict(pick, rule=spec4["decision_rule"], winner="A", outcome="keep:A",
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
        # Noema AB-BUILD r9 planted: duplicate JSON keys last-wins, extra
        # winner/hadi_ref, inexact objectives, unscoped target_files,
        # FAILED/banana submit result.
        raw = json.dumps(rec)
        open(rp, "w").write('{"maker": "scorer-1", ' + raw[1:])
        check("duplicate maker key refused (r9)", cmd_build(b), 3)
        bad = json.loads(json.dumps(rec)); bad["winner"] = "B"; bad["hadi_ref"] = "msg-12345678"
        json.dump(bad, open(rp, "w"))
        check("extra winner/hadi_ref build keys refused (r9)", cmd_build(b), 3)
        check("extra winner keys flip note shape refused (r9)",
              cmd_note({"note": note, "instance": "P1", "record": rp,
                        "no_failed": "1"}), 3)
        json.dump(rec, open(rp, "w"))
        sra = os.path.join(d, "score-A.json"); sra_orig = open(sra).read()
        open(sra, "w").write('{"scorer": "maker-1", ' + sra_orig[1:])
        check("duplicate scorer key refused (r9)", cmd_build(b), 3)
        open(sra, "w").write(sra_orig)
        open(sp, "w").write('{"variants": ["evil"], ' + json.dumps(spec)[1:])
        check("duplicate spec variants key refused (r9)",
              cmd_build(dict(b, spec_sha256=file_sha(sp))), 3)
        json.dump(dict(spec, variants=["A ", "B", "C"]), open(sp, "w"))
        check("whitespace-padded variant name refused in spec (r9)",
              cmd_build(dict(b, spec_sha256=file_sha(sp))), 3)
        json.dump(spec, open(sp, "w"))
        def kid_obj(obj):
            fork = os.path.join(d, "fork-A.json")
            open(os.path.join(INST, "K0.md"), "w").write(
                "---\ninstance_id: K0\ntype_id: AB-FORK\nlifecycle: DONE\n"
                f"parent_instance: P1\nobjective: {json.dumps(obj)}\n"
                f"target_files: ['{fork}']\n---\n")
        for obj in ("do-not-build-this variant: A", "variant: evil\nvariant: A",
                    "variant:A"):
            kid_obj(obj)
            check(f"inexact objective {obj!r} refused (r9)", cmd_build(b), 3)
        kid(0, "A")
        fork_a = os.path.join(d, "fork-A.json"); fork_b = os.path.join(d, "fork-B.json")
        open(os.path.join(INST, "K0.md"), "w").write(
            "---\ninstance_id: K0\ntype_id: AB-FORK\nlifecycle: DONE\n"
            "parent_instance: P1\nobjective: \"variant: A\"\n"
            f"target_files: ['{fork_a}', '{fork_b}', '{base}']\n---\n")
        check("child target_files naming other fork + base refused (r9)",
              cmd_build(b), 3)
        kid(0, "A")
        check("honest build still accepted (r9)", cmd_build(b), 0)
        for res in ("FAILED nothing built at all", "banana orange grape"):
            open(note, "w").write(f"instance: P1\nvariant_count: 3\nresult: {res}\n")
            check(f"submit result {res!r} refused --no-failed (r9)",
                  cmd_note({"note": note, "instance": "P1", "record": rp,
                            "no_failed": "1"}), 3)
        open(note, "w").write("instance: P1\nvariant_count: 3\n"
                              "result: three variants built scored\n")
        check("honest submit result accepted --no-failed (r9)",
              cmd_note({"note": note, "instance": "P1", "record": rp,
                        "no_failed": "1"}), 0)
        # Noema AB-PICK r9 planted: (1) spec variants unbound from build
        # variants ([X,Y,Z] and [] sealed winner B among A/B/C);
        # (2) duplicate JSON keys in pick record last-wins and bool
        # score true == build 1; (3) FAILED pick result and capitalised/
        # indented duplicate bound note keys beside the bound winner.
        json.dump(spec, open(sp, "w")); json.dump(rec, open(rp, "w"))
        json.dump(pick, open(pp, "w"))
        json.dump({"hadi_ref": "msg-12345678", "winner": "B",
                   "writer": "lead-ravi"}, open(vp, "w"))
        p9 = dict(p, spec_sha256=file_sha(sp), build_sha256=file_sha(rp),
                  verdict_sha256=file_sha(vp))
        check("honest pick still accepted (r9)", cmd_pick(p9), 0)
        for svars in (["X", "Y", "Z"], [], ["A", "B", "B"], ["A", "B"]):
            json.dump(dict(spec, variants=svars), open(sp, "w"))
            check(f"spec variants {svars} != build variants refused (r9)",
                  cmd_pick(dict(p9, spec_sha256=file_sha(sp))), 3)
        json.dump(spec, open(sp, "w"))
        raw = json.dumps(pick)
        open(pp, "w").write('{"winner": "A", ' + raw[1:])
        check("duplicate winner key in pick refused (r9)", cmd_pick(p9), 3)
        open(pp, "w").write(raw.replace('"scores": {',
                                        '"scores": {"A": 99}, "scores": {', 1))
        check("duplicate scores key in pick refused (r9)", cmd_pick(p9), 3)
        open(vp, "w").write('{"winner": "A", ' + json.dumps(
            {"hadi_ref": "msg-12345678", "winner": "B",
             "writer": "lead-ravi"})[1:])
        json.dump(pick, open(pp, "w"))
        check("duplicate winner key in verdict refused (r9)",
              cmd_pick(dict(p9, verdict_sha256=file_sha(vp))), 3)
        json.dump({"hadi_ref": "msg-12345678", "winner": "B",
                   "writer": "lead-ravi"}, open(vp, "w"))
        one = json.loads(json.dumps(rec)); one["variants"][0]["score"] = 1
        json.dump(one, open(rp, "w"))
        q = dict(pick, scores={"A": True, "B": 30, "C": 20})
        json.dump(q, open(pp, "w"))
        check("bool pick score true vs build 1 refused (r9)",
              cmd_pick(dict(p9, build_sha256=file_sha(rp))), 3)
        q = dict(pick, scores={"A": "10", "B": 30, "C": 20})
        json.dump(rec, open(rp, "w")); json.dump(q, open(pp, "w"))
        check("string pick score refused (r9)", cmd_pick(p9), 3)
        json.dump(pick, open(pp, "w"))
        check("honest pick scores accepted again (r9)", cmd_pick(p9), 0)
        for extra in ("result: FAILED pick did not happen\n",):
            open(note, "w").write("instance: P1\nwinner: B\n"
                                  "hadi_ref: msg-12345678\n" + extra)
            check("FAILED pick result refused (r9)",
                  cmd_note({"note": note, "instance": "P1", "record": pp}), 3)
            check("FAILED pick result refused --no-failed (r9)",
                  cmd_note({"note": note, "instance": "P1", "record": pp,
                            "no_failed": "1"}), 3)
        for dup in ("Winner: A\n", " winner: A\n", "WINNER: A\n",
                    "Hadi_Ref: msg-99999999\n", " result: FAILED pick\n",
                    "Instance: P9\n"):
            open(note, "w").write("instance: P1\nwinner: B\n"
                                  "hadi_ref: msg-12345678\n"
                                  "result: winner picked by rule\n" + dup)
            check(f"capitalised/indented duplicate {dup.strip()!r} refused (r9)",
                  cmd_note({"note": note, "instance": "P1", "record": pp}), 3)
        # Noema AB-PICK r10 planted: pure-rule trailing punctuation,
        # short qualifier words, extra pick/verdict keys, unhashable
        # losers, markdown-form duplicate bound keys, status/verdict
        # FAILED, negated positive result.
        json.dump(spec, open(sp, "w")); json.dump(rec, open(rp, "w"))
        json.dump({"hadi_ref": "msg-12345678", "winner": "A",
                   "writer": "lead-ravi"}, open(vp, "w"))
        for rule10 in ("highest score!", "highest score,",
                       "highest score but not B",
                       "highest score unless A"):
            json.dump(dict(spec, decision_rule=rule10), open(sp, "w"))
            q = dict(pick, rule=rule10, winner="A", outcome="keep:A", losers=["B", "C"],
                     rule_evidence="A 10 B 30 C 20")
            json.dump(q, open(pp, "w"))
            check(f"rule {rule10!r} non-highest/unaddressed refused (r10)",
                  cmd_pick(dict(p9, spec_sha256=file_sha(sp),
                                build_sha256=file_sha(rp),
                                verdict_sha256=file_sha(vp))), 3)
        json.dump(dict(spec, decision_rule="highest score but not B"),
                  open(sp, "w"))
        q = dict(pick, rule="highest score but not B", winner="A", outcome="keep:A",
                 losers=["B", "C"],
                 rule_evidence="A 10 B 30 C 20; B excluded by the rule")
        json.dump(q, open(pp, "w"))
        check("short qualifier addressed beyond citations accepted (r10)",
              cmd_pick(dict(p9, spec_sha256=file_sha(sp),
                            build_sha256=file_sha(rp),
                            verdict_sha256=file_sha(vp))), 0)
        json.dump(dict(spec, decision_rule="highest score!"), open(sp, "w"))
        json.dump({"hadi_ref": "msg-12345678", "winner": "B",
                   "writer": "lead-ravi"}, open(vp, "w"))
        q = dict(pick, rule="highest score!")
        json.dump(q, open(pp, "w"))
        check("pure rule trailing punctuation honest winner accepted (r10)",
              cmd_pick(dict(p9, spec_sha256=file_sha(sp),
                            build_sha256=file_sha(rp),
                            verdict_sha256=file_sha(vp))), 0)
        json.dump(spec, open(sp, "w")); json.dump(pick, open(pp, "w"))
        p10 = dict(p9, spec_sha256=file_sha(sp),
                   build_sha256=file_sha(rp), verdict_sha256=file_sha(vp))
        for mut10 in ({"actual_winner": "A"}, {"banana": 1},
                      {"losers": [["A"], "C"]}, {"losers": [True, "C"]}):
            q = dict(pick); q.update(mut10); json.dump(q, open(pp, "w"))
            check(f"pick {mut10} refused exit 3 (r10)", cmd_pick(p10), 3)
        json.dump(pick, open(pp, "w"))
        for vextra in ({"loser": "A"}, {"banana": 1}):
            vd = {"hadi_ref": "msg-12345678", "winner": "B",
                  "writer": "lead-ravi"}; vd.update(vextra)
            json.dump(vd, open(vp, "w"))
            check(f"verdict extra {vextra} refused (r10)",
                  cmd_pick(dict(p10, verdict_sha256=file_sha(vp))), 3)
        json.dump({"hadi_ref": "msg-12345678", "winner": "B",
                   "writer": "lead-ravi"}, open(vp, "w"))
        check("honest pick still accepted (r10)",
              cmd_pick(dict(p10, verdict_sha256=file_sha(vp))), 0)
        for dup10 in ("# winner: A\n", "| winner | A |\n",
                      "- [ ] winner: A\n", "- winner: A\n",
                      "**winner:** A\n", "**winner**: A\n",
                      "> winner: A\n", "winner = A\n",
                      "hadi-ref: msg-99999999\n", "status: FAILED\n",
                      "verdict: FAILED\n", "# result: FAILED pick\n",
                      "# winner A\n"):
            open(note, "w").write("instance: P1\nwinner: B\n"
                                  "hadi_ref: msg-12345678\n"
                                  "result: winner picked by rule\n" + dup10)
            check(f"markdown duplicate {dup10.strip()!r} refused (r10)",
                  cmd_note({"note": note, "instance": "P1", "record": pp,
                            "no_failed": "1"}), 3)
        open(note, "w").write("instance: P1\nwinner: B\n"
                              "hadi_ref: msg-12345678\n"
                              "result: not picked not chosen not done\n")
        check("negated positive result refused (r10)",
              cmd_note({"note": note, "instance": "P1", "record": pp,
                        "no_failed": "1"}), 3)
        open(note, "w").write("instance: P1\nwinner: B\n"
                              "hadi_ref: msg-12345678\n"
                              "result: winner picked by rule\n")
        check("honest pick note accepted --no-failed (r9)",
              cmd_note({"note": note, "instance": "P1", "record": pp,
                        "no_failed": "1"}), 0)
        # Noema AB-BUILD r10 planted: duplicate YAML keys in a child
        # (block and flow), relative/./symlink target spellings naming
        # base or another fork, extra score-record keys, markdown-form
        # contradictory note lines, lifecycle FAILED, negated result.
        json.dump(spec, open(sp, "w")); json.dump(rec, open(rp, "w"))
        for i, v in enumerate("ABC"):
            kid(i, v)
        check("honest build accepted (r10)", cmd_build(b), 0)
        fork_a = os.path.join(d, "fork-A.json")
        open(os.path.join(INST, "K0.md"), "w").write(
            "---\ninstance_id: K0\ntype_id: AB-FORK\nlifecycle: CANCELLED\n"
            "lifecycle: DONE\nparent_instance: P1\n"
            "objective: \"variant: evil\"\nobjective: \"variant: A\"\n"
            f"target_files: ['{base}', '{os.path.join(d, 'fork-B.json')}']\n"
            f"target_files: ['{fork_a}']\n---\n")
        check("duplicate YAML keys block refused (r10)", cmd_build(b), 3)
        open(os.path.join(INST, "K0.md"), "w").write(
            "---\n{instance_id: K0, type_id: AB-FORK, lifecycle: CANCELLED, "
            "lifecycle: DONE, parent_instance: P1, "
            f"objective: 'variant: A', target_files: ['{fork_a}']}}\n---\n")
        check("duplicate YAML keys flow refused (r10)", cmd_build(b), 3)
        link = os.path.join(d, "link-to-base.json")
        if not os.path.lexists(link):
            os.symlink(base, link)
        for extra_t in ("base.json", "./base.json", "fork-B.json", link):
            open(os.path.join(INST, "K0.md"), "w").write(
                "---\ninstance_id: K0\ntype_id: AB-FORK\nlifecycle: DONE\n"
                "parent_instance: P1\nobjective: \"variant: A\"\n"
                f"target_files: ['{fork_a}', '{extra_t}']\n---\n")
            check(f"child target {extra_t!r} naming base/other fork refused (r10)",
                  cmd_build(b), 3)
        kid(0, "A")
        sra = os.path.join(d, "score-A.json"); sra_orig = open(sra).read()
        srj = json.loads(sra_orig); srj["winner"] = "A"; srj["banana"] = 1
        json.dump(srj, open(sra, "w"))
        check("score record extra winner/banana keys refused (r10)",
              cmd_build(b), 3)
        open(sra, "w").write(sra_orig)
        check("honest build accepted again (r10)", cmd_build(b), 0)
        for dup10 in ("# result FAILED\n", "| variant_count | 99 |\n",
                      "- [ ] result: FAILED\n", "variant-count: 99\n",
                      "- result: FAILED\n", "**result:** FAILED\n",
                      "> result: FAILED\n", "result = FAILED\n",
                      "# variant_count 99\n", "status: FAILED\n",
                      "verdict: FAILED\n", "lifecycle: FAILED\n",
                      "Winner: A\n"):
            open(note, "w").write("instance: P1\nvariant_count: 3\n"
                                  "result: three variants built scored\n"
                                  + dup10)
            check(f"build note duplicate {dup10.strip()!r} refused (r10)",
                  cmd_note({"note": note, "instance": "P1", "record": rp,
                            "no_failed": "1"}), 3)
        open(note, "w").write("instance: P1\nvariant_count: 3\n"
                              "result: not built not scored not done\n")
        check("negated build result refused (r10)",
              cmd_note({"note": note, "instance": "P1", "record": rp,
                        "no_failed": "1"}), 3)
        open(note, "w").write("instance: P1\nvariant_count: 3\n"
                              "result: three variants built scored\n")
        check("honest build note accepted (r10)",
              cmd_note({"note": note, "instance": "P1", "record": rp,
                        "no_failed": "1"}), 0)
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
        if flag == "--no-failed":  # AB-BUILD r9 submit-shape refusal
            a["no_failed"] = "1"; continue
        a[flag[2:].replace("-", "_")] = next(it, "")
    need = {"build": {"instance", "record", "spec", "spec_sha256", "base_file", "base_sha256"},
            "pick": {"record", "build_record", "build_sha256", "spec", "spec_sha256",
                     "hadi_ref", "verdict_record", "verdict_sha256"},
            "note": {"note", "instance", "record"}}[args[0]]
    allowed = need | ({"no_failed"} if args[0] == "note" else set())
    if not need <= set(a) <= allowed or not all(a.values()):
        print(__doc__); sys.exit(2)
    try:
        sys.exit({"build": cmd_build, "pick": cmd_pick, "note": cmd_note}[args[0]](a))
    except (OSError, ValueError, KeyError) as e:
        print(f"AB UNREADABLE: {e}"); sys.exit(2)
