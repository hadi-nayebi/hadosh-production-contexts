"""SYS-PROSE-COUNT-DRIFT-3 probe: strength monotonicity judged on
the recorded shape, not current validity (REV-SYS-PROSE-COUNT-
DRIFT-2 must-fix: invalidate-then-weaken accepted).

Run from PROJ: python3 work/sys-prose-count-drift-3/probe.py
Synthetic before/after jobs through jobsdb.prose_count_problems;
files are real copies under this folder's tmp/ (never live
evidence). The live U4-NAMING-EMPHASIS-AUDIT record is read from
jobs.json and replayed as before/after shapes only -- nothing
is written to the register.
"""
import copy, json, os, shutil, sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
# PROSE_PROBE_JOBSDB_DIR points at pre/ to replay the
# known-bad against the pre-fix gate
sys.path.insert(0, os.environ.get("PROSE_PROBE_JOBSDB_DIR", OPS))
import jobsdb

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "tmp")
shutil.rmtree(TMP, ignore_errors=True)
os.makedirs(TMP)
rel = "work/sys-prose-count-drift-3/tmp"


def w(name, text):
    with open(os.path.join(TMP, name), "w") as f:
        f.write(text)
    return f"{rel}/{name}"


readme = w("README.md", "rows 42 done in 2026\n")
other = w("OTHER.md", "rows 7 done\n")
log = w("run.log", "rows 42\nrows 7\n")


def entry(path, logs, exempt=None):
    return {"path": path, "cwd": "PROJ", "logs": logs,
            "exempt": exempt or []}


FILES = {"files": [entry(readme, [log],
                         [{"token": "2026", "reason": "date"}])]}
FILES2 = {"files": FILES["files"] + [entry(other, [log])]}
NONE = {"claim": "none", "reason": "no prose counts"}


def job(rec, typ="build", status="done"):
    j = {"id": "PROBE", "type": typ, "status": status}
    if rec is not None:
        j["prose_count_evidence"] = copy.deepcopy(rec)
    return j


results = []


def check(name, before, after, expect_refused):
    probs = jobsdb.prose_count_problems([before],
                                        {"jobs": [after]})
    refused = bool(probs)
    ok = refused == expect_refused
    print(f"{'PASS' if ok else 'FAIL'} {name} -> "
          f"{'REFUSED' if refused else 'ACCEPTED'}"
          + (f" {probs}" if probs else ""))
    results.append(ok)


# --- invalidate, then weaken: every invalidation route -----------
# (a) prose edited so a token is unbound
w("README.md", "rows 42 done in 2026\nnew count 99\n")
check("prose-edited files->none", job(FILES), job(NONE), True)
check("prose-edited files->padded none", job(FILES),
      job({"claim": " none ", "reason": "x"}), True)
check("prose-edited entry drop", job(FILES2), job(FILES), True)
check("prose-edited record removed", job(FILES), job(None), True)
check("prose-edited unchanged unrelated", job(FILES),
      job(FILES), False)
repaired = {"files": [entry(readme, [log],
                            [{"token": "2026", "reason": "date"},
                             {"token": "99", "reason": "probe"}])]}
check("prose-edited repair by exemption", job(FILES),
      job(repaired), False)
w("README.md", "rows 42 done in 2026\n")

# (b) log deleted
os.unlink(os.path.join(TMP, "run.log"))
check("log-deleted files->none", job(FILES), job(NONE), True)
check("log-deleted entry drop", job(FILES2), job(FILES), True)
check("log-deleted unchanged unrelated", job(FILES),
      job(FILES), False)
newlog = w("run2.log", "rows 42\nrows 7\n")
check("log-deleted repair by new log", job(FILES),
      job({"files": [entry(readme, [newlog],
                           [{"token": "2026",
                             "reason": "date"}])]}), False)
w("run.log", "rows 42\nrows 7\n")

# (c) exemption stale (prose edited, exempt token gone)
w("README.md", "rows 42 done\n")
check("stale-exempt files->none", job(FILES), job(NONE), True)
check("stale-exempt entry drop", job(FILES2), job(FILES), True)
check("stale-exempt unchanged unrelated", job(FILES),
      job(FILES), False)
check("stale-exempt repair drop exemption", job(FILES),
      job({"files": [entry(readme, [log])]}), False)
w("README.md", "rows 42 done in 2026\n")

# (d) prose file itself deleted: identity unresolvable, the
# declared path still names the entry
os.unlink(os.path.join(TMP, "README.md"))
check("prose-deleted files->none", job(FILES), job(NONE), True)
check("prose-deleted entry drop", job(FILES2), job(FILES), True)
check("prose-deleted unchanged unrelated", job(FILES),
      job(FILES), False)
w("README.md", "rows 42 done in 2026\n")
# recreated at the same declared path (new inode): kept entry
check("prose-recreated same path kept", job(FILES),
      job(FILES), False)

# --- recorded shape edges -----------------------------------------
# files-form but currently invalid shapes stay files-form
check("files-empty -> none", job({"files": []}), job(NONE), True)
check("files-empty -> repaired files", job({"files": []}),
      job(FILES), False)
check("files-nonlist -> none", job({"files": "x"}),
      job(NONE), True)
check("none+files -> none", job({"claim": "none", "reason": "x",
                                 "files": FILES["files"]}),
      job(NONE), True)
# recorded none: strengthen or stay, never removed/bogus
check("none -> removed", job(NONE), job(None), True)
check("none -> bogus claim", job(NONE),
      job({"claim": "some", "reason": "x"}), True)
check("none -> files strengthening", job(NONE), job(FILES),
      False)
check("none invalid reason -> repaired none",
      job({"claim": "none"}), job(NONE), False)
check("none invalid reason -> removed",
      job({"claim": "none"}), job(None), True)
# no recorded strength: repair of a bogus record stays allowed
check("bogus record -> none repair", job({"claim": "some"}),
      job(NONE), False)
check("bogus record unchanged unrelated", job({"claim": "some"}),
      job({"claim": "some"}), False)
# valid-record weakening still refused (round-2 shapes)
check("valid files->none", job(FILES), job(NONE), True)
check("valid entry drop", job(FILES2), job(FILES), True)
check("valid files->files add entry", job(FILES), job(FILES2),
      False)

# --- live shape: U4-NAMING-EMPHASIS-AUDIT record ------------------
reg = json.load(open(os.path.join(OPS, "jobs.json")))
live = [j for j in reg["jobs"]
        if j["id"] == "U4-NAMING-EMPHASIS-AUDIT"][0]
live_rec = live["prose_count_evidence"]
live_probs = jobsdb.prose_count_record_problems(live_rec)
print(f"live U4-NAMING-EMPHASIS-AUDIT record invalid: "
      f"{bool(live_probs)} {live_probs}")
before = {"id": live["id"], "type": live["type"],
          "status": live["status"],
          "prose_count_evidence": copy.deepcopy(live_rec)}
after_none = dict(before, prose_count_evidence=copy.deepcopy(NONE))
check("live naming-audit files->none", before, after_none, True)
check("live naming-audit unchanged unrelated", before,
      copy.deepcopy(before), False)

# --- entry matching edges -----------------------------------------
os.rename(os.path.join(TMP, "OTHER.md"),
          os.path.join(TMP, "RENAMED.md"))
# renamed before the edit: the recorded path no longer
# resolves, so identity cannot prove sameness -- fail closed
# (add the renamed entry, never replace the recorded one)
check("entry renamed before edit refused", job(FILES2),
      job({"files": FILES["files"] + [
          entry(f"{rel}/RENAMED.md", [log])]}), True)
check("entry renamed added not replaced", job(FILES2),
      job({"files": FILES2["files"] + [
          entry(f"{rel}/RENAMED.md", [log])]}), False)
os.rename(os.path.join(TMP, "RENAMED.md"),
          os.path.join(TMP, "OTHER.md"))
w("COPY.md", "rows 7 done\n")
check("entry swap identical copy", job(FILES2),
      job({"files": FILES["files"] + [
          entry(f"{rel}/COPY.md", [log])]}), True)
dup = {"files": [entry(other, [log]), entry(other, [log])]}
check("duplicate entry one dropped", job(dup),
      job({"files": [entry(other, [log])]}), True)
malformed = {"files": [entry(readme, [log],
                             [{"token": "2026",
                               "reason": "date"}]),
                       {"cwd": "PROJ", "logs": [log]}]}
check("malformed entry dropped", job(malformed), job(FILES),
      True)
check("malformed entry kept unchanged", job(malformed),
      job(malformed), False)
check("unhashable after entry", job(FILES),
      job({"files": [{"path": ["x"], "cwd": ["PROJ"],
                      "logs": [log], "exempt": []}]}), True)
check("files-dict -> none", job({"files": {"a": 1}}),
      job(NONE), True)
check("files-dict -> repaired files", job({"files": {"a": 1}}),
      job(FILES), False)

print(f"PROBE PASS {sum(results)} FAIL "
      f"{len(results) - sum(results)}")
sys.exit(0 if all(results) else 1)
