#!/usr/bin/env python3
"""isolation_check — id-addressed before/after diff (D20 ISOLATION, wake0308).

A compartment-writing job claims "nothing outside my compartment changed".
Final-state checks cannot prove that (wake0253 plant: UNIT-FILL-PDF v8
panel_fields exited 0 with beats[0].text rewritten and scenes[0].beat_ids
swapped). jobs.check proves it only at commit layer, with index pointers
(/beats/0/text) against AB_MODEL id-addressing. This check is the
deliverable-layer proof: diff BEFORE vs AFTER addressed by compartment id,
refuse every change outside the allowlist.

Paths: dict keys dotted; a list of objects each carrying a string `id`
(or `scene_id`/`beat_id`/`panel_id`) is addressed as key[ID], never by
index, and its order is a separate path key#order. Other lists are leaves
(compared whole at their path). Duplicate ids in one list refuse: an
ambiguous address proves nothing.

Usage:
  isolation_check.py BEFORE AFTER --allow PATH [--allow PATH ...]
                     [--dep PATH=RULE ...] [--require-change]
  isolation_check.py --selftest
--allow PATH   change at or below PATH is the job's own compartment.
               `*` matches one segment or one [ID]. At least one required:
               an empty allowlist would refuse everything, a missing one
               would prove nothing — both are usage errors, never passes.
--dep PATH=RULE  a dependent field outside the compartment may change only
               under a NAMED calculation rule (D20: "calculated from it"
               must be enumerated or the exception swallows the rule).
               A --dep without =RULE refuses.
Exit 0 = isolated, 1 = change outside allowlist (paths on stderr),
2 = usage / unreadable / duplicate-id input.
"""
import json, re, sys

ID_KEYS = ("id", "scene_id", "beat_id", "panel_id")

def _id_of(obj):
    if isinstance(obj, dict):
        for k in ID_KEYS:
            if isinstance(obj.get(k), str) and obj[k]:
                return obj[k]
    return None

def flatten(node, path, out):
    """path -> leaf value. Id-lists become key[ID] subtrees + key#order."""
    if isinstance(node, dict):
        if not node:
            out[path] = {}
        for k in sorted(node):
            flatten(node[k], f"{path}.{k}" if path else k, out)
    elif isinstance(node, list) and node and all(_id_of(x) for x in node):
        ids = [_id_of(x) for x in node]
        if len(set(ids)) != len(ids):
            raise ValueError(f"duplicate ids at {path or '/'}: {ids}")
        out[f"{path}#order"] = ids
        for x in node:
            flatten(x, f"{path}[{_id_of(x)}]", out)
    else:
        out[path] = node
    return out

def _rx(pattern):
    # * = one dotted segment or one [ID]; literal otherwise. Match at/below.
    rx = re.escape(pattern).replace(r"\*", r"[^.\[\]]+")
    return re.compile("^" + rx + r"($|[.\[#])")

def diff_paths(before, after):
    a, b = flatten(before, "", {}), flatten(after, "", {})
    changed = []
    for p in sorted(set(a) | set(b)):
        if p not in a or p not in b or a[p] != b[p] or type(a[p]) is not type(b[p]):
            changed.append(p)
    return changed

def check(before, after, allow, deps, require_change=False):
    """deps: list of (path, rule). Returns (errs, changed)."""
    errs = []
    if not allow:
        return ["no --allow given: isolation unproven"], []
    for path, rule in deps:
        if not rule:
            errs.append(f"--dep {path} has no named calculation rule")
    if errs:
        return errs, []
    try:
        changed = diff_paths(before, after)
    except ValueError as e:
        return [str(e)], []
    pats = [_rx(p) for p in allow] + [_rx(p) for p, _ in deps]
    for p in changed:
        if not any(rx.match(p) for rx in pats):
            errs.append(f"{p}: changed outside allowlist")
    if require_change and not changed:
        errs.append("no change at all (--require-change): job did nothing")
    return errs, changed

def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    allow, deps, require, files = [], [], False, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--allow" and i + 1 < len(argv):
            allow.append(argv[i + 1]); i += 2
        elif a == "--dep" and i + 1 < len(argv):
            path, _, rule = argv[i + 1].partition("=")
            deps.append((path, rule)); i += 2
        elif a == "--require-change":
            require = True; i += 1
        elif a.startswith("--"):
            print(f"usage: unknown arg {a}", file=sys.stderr); return 2
        else:
            files.append(a); i += 1
    if len(files) != 2 or not allow:
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr); return 2
    try:
        before = json.load(open(files[0])); after = json.load(open(files[1]))
    except (OSError, ValueError) as e:
        print(f"isolation_check: unreadable input: {e}", file=sys.stderr); return 2
    errs, changed = check(before, after, allow, deps, require)
    for p in changed:
        print(f"changed: {p}")
    for e in errs:
        print(f"REFUSED {e}", file=sys.stderr)
    if errs:
        return 1
    print(f"isolation_check: PASS {len(changed)} changed path(s), all inside allowlist")
    return 0

def _unit():
    return {"unit_id": "U6",
            "scenes": [{"id": "S1", "beat_ids": ["B1", "B2"], "panel": ""},
                       {"id": "S2", "beat_ids": ["B3"], "panel": ""}],
            "beats": [{"id": "B1", "text": "one"}, {"id": "B2", "text": "two"},
                      {"id": "B3", "text": "three"}],
            "duration_s": 30}

def selftest():
    import copy
    cases = []
    def case(name, mutate, allow, deps, want_err):
        after = copy.deepcopy(_unit()); mutate(after)
        errs, _ = check(_unit(), after, allow, deps)
        ok = bool(errs) == want_err
        cases.append(ok)
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" [{'; '.join(errs)}]" if errs else ""))
    case("honest scene fill passes",
         lambda u: u["scenes"][0].update(panel="P1.png"),
         ["scenes[S1].panel"], [], False)
    case("wake0253 plant: silent beat text rewrite refuses",
         lambda u: (u["scenes"][0].update(panel="P1.png"),
                    u["beats"][0].update(text="REWRITTEN")),
         ["scenes[S1].panel"], [], True)
    case("wake0253 plant: beat_ids swapped to B999 refuses",
         lambda u: u["scenes"][0].update(beat_ids=["B999", "B2"]),
         ["scenes[S1].panel"], [], True)
    case("other scene touched refuses",
         lambda u: u["scenes"][1].update(panel="X.png"),
         ["scenes[S1].panel"], [], True)
    case("dependent with named rule passes",
         lambda u: (u["beats"][0].update(text="one!"), u.update(duration_s=31)),
         ["beats[B1].text"], [("duration_s", "sum-of-beat-durations")], False)
    case("dependent without named rule refuses",
         lambda u: u.update(duration_s=31),
         ["beats[B1].text"], [("duration_s", "")], True)
    case("reorder of scenes refuses as #order",
         lambda u: u["scenes"].reverse(),
         ["scenes[S1].panel"], [], True)
    case("compartment added outside allow refuses",
         lambda u: u["beats"].append({"id": "B4", "text": "four"}),
         ["scenes[S1].panel"], [], True)
    case("wildcard id allow passes own field only",
         lambda u: u["scenes"][1].update(panel="P.png"),
         ["scenes[*].panel"], [], False)
    dup = _unit(); dup["beats"].append({"id": "B1", "text": "dupe"})
    errs, _ = check(_unit(), dup, ["beats[B1].text"], [])
    ok = bool(errs); cases.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} duplicate ids refuse [{'; '.join(errs)}]")
    errs, _ = check(_unit(), _unit(), ["scenes[S1].panel"], [], require_change=True)
    ok = bool(errs); cases.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} no-op with --require-change refuses")
    print(f"selftest {sum(cases)}/{len(cases)}")
    return 0 if all(cases) else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
