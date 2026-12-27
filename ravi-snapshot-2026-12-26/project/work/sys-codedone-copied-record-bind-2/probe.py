"""Own-evidence floor probe (SYS-CODEDONE-COPIED-RECORD-BIND-2).

Through jobsdb.update on temp registers. The three reviewer plants
(REV-SYS-CODEDONE-COPIED-RECORD-BIND) plus controls and same-family
shapes: bound copy + duplicated copied derived, bound copy + third-job
bound derived, source deleted in the entering edit, two jobs appending
the identical new hostile in one edit. Controls that must stay accepted:
own hostile same edit, own bound derived same edit, own hostile recorded
earlier, bound copy + own hostile, duplicate of an own recorded entry
(floor met by the original), register-only derived_none/hostile_na
reasons (no entries to copy; review judges the reasons).
"""
import copy, json, os, sys, tempfile
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb

CP = dict(scope="single", boundary="in scope: probe; out of scope: rest",
          reference="U3-COMPARE-HARDEN-2 code-done refusal Dec 26 2026",
          known_bad="copied record enters code-done with zero own entries",
          live_shape="held build job carrying a copied code_done record")
LOG = os.path.join(tempfile.mkdtemp(), "bind.log")
open(LOG, "w").write("LIVE problems 479 intended 0\n")


def derived(c):
    return dict(claim=c, source="probe", basis="rows", cwd="OPS",
                command="python3 jobsdb.py check", log=LOG)


COPIED = dict(derived=[derived("probes: 13 silent PASS")],
              hostile=[dict(shape="missing",
                            result="refused by name: probe")])
BOUND = dict(derived=[derived("LIVE problems 479 intended 0")],
             hostile=[dict(shape="missing",
                           result="refused by name: probe")])
THIRD_H = dict(shape="other", result="refused by name: third")
THIRD = dict(derived=[derived("third claim 479")], hostile=[THIRD_H])
OWN_H = dict(shape="own", result="refused by name: own")
EMPTY_OK = dict(derived=[], derived_none="register-only closure, no work",
                hostile=[], hostile_na="no check built")


def job(**kw):
    j = dict(id="PROBE-BUILD", type="build", status="held", worker="p",
             est_min=5, claim_proof=copy.deepcopy(CP),
             started_at="2026-12-26T01:00:00-05:00", kind="system",
             hold="probe hold waiting gate")
    j.update(kw)
    return j


REV = dict(id="REV-PROBE-BUILD", type="review", status="scheduled",
           reviews=["PROBE-BUILD"], est_min=5,
           claim_proof=copy.deepcopy(CP))


def src(rec, jid="PROBE-SOURCE"):
    return job(id=jid, status="done", code_done=copy.deepcopy(rec),
               finished_at="2026-12-26T02:00:00-05:00")


def run(before, mut):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": before}).encode())
    os.close(fd)
    try:
        jobsdb.update(mut, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


fails = []


def chk(name, got, want, msg=""):
    print(("PASS " if got == want else "FAIL ") + name +
          f" got={'accept' if got else 'refuse'}"
          f" want={'accept' if want else 'refuse'}" +
          ("" if got == want else " " + msg[:240]))
    if got != want:
        fails.append(name)


def enter(d):
    d["jobs"][0]["status"] = "code-done"


def append_entry(key, entry):
    def mut(d):
        d["jobs"][0]["code_done"][key].append(copy.deepcopy(entry))
        d["jobs"][0]["status"] = "code-done"
    return mut


# --- reviewer plants: must refuse ---
ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(BOUND),
             copy.deepcopy(REV)], enter)
chk("plant1 bound pure copy zero new", ok, False, m)
ok, m = run([job(code_done=copy.deepcopy(COPIED)), src(COPIED),
             copy.deepcopy(REV)],
            append_entry("hostile", COPIED["hostile"][0]))
chk("plant2 unbound copy + duplicate copied hostile", ok, False, m)
ok, m = run([job(code_done=copy.deepcopy(COPIED)), src(COPIED),
             src(THIRD, "PROBE-THIRD"), copy.deepcopy(REV)],
            append_entry("hostile", THIRD_H))
chk("plant3 unbound copy + third-job hostile", ok, False, m)

# --- same family ---
ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(BOUND),
             copy.deepcopy(REV)],
            append_entry("derived", BOUND["derived"][0]))
chk("bound copy + duplicate copied derived", ok, False, m)
ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(BOUND),
             src(THIRD, "PROBE-THIRD"), copy.deepcopy(REV)],
            append_entry("derived", THIRD["derived"][0]))
chk("bound copy + third-job bound derived", ok, False, m)


def delete_src_enter(d):
    d["jobs"] = [j for j in d["jobs"] if j["id"] != "PROBE-SOURCE"]
    d["jobs"][0]["status"] = "code-done"


ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(BOUND),
             copy.deepcopy(REV)], delete_src_enter)
chk("bound pure copy + source deleted same edit", ok, False, m)


def both_append_same(d):
    for j in d["jobs"][:2]:
        j["code_done"]["hostile"].append(copy.deepcopy(OWN_H))
        j["status"] = "code-done"


twin = job(id="PROBE-TWIN", code_done=copy.deepcopy(COPIED))
rev2 = dict(REV, id="REV-PROBE-TWIN", reviews=["PROBE-TWIN"])
ok, m = run([job(code_done=copy.deepcopy(COPIED)), twin, src(COPIED),
             copy.deepcopy(REV), rev2], both_append_same)
chk("two jobs append identical new hostile one edit", ok, False, m)

# --- controls: must refuse / accept as before ---
ok, m = run([job(code_done=copy.deepcopy(COPIED)), src(COPIED),
             copy.deepcopy(REV)], enter)
chk("control unbound pure copy", ok, False, m)
ok, m = run([job(code_done=copy.deepcopy(COPIED)), src(COPIED),
             copy.deepcopy(REV)], append_entry("hostile", OWN_H))
chk("control own hostile same edit", ok, True, m)
ok, m = run([src(COPIED)],
            lambda d: d["jobs"].append(
                job(status="scheduled", code_done=copy.deepcopy(COPIED))))
chk("control new scheduled unbound copy", ok, False, m)
ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(BOUND),
             copy.deepcopy(REV)], append_entry("hostile", OWN_H))
chk("bound copy + own hostile same edit", ok, True, m)
own_earlier = job(code_done=copy.deepcopy(COPIED))
own_earlier["code_done"]["hostile"].append(copy.deepcopy(OWN_H))
ok, m = run([own_earlier, src(COPIED), copy.deepcopy(REV)], enter)
chk("own hostile recorded earlier", ok, True, m)
ok, m = run([copy.deepcopy(own_earlier), src(COPIED),
             copy.deepcopy(REV)], append_entry("hostile", OWN_H))
chk("duplicate of own recorded entry (original meets floor)",
    ok, True, m)
ok, m = run([job(code_done=copy.deepcopy(COPIED)), src(COPIED),
             copy.deepcopy(REV)],
            append_entry("derived", derived("own claim 479")))
chk("own bound derived same edit", ok, True, m)
ok, m = run([job(code_done=copy.deepcopy(EMPTY_OK)), src(EMPTY_OK),
             copy.deepcopy(REV)], enter)
chk("register-only reasons, no entries", ok, True, m)
ok, m = run([job(code_done=dict(derived=[], derived_none="no numbers",
                                hostile=[copy.deepcopy(
                                    COPIED["hostile"][0])])),
             src(COPIED), copy.deepcopy(REV)], enter)
chk("derived_none + copied hostile only", ok, False, m)

print("FAILURES:", fails if fails else "none")
raise SystemExit(1 if fails else 0)
