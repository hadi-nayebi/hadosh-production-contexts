"""Reviewer unseen-shape plants for SYS-PROSE-COUNT-DRIFT-2.
Run from PROJ: python3 work/rev-sys-prose-count-drift-2/plants.py
Uses jobsdb.prose_count_problems on synthetic before/after jobs;
files are real copies under this folder's tmp/ (never hardlinks
to live evidence)."""
import copy, os, shutil, sys
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "tmp")
shutil.rmtree(TMP, ignore_errors=True)
os.makedirs(TMP)
rel = "work/rev-sys-prose-count-drift-2/tmp"

def w(name, text):
    with open(os.path.join(TMP, name), "w") as f:
        f.write(text)
    return f"{rel}/{name}"

readme = w("README.md", "rows 42 done\n")
other = w("OTHER.md", "rows 7 done\n")
copyf = w("COPY.md", "rows 42 done\n")
log = w("run.log", "rows 42\nrows 7\n")
os.symlink(os.path.join(TMP, "README.md"), os.path.join(TMP, "link.md"))

def entry(path, logs):
    return {"path": path, "cwd": "PROJ", "logs": logs, "exempt": []}

FILES = {"files": [entry(readme, [log])]}
NONE = {"claim": "none", "reason": "no prose counts"}

def job(rec, typ="build", status="code-done"):
    j = {"id": "PLANT", "type": typ, "status": status}
    if rec is not None:
        j["prose_count_evidence"] = copy.deepcopy(rec)
    return j

def check(name, before, after, expect_refused):
    probs = jobsdb.prose_count_problems([before], {"jobs": [after]})
    refused = bool(probs)
    ok = refused == expect_refused
    print(f"{'PASS' if ok else 'FAIL'} {name} -> "
          f"{'REFUSED' if refused else 'ACCEPTED'} {probs}")
    return ok

results = []
# unseen: padded claim spelling of none as the weakening record
results.append(check("files->padded ' none '",
    job(FILES), job({"claim": " none ", "reason": "x"}), True))
# unseen: prose path is a symlink, log is the real file
results.append(check("prose symlink path, log real file",
    job(None, status="running"),
    job({"files": [entry(f"{rel}/link.md", [readme])]}), True))
# unseen: entry swapped for a byte-identical copy (new inode)
results.append(check("entry swap to identical copy",
    job(FILES), job({"files": [entry(copyf, [log])]}), True))
# unseen: cross-cwd self-log (OPS entry logs PROJ prose by traversal)
ops_entry = {"path": "review-method/README.md", "cwd": "OPS",
             "logs": ["../../../../projects/section-zero-blender/"
                      + readme], "exempt": []}
results.append(check("cross-cwd other declared prose as log",
    job(None, status="running"),
    job({"files": [entry(readme, [log]), ops_entry]}), True))
# unseen: claim none carrying files key (invalid shape)
results.append(check("files->none+files key",
    job(FILES),
    job({"claim": "none", "reason": "x", "files": FILES["files"]}),
    True))
# controls
results.append(check("bound files control",
    job(None, status="running"), job(FILES), False))
results.append(check("none->files strengthening",
    job(NONE), job(FILES), False))
results.append(check("files unchanged unrelated",
    job(FILES), job(FILES), False))
# observation shapes (printed, judged in README)
w("README.md", "rows 42 done\nnew count 99\n")  # prose now unbound
probs = jobsdb.prose_count_problems([job(FILES)], {"jobs": [job(NONE)]})
print(f"OBSERVE files->none after prose edited unbound -> "
      f"{'REFUSED' if probs else 'ACCEPTED'} {probs}")
w("README.md", "rows 42 done\n")
probs = jobsdb.prose_count_problems(
    [job(FILES, typ="review")], {"jobs": [job(NONE, typ="review")]})
print(f"OBSERVE files->none on review-typed job -> "
      f"{'REFUSED' if probs else 'ACCEPTED'} {probs}")
# weaken within kept entry: exempt every token
weak = {"files": [{"path": readme, "cwd": "PROJ", "logs": [log],
                   "exempt": [{"token": "42", "reason": "date"}]}]}
probs = jobsdb.prose_count_problems([job(FILES)], {"jobs": [job(weak)]})
print(f"OBSERVE files->files exempt-all-tokens -> "
      f"{'REFUSED' if probs else 'ACCEPTED'} {probs}")

print(f"PLANTS PASS {sum(results)} FAIL {len(results)-sum(results)}")
sys.exit(0 if all(results) else 1)
