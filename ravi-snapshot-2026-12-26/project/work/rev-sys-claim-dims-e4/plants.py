"""REV-SYS-CLAIM-DIMS-E4 own plants. Run from OPS under cpulock."""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import claim_dims as CD
HOME = os.path.expanduser("~"); SK = os.path.join(HOME, "workspace/custom-skills")
REG = {"jobs": [{"id": "AB-1", "status": "done"}], "requests": []}
FAIL = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name, str(detail)[:300])
    if not ok: FAIL.append(name)
with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as fh:
    fh.write("# fixture\n"); TESTF = fh.name
base = {"files_under_test": [os.path.join(OPS, "render_policy.py"),
                             os.path.join(SK, "worker_ops/SKILL.md")],
        "tests": [TESTF],
        "edits": [{"file": os.path.join(SK, "worker_ops/SKILL.md"),
                   "prefix": "RENDER POLICY"}],
        "points": {"RENDER POLICY": [os.path.join(SK, "worker_ops/SKILL.md"),
                                     os.path.join(SK, "section_zero_standards/SKILL.md")]}}
def probs(m):
    try:
        return CD.required_items(m, REG)[1]
    except Exception as e:
        return ["EXC %s: %s" % (type(e).__name__, e)]

# 1 assertion strength: listing all-but-one pointer skill still forces the last
roots = CD._scope_roots(base["files_under_test"])
hits = sorted(CD.grep_prefix("RENDER POLICY", roots))
print("grep hits", len(hits))
one_missing = [h for h in hits if "worker_build/SKILL.md" not in h]
pr = probs(dict(base, points={"RENDER POLICY": one_missing}))
check("all-but-worker_build forces worker_build by name",
      any("'RENDER POLICY'" in x and "worker_build/SKILL.md" in x for x in pr), pr)
# 2 extra point refused
pr = probs(dict(base, points={"RENDER POLICY": hits + [os.path.join(SK, "worker_ops/SKILL.md") + ".nope"]}))
check("extra bogus point refused", any("extra" in x for x in pr), pr)
# 3 declared stem but colon points key -> orphaned, not silently accepted
pr = probs(dict(base, points={"RENDER POLICY:": base["points"]["RENDER POLICY"]}))
check("colon key beside stem edit orphaned by name",
      any("points key 'RENDER POLICY:' is not a derived" in x for x in pr), pr)
# 4 hostile shapes: refused by name, never crash, never silent pass
for name, mut in [
    ("edits dict not list", lambda m: m.update(edits={"file": "x", "prefix": "RENDER POLICY"})),
    ("edits prefix int", lambda m: m.update(edits=[{"file": base["edits"][0]["file"], "prefix": 42}])),
    ("edits prefix list (unhashable)", lambda m: m.update(edits=[{"file": base["edits"][0]["file"], "prefix": ["RENDER POLICY"]}])),
    ("edits entry string", lambda m: m.update(edits=["RENDER POLICY"])),
    ("points value string", lambda m: m.update(points={"RENDER POLICY": "worker_ops"})),
    ("points value list with int", lambda m: m.update(points={"RENDER POLICY": [42]})),
    ("points not dict", lambda m: m.update(points=["RENDER POLICY"])),
]:
    m = copy.deepcopy(base); mut(m); pr = probs(m)
    check("hostile %s refused by name" % name,
          bool(pr) and not any(x.startswith("EXC") for x in pr), pr)
# 5 live manifest census in register
reg = json.load(open(os.path.join(OPS, "jobs.json")))
mans = [(j["id"], j.get("status"), (j.get("claim_proof") or {}).get("dimensions"))
        for j in reg["jobs"] if (j.get("claim_proof") or {}).get("dimensions")]
print("live dimensions manifests:", mans)
check("exactly 1 live manifest, done", len(mans) == 1 and mans[0][1] == "done", mans)
if mans:
    p = mans[0][2]
    if isinstance(p, str) and os.path.exists(os.path.expanduser(p)):
        man = json.load(open(os.path.expanduser(p)))
        print("manifest keys:", sorted(man), "edits:", man.get("edits"), "points:", man.get("points"))
        check("live manifest has no edits/points", not man.get("edits") and not man.get("points"), sorted(man))
os.unlink(TESTF)
print("ALL PASS" if not FAIL else "FAILURES %s" % FAIL)
sys.exit(1 if FAIL else 0)
