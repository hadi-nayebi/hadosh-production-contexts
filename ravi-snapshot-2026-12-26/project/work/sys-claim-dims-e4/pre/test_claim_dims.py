"""Tests for claim_dims (SYS-CLAIM-GATE-ENUM-SOURCE): dimensions-manifest
gate for class build claims, G1-G5 as rescoped (no G2 scope rule, no G2b).

Sections
  E1  rollout enumeration: scope x type x dimensions x started_at, expected
      verdict from an oracle written here (not claim_dims.grandfathered)
  E2  mechanical item enumeration: every gate-derived item x partition is
      dropped / pointed at a missing case / not_applicable'd
  E3  G2/G3/G3b/G4/G5/survivor/not_applicable specific known-bads
  E4  real holes from CLAIMPROOF-QUALITY-U3 round 3 forced on real files
  E5  live register: validate passes, rollout list by name
  E6  known-bad catalogue assert_all_fail on the manifest, named survivors
"""
import copy
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import claim_dims as CD          # noqa: E402
import focus                     # noqa: E402
import known_bad_shapes as kb    # noqa: E402

HOME = os.path.expanduser("~")
PROJ = os.path.join(HOME, "workspace/projects/section-zero-blender")
SK = os.path.join(HOME, "workspace/custom-skills")
FAIL = []
NPASS = [0]


def check(name, ok, detail=""):
    if ok:
        NPASS[0] += 1
    else:
        FAIL.append(name)
        print("FAIL", name, str(detail)[:300])


TMP = tempfile.mkdtemp(prefix="claimdims-")
PREFIX = "ZQ" + "XPFX%d:" % os.getpid()     # built at runtime: no file holds it
P1 = "zq" + "-edit-%d:" % os.getpid()        # declared edit (py comment), lowercase: never auto-derived
OTHER2 = None
MOD = os.path.join(TMP, "mod_under_test.py")
TESTF = os.path.join(TMP, "test_mod.py")
MAN = os.path.join(TMP, "dims.json")
OTHER = os.path.join(TMP, "notes.md")
with open(MOD, "w") as fh:
    fh.write(
        "import json\n"
        "def judge(rec, spec):\n"
        "    a = rec['shaft_d']\n"
        "    b = spec.get('length')\n"
        "    if rec.get('status') == 'done':\n"
        "        return None\n"
        "    return a == b\n"
        "def save(job):\n"
        "    with open('/tmp/claimdims-never.out', 'w') as fh:\n"
        "        fh.write(job['id'])\n"
        "# %s marker line\n" % P1)
with open(OTHER, "w") as fh:
    fh.write("- %s second enforcement point\n" % PREFIX)
OTHER2 = os.path.join(TMP, "consumer.md")
OTHER3 = os.path.join(TMP, "consumer2.md")
with open(OTHER2, "w") as fh:
    fh.write("reads the %s edit\n" % P1)
with open(OTHER3, "w") as fh:
    fh.write("also carries %s\n" % PREFIX)
REG = {"jobs": [{"id": "AB-1", "status": "done"},
                {"id": "CD-22", "status": "running"}],
       "requests": []}


def base_manifest():
    m = {"files_under_test": [MOD, OTHER], "tests": [TESTF],
         "edits": [{"file": MOD, "prefix": P1}],
         "points": {P1: [MOD, OTHER2], PREFIX: [OTHER, OTHER3]}}
    ids, probs = CD.required_items(m, REG)
    assert not probs, probs
    chars, lits = [], []
    for rid in ids:
        if rid == "dependency_census" or rid.startswith("census:"):
            continue
        spec = None
        m2 = dict(m)
        req, _ = CD.derive(m2, REG, [])
        spec = req[rid]
        parts = spec[0] if spec and isinstance(spec[0], tuple) else spec
        if spec and isinstance(spec[0], tuple):
            lits.append(spec[1])
        chars.append({"id": rid, "cases": {p: ["case::%s::%s" % (rid, p)]
                                           for p in parts}})
    m["characteristics"] = chars
    with open(TESTF, "w") as fh:
        for c in chars:
            for p, l in c["cases"].items():
                fh.write("# %s\n" % l[0])
        for lit in lits:
            fh.write("LIT = %r\n" % lit)
    return m


BASE = base_manifest()
REQ_IDS = sorted(CD.derive(BASE, REG, [])[0])


def run(m, cp_extra=None, job=None):
    with open(MAN, "w") as fh:
        json.dump(m, fh)
    cp = {"dimensions": MAN, "reference": "mod_under_test.py reference"}
    cp.update(cp_extra or {})
    return CD.problems(job or {"id": "T"}, cp, REG)


# ------------------------------------------------------------------ E2
check("E2 derived items cover G1 fields",
      {"field:shaft_d", "field:length", "field:status", "field:id"} <= set(REQ_IDS),
      REQ_IDS)
check("E2 derived G4 pair", any(r.startswith("pair:") and r.endswith("judge:rec+spec")
                                for r in REQ_IDS), REQ_IDS)
check("E2 derived G3 live values",
      {"live:status=done", "live:status=running", "live:id=A-9"} <= set(REQ_IDS), REQ_IDS)
check("E2 derived G5 lifecycle", {"lifecycle:fresh", "lifecycle:unchanged",
                                  "lifecycle:changed:param:job"} <= set(REQ_IDS), REQ_IDS)
check("E2 derived G2 points", {"point:%s@%s" % (P1, os.path.relpath(MOD, HOME)),
                               "point:%s@%s" % (P1, os.path.relpath(OTHER2, HOME)),
                               "point:%s@%s" % (PREFIX, os.path.relpath(OTHER, HOME)),
                               "point:%s@%s" % (PREFIX, os.path.relpath(OTHER3, HOME))}
      <= set(REQ_IDS), REQ_IDS)
check("E2 good manifest passes", run(BASE) == [], run(BASE))
n_cells = 0
for ci, c in enumerate(BASE["characteristics"]):
    rid = c["id"]
    for p in list(c["cases"]):
        n_cells += 1
        m = copy.deepcopy(BASE)
        del m["characteristics"][ci]["cases"][p]
        pr = run(m)
        check("E2 drop %s/%s refused naming it" % (rid, p),
              any(rid in x and p in x for x in pr), pr)
        m = copy.deepcopy(BASE)
        m["characteristics"][ci]["cases"][p] = ["case::does-not-exist::%d" % ci]
        pr = run(m)
        check("E2 missing case %s/%s refused" % (rid, p),
              any("not found in tests" in x and rid in x for x in pr), pr)
        m = copy.deepcopy(BASE)
        m["characteristics"][ci]["cases"][p] = []
        check("E2 empty case list %s/%s refused" % (rid, p), run(m) != [])
    m = copy.deepcopy(BASE)
    del m["characteristics"][ci]
    pr = run(m)
    check("E2 uncovered %s refused" % rid, any("uncovered " + rid in x for x in pr), pr)
    m["not_applicable"] = [{"id": rid, "reason": "equivalent here: reason given"}]
    check("E2 not_applicable %s with reason passes" % rid, run(m) == [], run(m))
    m["not_applicable"] = [{"id": rid, "reason": "short"}]
    check("E2 not_applicable %s short reason refused" % rid, run(m) != [])
print("E2 cells", n_cells, "items", len(BASE["characteristics"]))

# ------------------------------------------------------------------ E3
m = copy.deepcopy(BASE)
m["not_applicable"] = [{"id": "field:invented", "reason": "not a derived item at all"}]
pr = run(m)
check("E3 not_applicable unknown id refused", any("not a gate-derived" in x for x in pr), pr)
m = copy.deepcopy(BASE)
m["points"][PREFIX] = [OTHER]
pr = run(m)
check("E3 G2 point list missing a grep hit refused",
      any("differ from grep" in x and "consumer2.md" in x for x in pr), pr)
m = copy.deepcopy(BASE)
m["points"][PREFIX] = [OTHER, OTHER3, TESTF]
pr = run(m)
check("E3 G2 extra point refused", any("extra" in x and "test_mod.py" in x
                                        and "differ" in x for x in pr), pr)
m = copy.deepcopy(BASE)
m["edits"] = [{"file": MOD, "prefix": "not-in-file-prefix:"}]
check("E3 G2 edit prefix absent from file refused",
      any("not found in" in x for x in run(m)), run(m))
m = copy.deepcopy(BASE)
m["edits"] = [{"file": MOD, "prefix": "ab"}]
check("E3 G2 too-short prefix refused", any("too short" in x for x in run(m)))
for name, mut in (("unknown top-level key", lambda m: m.update(edit=[])),
                  ("unknown characteristic key", lambda m: m["characteristics"][0].update(idd=1)),
                  ("duplicate characteristic id", lambda m: m["characteristics"].append(
                      copy.deepcopy(m["characteristics"][0]))),
                  ("unknown partition", lambda m: m["characteristics"][0]["cases"].update(
                      extra=["case::x"])),
                  ("edits file not under test", lambda m: m["edits"].append(
                      {"file": TESTF, "prefix": "LIT = "})),
                  ("points key not a prefix", lambda m: m["points"].update({"NOPE:": []})),
                  ("one case two partitions", lambda m: m["characteristics"][0]["cases"].update(
                      missing=list(m["characteristics"][0]["cases"]["valid"])))):
    m = copy.deepcopy(BASE)
    mut(m)
    check("E3 %s refused" % name, run(m) != [], run(m))
m = copy.deepcopy(BASE)
m.pop("edits")
check("E3 auto-derived prefix still forces points without declared edits",
      any(r.startswith("point:" + PREFIX) for r in CD.required_items(m, REG)[0]))
check("E3 dropping the declared edit is refused (its points key is orphaned)", run(m) != [])
# G3 literal must appear in tests
with open(TESTF) as fh:
    tsave = fh.read()
with open(TESTF, "w") as fh:
    fh.write(tsave.replace("LIT = 'running'", "LIT = None"))
pr = run(BASE)
check("E3 G3 live literal absent refused", any("'running'" in x and "literal" in x
                                               for x in pr), pr)
with open(TESTF, "w") as fh:
    fh.write(tsave)
# G3b pins
for value, cite, ref, ok, name in (
        ("shaft_d", MOD + ":3", "mod_under_test.py", True, "good pin"),
        ("shaft_d", MOD + ":3", "some other file", False, "pin file not in reference"),
        ("length", MOD + ":3", "mod_under_test.py", False, "pin line lacks value"),
        ("shaft_d", MOD + ":999", "mod_under_test.py", False, "pin line out of range"),
        ("shaft_d", MOD, "mod_under_test.py", False, "pin cite has no line"),
        ("shaft_d", "/nonexistent/x.py:1", "x.py", False, "pin file missing")):
    m = copy.deepcopy(BASE)
    m["pins"] = [{"value": value, "cite": cite}]
    pr = run(m, {"reference": ref})
    check("E3 G3b %s" % name, (pr == []) == ok, pr)
# survivors
for field, cons, ok, name in (("shaft_d", MOD + ":3", True, "good survivor"),
                              ("length", MOD + ":3", False, "line lacks field"),
                              ("shaft_d", MOD + ":0", False, "line 0"),
                              ("shaft_d", "nope.py:3", False, "file missing")):
    m = copy.deepcopy(BASE)
    m["survivors"] = [{"label": "s1", "field": field, "consumer": cons}]
    check("E3 survivor %s" % name, (run(m) == []) == ok, run(m))
m = copy.deepcopy(BASE)
m["survivors"] = [{"label": "s1"}]
check("E3 survivor without field refused", run(m) != [])
# structural
for name, mut in (("files_under_test missing", lambda m: m.pop("files_under_test")),
                  ("files_under_test nonexistent", lambda m: m.update(files_under_test=["/no/x.py"])),
                  ("tests missing", lambda m: m.pop("tests")),
                  ("tests nonexistent", lambda m: m.update(tests=["/no/t.py"])),
                  ("function not defined", lambda m: m.update(functions_under_test=[MOD + "::nope"])),
                  ("function bad spelling", lambda m: m.update(functions_under_test=["judge"])),
                  ("points not object", lambda m: m.update(points=[1]))):
    m = copy.deepcopy(BASE)
    mut(m)
    check("E3 %s refused" % name, run(m) != [], run(m))
for raw, name in (("{not json", "not JSON"), ("[1,2]", "not object")):
    with open(MAN, "w") as fh:
        fh.write(raw)
    pr = CD.problems({"id": "T"}, {"dimensions": MAN}, REG)
    check("E3 manifest %s refused" % name, pr and pr[0].startswith("dimensions"), pr)
check("E3 manifest path missing refused",
      CD.problems({"id": "T"}, {"dimensions": "/no/dims.json"}, REG) != [])
for bad in (None, 3, True, ""):
    check("E3 manifest path %r refused" % (bad,),
          CD.problems({"id": "T"}, {"dimensions": bad}, REG) != [])
# narrowing: functions_under_test=judge drops save's fields/lifecycle
m = copy.deepcopy(BASE)
m["functions_under_test"] = [MOD + "::judge"]
ids = set(CD.required_items(m, REG)[0])
check("E3 narrowing drops save()'s items",
      "lifecycle:fresh" not in ids and "field:id" not in ids and "field:shaft_d" in ids, ids)
# G5 media + census
MEDIA = os.path.join(TMP, "media_mod.py")
with open(MEDIA, "w") as fh:
    fh.write("def go(cfg):\n    p = cfg['blend'] + 'shot.blend'\n"
             "    open(p + '.png', 'wb').write(b'')\n")
mm = {"files_under_test": [MEDIA], "tests": [TESTF]}
ids = set(CD.required_items(mm, REG)[0])
check("E3 G5 media writer needs dependency_census + census:media",
      {"dependency_census", "census:media", "lifecycle:fresh"} <= ids, ids)
mm["characteristics"] = []
mm["not_applicable"] = [{"id": i, "reason": "covered elsewhere for test"}
                        for i in ids if i not in ("dependency_census", "census:media")]
pr = CD.problems({"id": "T"}, dict(dimensions=_d) if False else
                 {"dimensions": (json.dump(mm, open(MAN, "w")) or MAN)}, REG)
check("E3 G5 missing dependency census refused", any("dependency_census" in x for x in pr), pr)
check("E3 G3 missing media census refused", any("census:media" in x for x in pr), pr)
DC = os.path.join(TMP, "deps.json")
json.dump({"libraries": [], "files": [], "scripts": []}, open(DC, "w"))
CEN = os.path.join(TMP, "census.txt")
open(CEN, "w").write("shot.blend\n")
mm["dependency_census"] = DC
mm["census"] = [{"kind": "media", "output": CEN}]
json.dump(mm, open(MAN, "w"))
check("E3 G5/G3 censuses present pass", CD.problems({"id": "T"}, {"dimensions": MAN}, REG) == [],
      CD.problems({"id": "T"}, {"dimensions": MAN}, REG))
pr = CD.problems({"id": "T", "started_at": "2099-01-01T00:00:00-05:00"},
                 {"dimensions": MAN}, REG)
check("E3 census older than job start refused", any("census:media" in x for x in pr), pr)
json.dump({"libraries": []}, open(DC, "w"))
check("E3 dependency census malformed refused",
      CD.problems({"id": "T"}, {"dimensions": MAN}, REG) != [])

# ------------------------------------------------------------------ E1
json.dump(BASE, open(MAN, "w"))
GOOD_CP = {"scope": "class", "boundary": "fixture boundary; out of scope: nothing else",
           "reference": "mod_under_test.py reference", "known_bad": "fixture known bad cases",
           "live_shape": "fixture live shape here", "enumeration": "mechanical enumeration test fixture"}
STARTS = {"pre": "2026-12-25T17:00:00-05:00", "post": "2026-12-25T18:30:00-05:00",
          "absent": None, "garbage": "yesterday", "epoch_pre": 1798236000.0,
          "naive": "2026-12-25T17:00:00", "bool": True}
PRE_TS = 1798238700.0  # 2026-12-25T17:45:00-05:00, written independently
n_e1 = 0
for scope in ("class", "single"):
    for typ in ("build", "research+build", "review", "research", "ops"):
        for dims in ("absent", "good", "bad"):
            for sname, sv in STARTS.items():
                n_e1 += 1
                cp = dict(GOOD_CP, scope=scope)
                if dims == "good":
                    cp["dimensions"] = MAN
                elif dims == "bad":
                    cp["dimensions"] = "/no/such/dims.json"
                j = {"id": "SYS-FIX-1", "type": typ, "kind": "system", "request": "H1",
                     "status": "running", "claim_proof": cp}
                if sv is not None:
                    j["started_at"] = sv
                pr = [x for x in focus.claim_proof_problems(j, REG)
                      if "dimensions" in x]
                is_build = "build" in typ.split("+")
                pre = (isinstance(sv, (int, float)) and not isinstance(sv, bool)
                       and sv < PRE_TS) or sname == "pre"
                expect_refused = scope == "class" and is_build and (
                    dims == "bad" or (dims == "absent" and not pre))
                check("E1 %s/%s/%s/%s" % (scope, typ, dims, sname),
                      bool(pr) == expect_refused, pr)
print("E1 cells", n_e1)
check("E1 CUTOVER oracle agrees", abs(CD.CUTOVER_TS - PRE_TS) < 1, CD.CUTOVER_TS)

# ------------------------------------------------------------------ E4 real holes
OPS = HERE
# DRAFT-POLICY-3 H1: render-policy line updated in 2 of 4 skills
m = {"files_under_test": [os.path.join(OPS, "render_policy.py"),
                          os.path.join(SK, "worker_ops/SKILL.md")], "tests": [TESTF],
     "points": {"RENDER POLICY:": [os.path.join(SK, "worker_ops/SKILL.md"),
                                   os.path.join(SK, "section_zero_standards/SKILL.md")]}}
_, pr = CD.required_items(m, REG)
check("E4 DRAFT-POLICY-3 H1: missed skills forced (prefix auto-derived from the edited skill)",
      any("'RENDER POLICY:'" in x and "worker_build/SKILL.md" in x
          and "section_zero_unit_upgrade" in x for x in pr), pr)
# KIT-STAGING-5: shaft_d and length were left out of the hand enumeration
KS = os.path.join(PROJ, "kit")  # merged KIT-MERGE-STAGING; staging copies retired
m = {"files_under_test": [os.path.join(KS, "arrow_seat.py"), os.path.join(KS, "world_sizing.py")],
     "tests": [TESTF]}
ids = set(CD.required_items(m, REG)[0])
check("E4 KIT-STAGING-5: shaft_d and length derived", {"field:shaft_d", "field:length",
                                                       "field:overlap"} <= ids, sorted(ids)[:40])
# DRAFT-PRESET-2: linked libraries decide the picture -> dependency census
m = {"files_under_test": [os.path.join(PROJ, "draft/draft_preset.py")], "tests": [TESTF]}
ids = set(CD.required_items(m, REG)[0])
check("E4 DRAFT-PRESET-2: dependency census required", "dependency_census" in ids, sorted(ids)[:40])
# SYS-DRAFT-POLICY r1: superseded status unprobed -> live status census
with open(os.path.join(OPS, "jobs.json")) as fh:
    LIVE = json.load(fh)
m = {"files_under_test": [os.path.join(OPS, "drift_check.py")],
     "functions_under_test": [os.path.join(OPS, "drift_check.py") + "::_estimate_open"],
     "tests": [TESTF]}
ids = set(CD.required_items(m, LIVE)[0])
check("E4 SYS-DRAFT-POLICY r1: live:status=superseded forced", "live:status=superseded" in ids, ids)
# SPEC-SKELETON-2: pin citing a file the reference does not name
AUD = os.path.join(PROJ, "kit/audio.py")
lines = open(AUD).read().splitlines()
ln = next(i for i, l in enumerate(lines, 1) if "def build_unit_audio" in l)
m = copy.deepcopy(BASE)
m["pins"] = [{"value": "build_unit_audio", "cite": "%s:%d" % (AUD, ln)}]
pr = run(m, {"reference": "kit/build_unit.py and Unit 2 spec values"})
check("E4 SPEC-SKELETON-2: pin outside reference refused", any("G3b" in x for x in pr), pr)
check("E4 SPEC-SKELETON-2: pin with reference named passes",
      run(m, {"reference": "kit/audio.py signature"}) == [])

# ------------------------------------------------------------------ E5 live
import jobsdb  # noqa: E402
try:
    jobsdb.validate(copy.deepcopy(LIVE))
    ok = True
except Exception as e:  # noqa: BLE001
    ok, err = False, e
check("E5 live register validates under the new gate", ok, locals().get("err"))
rows = CD.manifest_needed(LIVE, focus.is_class_build)
for jid, st, why in rows:
    jj = next(x for x in LIVE["jobs"] if x["id"] == jid)
    if why == "grandfathered":
        check("E5 %s grandfathered has pre-cutover start" % jid,
              CD.parse_ts(jj.get("started_at")) < PRE_TS)
    else:
        check("E5 %s needing manifest is blocked at launch" % jid,
              any("dimensions" in x for x in focus.claim_proof_problems(
                  dict(jj, status="running", started_at="2026-12-25T18:00:00-05:00"), LIVE)))
print("E5 rollout list:", rows)

# ------------------------------------------------------------------ E6 catalogue
def gate(mut):
    with open(MAN, "w") as fh:
        json.dump(mut, fh)
    return CD.problems({"id": "T"}, {"dimensions": MAN,
                                     "reference": "mod_under_test.py reference"}, REG) == []


def _line(pat):
    src = open(os.path.join(HERE, "claim_dims.py")).read().splitlines()
    return "claim_dims.py:%d" % next(n for n, l in enumerate(src, 1) if pat in l)


C_ORDER = _line('chars[c["id"]] = c.get("cases")')
C_STRIP = _line("p = os.path.expanduser(p.strip())")
C_READS = _line("k = read_keys(nodes)")
ALLOW = {}
nch = len(BASE["characteristics"])
for a in range(nch):
    for b in range(a + 1, nch):
        ALLOW[("identity_swap_count_preserving",
               "characteristics entries %d/%d swapped" % (a, b))] = \
            "equivalent: characteristics are keyed by id, order is not read (%s)" % C_ORDER
for lab in ("files_under_test padded string entry 0", "tests padded string entry 0",
            "points.%r padded string entry 0" % P1, "points.%r padded string entry 1" % P1,
            "points.%r padded string entry 0" % PREFIX, "points.%r padded string entry 1" % PREFIX):
    ALLOW[("malformed_mixed_entries", lab)] = \
        "equivalent: paths are stripped before use (%s)" % C_STRIP
for lab in ("files_under_test padded string entry 1",):
    ALLOW[("malformed_mixed_entries", lab)] = \
        "equivalent: paths are stripped before use (%s)" % C_STRIP
for path, val in (("files_under_test.0", MOD), ("files_under_test.1", OTHER), ("tests.0", TESTF),
                  ("edits.0.file", MOD), ("points.%r.0" % P1, MOD), ("points.%r.1" % P1, OTHER2),
                  ("points.%r.0" % PREFIX, OTHER), ("points.%r.1" % PREFIX, OTHER3)):
    ALLOW[("enum_and_spelling", "%s string -> %r" % (path, " %s " % val))] = \
        "equivalent: paths are stripped before use (%s)" % C_STRIP
ALLOW[("wrong_container", "<root> entry 0 duplicated 'tests' -> 'files_under_test'")] = \
    ("equivalent for this fixture: the test file reads no keys, so adding it to "
     "files_under_test derives no new items (%s)" % C_READS)
try:
    NA = ("declared_evidence_skipped", "bool_fraction_as_int", "nonfinite_value",
          "boundary_and_span", "timestamp_value", "matrix_improper",
          "tolerance_perturbation", "extent_vs_origin")
    # not applicable: the manifest carries no numbers, timestamps, spans,
    # matrices, tolerances, extents or declared-evidence lists
    REP = kb.assert_all_fail(gate, BASE, allow_surviving=ALLOW, allow_not_applicable=NA)
    n_mut = sum(r["mutants"] for r in REP.values())
    na = sorted(s for s, r in REP.items() if r.get("not_applicable"))
    check("E6 catalogue assert_all_fail", True)
    print("E6 mutants %d, allowed survivors %d, not-applicable shapes %s"
          % (n_mut, len(ALLOW), na))
except AssertionError as e:
    check("E6 catalogue assert_all_fail", False, str(e)[:1500])
    print(str(e)[:3000])

shutil.rmtree(TMP, ignore_errors=True)
print("PASS %d FAIL %d" % (NPASS[0], len(FAIL)))
print("ALL PASS" if not FAIL else "FAILURES: %s" % FAIL[:20])
sys.exit(1 if FAIL else 0)
