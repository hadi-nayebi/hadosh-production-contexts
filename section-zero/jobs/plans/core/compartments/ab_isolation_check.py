#!/usr/bin/env python3
"""ab_isolation_check — A/B variant swap isolation at one compartment (C037/C066).

C037: a beat/scene can hold coexisting versions; Hadi picks later.
C066: a variant can be swapped in at its compartment with no other edit.

This checker proves the swap half deterministically: given the base document
and the document after swapping a variant in, EVERY difference must lie inside
the one named compartment, the compartment must actually differ (no variant =
refuse), and the compartment's identity (`id`, when present) must not change —
a variant replaces content, it does not rename/move the compartment.

Video-agnostic: it knows only JSON and a compartment path. Path segments are
slash-separated; a segment is a dict key, a list index, or `id:<value>`
(selecting the unique list element whose `id` equals <value>), e.g.
  unit/beats/id:B002

CLI:
  python3 ab_isolation_check.py check --base B.json --variant V.json \
      --compartment unit/beats/id:B002     exit 0 PASS / 1 FAIL / 2 unreadable
  python3 ab_isolation_check.py --selftest planted tests, exit 0/1

Strict JSON: duplicate keys at any level refuse (never last-wins).
"""
import copy
import json
import sys
import tempfile
import os


class Refuse(Exception):
    pass


def load_strict(path):
    def no_dup(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise Refuse(f"duplicate key {k!r} in {path}")
            d[k] = v
        return d
    with open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=no_dup)


def resolve(doc, segments, label):
    """Return (parent_container, key_or_index, value) for the compartment."""
    if not segments:
        raise Refuse("empty compartment path")
    cur, parent, key = doc, None, None
    for seg in segments:
        parent, key = cur, None
        if seg.startswith("id:"):
            want = seg[3:]
            if not isinstance(cur, list):
                raise Refuse(f"{label}: {seg!r} but parent is not a list")
            hits = [i for i, el in enumerate(cur)
                    if isinstance(el, dict) and el.get("id") == want]
            if len(hits) != 1:
                raise Refuse(f"{label}: compartment {seg!r} found {len(hits)} times")
            key = hits[0]
        elif isinstance(cur, dict):
            if seg not in cur:
                raise Refuse(f"{label}: key {seg!r} missing")
            key = seg
        elif isinstance(cur, list):
            if not seg.isdigit() or int(seg) >= len(cur):
                raise Refuse(f"{label}: index {seg!r} out of range")
            key = int(seg)
        else:
            raise Refuse(f"{label}: cannot descend into {type(cur).__name__} at {seg!r}")
        cur = cur[key]
    return parent, key, cur


def strict_eq(a, b):
    """Deep equality with type strictness (True != 1, 1 != 1.0 is allowed as
    numeric equality only when both are non-bool numbers of equal value)."""
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(strict_eq(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(strict_eq(x, y) for x, y in zip(a, b))
    if type(a) is not type(b):
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return a == b
        return False
    return a == b


def diff_paths(a, b, prefix=""):
    out = []
    if strict_eq(a, b):
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{prefix}/{k}")
            else:
                out += diff_paths(a[k], b[k], f"{prefix}/{k}")
    elif isinstance(a, list) and isinstance(b, list):
        for i in range(max(len(a), len(b))):
            if i >= len(a) or i >= len(b):
                out.append(f"{prefix}[{i}]")
            else:
                out += diff_paths(a[i], b[i], f"{prefix}[{i}]")
    else:
        out.append(prefix or "/")
    return out


def check(base, variant, compartment):
    """Return (ok, findings list, changed_inside list)."""
    segments = [s for s in compartment.split("/") if s != ""]
    findings = []
    try:
        bp, bk, bcomp = resolve(base, segments, "base")
        vp, vk, vcomp = resolve(variant, segments, "variant")
    except Refuse as e:
        return False, [str(e)], []
    # No variant: compartment identical -> nothing was swapped in.
    if strict_eq(bcomp, vcomp):
        findings.append("no variant: compartment is identical in base and variant")
    # Identity: a swap replaces content, never the compartment's id.
    if isinstance(bcomp, dict) and "id" in bcomp:
        if not isinstance(vcomp, dict) or vcomp.get("id") != bcomp["id"]:
            findings.append(
                f"compartment id changed: {bcomp['id']!r} -> "
                f"{vcomp.get('id') if isinstance(vcomp, dict) else type(vcomp).__name__!r}")
    # Isolation: mask the compartment in both docs; the rest must be identical.
    b_mask, v_mask = copy.deepcopy(base), copy.deepcopy(variant)
    mbp, mbk, _ = resolve(b_mask, segments, "base")
    mvp, mvk, _ = resolve(v_mask, segments, "variant")
    mbp[mbk] = {"__ab_compartment__": compartment}
    mvp[mvk] = {"__ab_compartment__": compartment}
    outside = diff_paths(b_mask, v_mask)
    if outside:
        findings.append("variant touches outside its compartment: " + ", ".join(outside[:10]))
    changed = diff_paths(bcomp, vcomp, compartment)
    return (not findings), findings, changed


def cmd_check(a):
    try:
        base, variant = load_strict(a["base"]), load_strict(a["variant"])
    except (OSError, ValueError, Refuse) as e:
        print(f"AB-ISOLATION UNREADABLE: {e}")
        return 2
    ok, findings, changed = check(base, variant, a["compartment"])
    print(json.dumps({"result": "PASS" if ok else "FAIL",
                      "compartment": a["compartment"],
                      "changed_inside": changed, "findings": findings}))
    return 0 if ok else 1


def selftest():
    base = {"schema": "compartments/3",
            "unit": {"id": "unit-01", "visual": {"background": "void"},
                     "beats": [{"id": "B001", "visual": {"layers": [{"id": "l1", "src": "a.png"}]}},
                               {"id": "B002", "visual": {"layers": [{"id": "l2", "src": "b.png"}]}}]}}
    comp = "unit/beats/id:B001"
    cases = []

    def case(name, variant, want_ok, compartment=comp):
        ok, findings, _ = check(base, variant, compartment)
        cases.append((name, ok == want_ok, findings))

    v = copy.deepcopy(base)
    v["unit"]["beats"][0]["visual"]["layers"][0]["src"] = "a-variant.png"
    case("honest single-compartment swap passes", v, True)

    v = copy.deepcopy(base)
    v["unit"]["beats"][0]["visual"]["layers"][0]["src"] = "a-variant.png"
    v["unit"]["beats"][1]["visual"]["layers"][0]["src"] = "sneaky.png"
    case("variant touching another compartment refuses", v, False)

    case("no variant (identical) refuses", copy.deepcopy(base), False)

    v = copy.deepcopy(base)
    v["unit"]["beats"][0]["id"] = "B001-renamed"
    case("compartment id change refuses", v, False)

    v = copy.deepcopy(base)
    v["unit"]["visual"]["background"] = "warm"
    v["unit"]["beats"][0]["visual"]["layers"][0]["src"] = "a-variant.png"
    case("unit-level edit outside beat refuses", v, False)

    case("missing compartment refuses", copy.deepcopy(base), False,
         compartment="unit/beats/id:B999")

    v = copy.deepcopy(base)
    del v["unit"]["beats"][1]
    v["unit"]["beats"][0]["visual"]["layers"][0]["src"] = "a-variant.png"
    case("deleting a sibling beat refuses", v, False)

    # Duplicate JSON keys refuse at load (never last-wins).
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "dup.json")
        open(p, "w").write('{"unit": {"id": "u", "id": "u2"}}')
        try:
            load_strict(p)
            cases.append(("duplicate keys refuse", False, ["loaded"]))
        except Refuse:
            cases.append(("duplicate keys refuse", True, []))

    ok = 0
    for name, passed, findings in cases:
        ok += passed
        print(f"{'ok  ' if passed else 'FAIL'} {name}" + ("" if passed else f" {findings}"))
    print(f"ab_isolation_check selftest {ok}/{len(cases)}")
    return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--selftest"]:
        sys.exit(selftest())
    if not args or args[0] != "check":
        print(__doc__)
        sys.exit(2)
    a, it = {}, iter(args[1:])
    for flag in it:
        if not flag.startswith("--"):
            print(__doc__)
            sys.exit(2)
        a[flag[2:].replace("-", "_")] = next(it, "")
    if set(a) != {"base", "variant", "compartment"} or not all(a.values()):
        print(__doc__)
        sys.exit(2)
    sys.exit(cmd_check(a))
