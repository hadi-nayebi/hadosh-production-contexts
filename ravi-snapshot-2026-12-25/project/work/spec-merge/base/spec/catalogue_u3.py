"""catalogue_u3.py -- U3-SPEC-SKELETON-2 known-bad catalogue run with per-label triage.

Runs hidden_files/ops/known_bad_shapes.assert_all_fail over check_skeleton.check. Every surviving
mutant must be allowed BY NAME (shape|label) with a reason, and the reason is derived from the
consumer scan, never asserted by hand:
  * "not consumed": the mutated path intersects no maximal consumed read path (consumers.py);
  * "extra key": an invented key at a dict whose keys no consumer iterates (it reads named keys
    only, which stay pinned/TODO), so the builder never reads the new key.
Anything else surviving is a hole and fails. Allows are regenerated each run from the scan, so a
field that becomes consumed stops being allowable automatically.
Run (while a render runs): render-slot/cpulock -- nice -n 15 python3 catalogue_u3.py
Writes catalogue-allow.json (the named allow list with reasons) next to this file."""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import known_bad_shapes as KB, check_skeleton as C

spec = C.load(); u2 = sorted(os.path.basename(p) for p in glob.glob(os.path.join(C.U2, "*.json")))
man = C.manifest_paths()
ok = lambda s: not C.check(s, u2, man)
req, maximal = C.consumer_plan()
MAX = [(l + ".json", p) for l, p in maximal]
# dicts whose KEYS a consumer iterates (a '*' right after the dict path): an extra key there IS read
ITERATED = {(l + ".json", p[:i]) for l, p in req for i, t in enumerate(p) if t == "*"}


def parse(label):
    m = re.match(r"'([^']+)'((?:\.(?:'[^']*'|[^ .\[\]]+)|\[\d+\])*)\s*(.*)$", label)
    if not m: return None, None, label
    toks = [t.strip("'") for t in re.findall(r"\.('[^']*'|[^ .\[\]]+)", m.group(2))]
    return m.group(1), tuple("*" if t.isdigit() else t for t in toks), m.group(3)


def compat(p, q):
    n = min(len(p), len(q))
    return all(a == b or a == "*" or b == "*" for a, b in zip(p[:n], q[:n]))


def reason(sid, label):
    f, p, what = parse(label)
    if f is None: return None
    if sid == "set_equality_both_ways" and "extra entry invented" in what:
        if not any(ff == f and compat(p, ip) and len(ip) == len(p) for ff, ip in ITERATED):
            return "extra key: no consumer iterates the keys of %s:%s (named reads only, each pinned or TODO)" % (f, ".".join(p))
        return None
    if not any(ff == f and compat(p, mp) for ff, mp in MAX):
        return "not consumed: %s:%s intersects no builder read path (consumers.py scan); documentation/notes" % (f, ".".join(p))
    return None


if __name__ == "__main__":
    rep = KB.probe(ok, spec)
    allow, holes = {}, []
    for sid, r in rep.items():
        for lab in r["passed_wrong"]:
            why = reason(sid, lab)
            if why: allow["%s|%s" % (sid, lab)] = why
            else: holes.append((sid, lab))
    na = [s for s, r in rep.items() if r["not_applicable"]]
    json.dump({"allow": allow, "not_applicable": na, "holes": holes}, open(os.path.join(HERE, "catalogue-allow.json"), "w"), indent=1)
    print("mutants", sum(r["mutants"] for r in rep.values()), "survivors", sum(len(r["passed_wrong"]) for r in rep.values()),
          "allowed by name", len(allow), "holes", len(holes), "not-applicable shapes", na)
    for h in holes[:30]: print("HOLE", h)
    if holes: sys.exit(1)
    KB.assert_all_fail(ok, spec, allow_surviving=allow, allow_not_applicable=na)
    print("assert_all_fail PASS (every survivor allowed by name with a scan-derived reason, 0 crashes)")
