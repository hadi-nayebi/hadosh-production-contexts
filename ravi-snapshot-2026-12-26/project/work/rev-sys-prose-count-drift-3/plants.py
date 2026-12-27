"""Reviewer unseen plants for REV-SYS-PROSE-COUNT-DRIFT-3.
Run from PROJ: python3 work/rev-sys-prose-count-drift-3/plants.py
Synthetic before/after through jobsdb.prose_count_problems; real
files under this folder's tmp/. Nothing written to the register.
"""
import copy, os, shutil, sys
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "tmp")
shutil.rmtree(TMP, ignore_errors=True)
os.makedirs(TMP)
rel = "work/rev-sys-prose-count-drift-3/tmp"

def w(name, text):
    with open(os.path.join(TMP, name), "w") as f:
        f.write(text)
    return f"{rel}/{name}"

readme = w("README.md", "rows 42 done\nnew count 99\n")  # invalid: 99 unbound
other = w("OTHER.md", "rows 7 done\n")
log = w("run.log", "rows 42\nrows 7\n")

def entry(path, logs=None, exempt=None, cwd="PROJ"):
    return {"path": path, "cwd": cwd,
            "logs": [log] if logs is None else logs,
            "exempt": exempt or []}

FILES = {"files": [entry(readme)]}
FILES2 = {"files": [entry(readme), entry(other)]}
NONE = {"claim": "none", "reason": "x"}

def job(rec, typ="build", status="done"):
    j = {"id": "PLANT", "type": typ, "status": status}
    if rec is not None:
        j["prose_count_evidence"] = copy.deepcopy(rec)
    return j

results = []
def check(name, before, after, expect_refused):
    try:
        probs = jobsdb.prose_count_problems([before], {"jobs": [after]})
    except Exception as exc:  # never raises is part of the claim
        print(f"FAIL {name} -> RAISED {type(exc).__name__}: {exc}")
        results.append(False)
        return
    refused = bool(probs)
    ok = refused == expect_refused
    print(f"{'PASS' if ok else 'FAIL'} {name} -> "
          f"{'REFUSED' if refused else 'ACCEPTED'}"
          + (f" {probs}" if probs else ""))
    results.append(ok)

# unseen claim spellings on the weakening side
check("invalid files -> claim NONE uppercase", job(FILES),
      job({"claim": "NONE", "reason": "x"}), True)
check("invalid files -> claim None titlecase", job(FILES),
      job({"claim": "None", "reason": "x"}), True)
check("invalid files -> claim none tab-padded", job(FILES),
      job({"claim": "\tnone\n", "reason": "x"}), True)
check("invalid files -> claim unhashable list", job(FILES),
      job({"claim": ["none"], "reason": "x"}), True)
# bogus recorded claim never had strength: repair/removal allowed
check("recorded claim NONE -> removed (bogus repair)",
      job({"claim": "NONE", "reason": "x"}), job(None), False)
check("recorded claim NONE -> none repair",
      job({"claim": "NONE", "reason": "x"}), job(NONE), False)
# none strengthening must not land on an invalid emptier shape
check("valid none -> files-empty", job(NONE),
      job({"files": []}), True)
check("valid none -> files-nonlist", job(NONE),
      job({"files": "x"}), True)
# duplicate-kept masking a dropped sibling entry
check("drop OTHER duplicate README kept", job(FILES2),
      job({"files": [entry(readme), entry(readme)]}), True)
# same file, respelled declared path: identity keeps the entry
check("entry respelled ./ kept by identity", job(FILES),
      job({"files": [entry("./" + readme)]}), False)
# cwd flip same path string: different declared entry, refused
check("entry cwd PROJ->OPS same path", job(FILES),
      job({"files": [entry(readme, cwd="OPS")]}), True)
# malformed recorded entry dropped
check("malformed path-int entry dropped",
      job({"files": [entry(readme), {"path": 123, "cwd": "PROJ",
                                     "logs": [log], "exempt": []}]}),
      job(FILES), True)
# unhashable shapes never raise
check("unhashable cwd both sides unchanged",
      job({"files": [entry(readme, cwd=["PROJ"])]}),
      job({"files": [entry(readme, cwd=["PROJ"])]}), False)
check("prev record list -> none repair", job(["files"]),
      job(NONE), False)
check("prev record string -> removed", job("none"), job(None),
      False)
# re-type evasion in the weakening edit
check("retype build->review invalid files->none",
      job(FILES), job(NONE, typ="review"), True)
check("retype build->ops invalid files->none",
      job(FILES), job(NONE, typ="ops"), True)
# entering transition with weakened record
check("entering done scheduled invalid files->none",
      job(FILES, status="scheduled"), job(NONE, status="done"),
      True)
# within-entry weakening on an already-invalid record: the named
# limit (log-swap / exemption-addition). Record what happens.
check("LIMIT invalid files logs emptied entry kept", job(FILES),
      job({"files": [entry(readme, logs=[])]}), False)
check("LIMIT invalid files exempt-everything entry kept",
      job(FILES),
      job({"files": [entry(readme, exempt=[
          {"token": "42", "reason": "x"},
          {"token": "99", "reason": "x"}])]}), False)
# ...but on a currently-valid record the same moves invalidate
w("README.md", "rows 42 done\n")
check("valid files logs emptied", job(FILES),
      job({"files": [entry(readme, logs=[])]}), True)
check("valid files exempt-addition stale-free",
      job(FILES),
      job({"files": [entry(readme, exempt=[
          {"token": "42", "reason": "x"}])]}), False)

print(f"PLANTS PASS {sum(results)} FAIL {len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
