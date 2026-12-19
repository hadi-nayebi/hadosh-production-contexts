#!/usr/bin/env python3
"""Mirror-completeness gate (objquest23, mirror-lag route hole).

batch_gate.py validate() is the Noema-route landing gate; Ravi's
jobcommit.py mirrors a named subset by enumeration (rules 15-21:
pipeline/workclaim/note-action/expiry/registry/consumer). Every new rule
added to batch_gate is a hole in jobcommit until someone enumerates
it there -- rule 19 sat unmirrored while a registry clobber through
jobcommit returned [] (planted objquest23), and the rule-18 plant
carrier exemption drifted the other way (batch_gate exempted only
itself, jobcommit excluded both carriers, so Noema's route refused
to land jobcommit.py at all).

This checker binds the pair: every REQUIRED mirror function must be
called from jobcommit as bg.<fn>(...), must exist in batch_gate
validate(), and the expiry plant-carrier exemption set must match
on both sides. Consumer wiring into pipeline.py --check is owed
the pipeline claim holder.

Exit 0 pass, 1 refuse (named), 2 usage.
"""
import ast
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
REQUIRED = ("pipeline_errs", "workclaim_errs", "note_action_errs",
            "expiry_errs", "registry_errs", "consumer_errs",
            "pin_landed_errs", "side_review_errs",
            "ledger_quote_errs", "estimated_errs",
            "dead_end_errs", "new_mint_errs", "deadline_errs",
            "kind_errs", "list_mark_errs", "context_pack_errs",
            "evidence_panel_errs", "note_claim_errs",
            "target_existence_errs", "skill_pin_errs",  # rules 40/41 n-3203/n-3204
            "cross_review_errs")  # rule 37 n-3168, merged TLDR-1554c
# rule 34 sprint0619; rule 35 n-3141; rules 27/28/29/30/32/33/36/38/39
# wired + classified sprint1532 (mirror_check was RED unclassified)
# Validate rules covered on the jobcommit route by its bg.validate(...)
# call rather than an explicit bg.<fn>(...) mirror with shaped inputs.
# watchdog0103: REQUIRED was hand-enumerated, so a NEW validate rule
# (planted newrule_errs) passed this checker silently -- the exact
# mirror-lag class one level up. Every validate *_errs call must now
# be classified REQUIRED or LOCAL_ONLY; unclassified refuses, forcing
# the mirror decision to be recorded when the rule lands.
LOCAL_ONLY = ("claim_errs", "lifecycle_errs", "result_freshness_errs",
              "mint_reset_errs", "resp_bind_errs", "role_claim_errs",
              "experience_errs", "stamp_errs")  # rules 23/24/26 n-2422: bg.validate in jobcommit, role-claim filter + existing_contents wired sprint0352
CARRIERS = ("batch_gate.py", "jobcommit.py")


def _parse(text):
    # objquest143: regex bound comments/strings/dead branches as wiring
    # [mirror-comment-wiring] -- a commented-out bg.registry_errs( or a
    # string literal naming it certified the route mirrored. Parse AST:
    # only real Call nodes count, and constant-False branches are dead.
    try:
        return ast.parse(text)
    except (SyntaxError, ValueError):
        return None


def _live_nodes(tree):
    stack = [tree]
    while stack:
        node = stack.pop()
        yield node
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.While)) and \
                    isinstance(child.test, ast.Constant) and \
                    not child.test.value:
                # dead body never runs; its else-branch still can
                stack.extend(child.orelse if isinstance(child, ast.If)
                             else [])
                continue
            stack.append(child)


def _func(tree, name):
    if tree is None:
        return None
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                and node.name == name:
            return node
    return None


def _validate_calls(text):
    fn = _func(_parse(text), "validate")
    if fn is None:
        return None
    calls = set()
    for node in _live_nodes(fn):
        if isinstance(node, ast.AugAssign) and \
                isinstance(node.value, ast.Call) and \
                isinstance(node.value.func, ast.Name) and \
                node.value.func.id.endswith("_errs"):
            calls.add(node.value.func.id)
    return calls


def _bg_calls(text):
    tree = _parse(text)
    if tree is None:
        return None
    return {node.func.attr for node in _live_nodes(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "bg"}


def _exempt_carriers_batch(text):
    fn = _func(_parse(text), "expiry_errs")
    if fn is None:
        return None
    found = set()
    for node in _live_nodes(fn):
        if isinstance(node, ast.Call) and \
                isinstance(node.func, ast.Attribute) and \
                node.func.attr == "endswith":
            for arg in node.args:
                if isinstance(arg, ast.Constant) and \
                        isinstance(arg.value, str):
                    found.update(c for c in CARRIERS
                                 if arg.value.endswith(c))
    return found


def _exempt_carriers_jobcommit(text):
    tree = _parse(text)
    if tree is None:
        return None
    for node in _live_nodes(tree):
        targets = node.targets if isinstance(node, ast.Assign) else \
            [node.target] if isinstance(node, ast.AnnAssign) else []
        if any(isinstance(t, ast.Name) and t.id == "_pys"
               for t in targets):
            return {c for sub in _live_nodes(node)
                    if isinstance(sub, ast.Constant)
                    and isinstance(sub.value, str)
                    for c in CARRIERS if c in sub.value}
    return None


def verdict(batch_text, jobcommit_text):
    errs = []
    calls = _validate_calls(batch_text)
    if calls is None:
        return 1, "REFUSED batch_gate validate() not found (mirror unproven)"
    wired = _bg_calls(jobcommit_text)
    if wired is None:
        return 1, "REFUSED jobcommit does not parse (mirror unproven)"
    for fn in REQUIRED:
        if fn not in calls:
            errs.append(f"{fn} not in batch_gate validate() (required mirror list stale)")
        if fn not in wired:
            errs.append(f"{fn} not wired in jobcommit (bg.{fn}( absent; route hole)")
    for fn in sorted(calls - set(REQUIRED) - set(LOCAL_ONLY)):
        errs.append(f"{fn} in batch_gate validate() but unclassified in "
                    f"mirror_check (add to REQUIRED with jobcommit wiring, "
                    f"or LOCAL_ONLY if bg.validate covers it; mirror-lag)")
    for fn in LOCAL_ONLY:
        if fn not in calls:
            errs.append(f"{fn} in LOCAL_ONLY but not in batch_gate validate() "
                        f"(local-only list stale)")
    if LOCAL_ONLY and "validate" not in wired:
        errs.append("LOCAL_ONLY rules claimed covered by bg.validate(...) "
                    "but jobcommit never calls it (route hole)")
    b_ex = _exempt_carriers_batch(batch_text)
    j_ex = _exempt_carriers_jobcommit(jobcommit_text)
    if b_ex is None or j_ex is None:
        errs.append("expiry exemption set unparseable on one side (mirror unproven)")
    elif b_ex != j_ex:
        errs.append(f"expiry plant-carrier exemption drift: batch_gate {sorted(b_ex)} "
                    f"vs jobcommit {sorted(j_ex)}")
    if errs:
        return 1, "REFUSED " + "; ".join(errs)
    return 0, (f"mirror ok: rules 15-21 wired both routes {list(REQUIRED)}; "
               f"expiry carriers {sorted(b_ex)}")


def selftest():
    batch = (
        "def validate(paths):\n    errs = []\n"
        + "".join(f"    errs += {fn}(paths)\n" for fn in REQUIRED + LOCAL_ONLY)
        + "    return errs\n"
        "def expiry_errs(paths):\n"
        "    if p.endswith(\"batch_gate.py\") or p.endswith(\"jobcommit.py\"):\n"
        "        continue\n")
    job = ("_pys = [r for r in rels if r not in "
           "('context/jobcommit.py', 'core/jobs/batch_gate.py')]\n"
           + "".join(f"mirror_errs += bg.{fn}(manifest)\n" for fn in REQUIRED)
           + "errs = bg.validate(manifest, pool, contents)\n")
    cases = [
        ("honest pass", verdict(batch, job)[0] == 0),
        ("missing wiring refuse",
         verdict(batch, job.replace("bg.registry_errs(", "bg.other("))[0] == 1),
        ("stale required refuse",
         verdict(batch.replace("errs += registry_errs(paths)\n", ""), job)[0] == 1),
        ("exemption drift refuse",
         verdict(batch.replace(' or p.endswith("jobcommit.py")', ""), job)[0] == 1),
        ("no validate refuse", verdict("x = 1\n", job)[0] == 1),
        ("unclassified new rule refuse",
         verdict(batch.replace("    return errs\n",
                               "    errs += newrule_errs(paths)\n    return errs\n"),
                 job)[0] == 1),
        ("local-only without bg.validate refuse",
         verdict(batch, job.replace("bg.validate(", "bg.other("))[0] == 1),
        ("stale local-only refuse",
         verdict(batch.replace("    errs += resp_bind_errs(paths)\n", ""),
                 job)[0] == 1),
        ("comment wiring refuse",
         verdict(batch, job.replace(
             "mirror_errs += bg.registry_errs(manifest)",
             "# mirror_errs += bg.registry_errs(manifest)"))[0] == 1),
        ("string wiring refuse",
         verdict(batch, job.replace(
             "mirror_errs += bg.registry_errs(manifest)",
             'X = "bg.registry_errs("'))[0] == 1),
        ("dead-branch wiring refuse",
         verdict(batch, job.replace(
             "mirror_errs += bg.registry_errs(manifest)",
             "if False:\n    mirror_errs += bg.registry_errs(manifest)"))[0] == 1),
        ("comment validate call refuse",
         verdict(batch.replace("    errs += registry_errs(paths)\n",
                               "    # errs += registry_errs(paths)\n"),
                 job)[0] == 1),
        ("comment bg.validate refuse",
         verdict(batch, job.replace("errs = bg.validate(",
                                    "# errs = bg.validate("))[0] == 1),
        ("unparseable jobcommit refuse",
         verdict(batch, "def broken(:\n")[0] == 1),
        ("cli selftest extra usage", main(["--selftest", "extra"]) == 2),
        ("cli unknown usage", main(["--nope"]) == 2),
    ]
    bad = [n for n, ok in cases if not ok]
    print(f"mirror_check selftest {len(cases) - len(bad)}/{len(cases)}"
          + (f" FAIL {bad}" if bad else " PASS"))
    return 1 if bad else 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if argv:
        print("usage: mirror_check.py [--selftest]")
        return 2
    try:
        batch = open(os.path.join(PLANS, "core", "jobs", "batch_gate.py"),
                     encoding="utf-8").read()
        job = open(os.path.join(PLANS, "context", "jobcommit.py"),
                   encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"REFUSED mirror inputs unreadable: {e}")
        return 1
    code, msg = verdict(batch, job)
    print(msg)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
