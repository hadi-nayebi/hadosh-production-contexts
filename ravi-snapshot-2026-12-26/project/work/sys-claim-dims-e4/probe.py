"""SYS-CLAIM-DIMS-E4 probe: why the E4 RENDER POLICY check failed, and
that the fixed fixture forces the missed pointer skills.

Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/sys-claim-dims-e4/probe.py
"""
import os
import sys
import tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import claim_dims as CD  # noqa: E402

HOME = os.path.expanduser("~")
SK = os.path.join(HOME, "workspace/custom-skills")
REG = {"jobs": [{"id": "AB-1", "status": "done"}], "requests": []}
FAIL = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name, str(detail)[:240])
    if not ok:
        FAIL.append(name)


with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as fh:
    fh.write("# fixture test file\n")
    TESTF = fh.name

# Live shape census: which skills carry the colon label vs the stem.
for name in ("section_zero_standards", "worker_ops", "worker_build",
             "section_zero_unit_upgrade"):
    t = open(os.path.join(SK, name, "SKILL.md")).read()
    print("census", name, "label:", "RENDER POLICY:" in t,
          "stem:", "RENDER POLICY" in t)
labels = sorted({a or b for a, b in CD.LABEL_RE.findall(
    open(os.path.join(SK, "worker_ops/SKILL.md")).read())})
print("census worker_ops auto-derived labels:", labels)
check("worker_ops carries no RENDER POLICY: label (consolidated home)",
      "RENDER POLICY:" not in labels, labels)

# Old E4 manifest, verbatim shape.
old = {"files_under_test": [os.path.join(OPS, "render_policy.py"),
                            os.path.join(SK, "worker_ops/SKILL.md")],
       "tests": [TESTF],
       "points": {"RENDER POLICY:": [os.path.join(SK, "worker_ops/SKILL.md"),
                                     os.path.join(SK, "section_zero_standards/SKILL.md")]}}
_, pr = CD.required_items(old, REG)
for p in pr:
    print("old problem:", p[:200])
check("old manifest: no problem forces worker_build+unit_upgrade",
      not any("'RENDER POLICY:'" in x and "worker_build/SKILL.md" in x
              and "section_zero_unit_upgrade" in x for x in pr), pr)
check("old manifest: points key orphaned by name",
      any("points key 'RENDER POLICY:' is not a derived" in x for x in pr), pr)
check("old manifest: DO NOW: auto-derived and differs from grep",
      any("'DO NOW:'" in x and "differ from grep" in x for x in pr), pr)

# Fixed fixture: declared stem prefix (pointer skills carry no colon label).
new = {"files_under_test": [os.path.join(OPS, "render_policy.py"),
                            os.path.join(SK, "worker_ops/SKILL.md")],
       "tests": [TESTF],
       "edits": [{"file": os.path.join(SK, "worker_ops/SKILL.md"),
                  "prefix": "RENDER POLICY"}],
       "points": {"RENDER POLICY": [os.path.join(SK, "worker_ops/SKILL.md"),
                                    os.path.join(SK, "section_zero_standards/SKILL.md")]}}
_, pr = CD.required_items(new, REG)
for p in pr:
    print("new problem:", p[:200])
check("new manifest: missed pointer skills forced by name",
      any("'RENDER POLICY'" in x and "worker_build/SKILL.md" in x
          and "section_zero_unit_upgrade" in x for x in pr), pr)

# Hostile: complete points list (the real grep set) -> no differ problem.
roots = CD._scope_roots([os.path.join(OPS, "render_policy.py"),
                         os.path.join(SK, "worker_ops/SKILL.md")])
hits = sorted(CD.grep_prefix("RENDER POLICY", roots))
print("census RENDER POLICY grep hits:", len(hits))
full = dict(new, points={"RENDER POLICY": hits})
_, pr = CD.required_items(full, REG)
check("complete points list: no RENDER POLICY differ problem",
      not any("'RENDER POLICY'" in x and "differ from grep" in x for x in pr), pr)
# Hostile: declared prefix absent from the edited file refused by name.
bad = dict(new, edits=[{"file": os.path.join(SK, "worker_ops/SKILL.md"),
                        "prefix": "NO SUCH PREFIX"}],
           points={"NO SUCH PREFIX": []})
_, pr = CD.required_items(bad, REG)
check("absent declared prefix refused by name",
      any("not found in" in x for x in pr), pr)
# Hostile: too-short declared prefix refused by name.
bad = dict(new, edits=[{"file": os.path.join(SK, "worker_ops/SKILL.md"),
                        "prefix": "RP"}], points={"RP": []})
_, pr = CD.required_items(bad, REG)
check("too-short declared prefix refused by name",
      any("too short" in x for x in pr), pr)

os.unlink(TESTF)
print("ALL PASS" if not FAIL else "FAILURES %s" % FAIL)
sys.exit(1 if FAIL else 0)
