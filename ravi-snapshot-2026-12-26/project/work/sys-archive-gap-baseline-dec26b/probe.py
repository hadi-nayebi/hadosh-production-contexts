"""Hostile probes on temp copies: baseline removed / census mismatch /
malformed container / 3 rows after fix. Live files untouched.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/sys-archive-gap-baseline-dec26b/probe.py
"""
import json, os, shutil, subprocess, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
REPORT = os.path.join(OPS, "review-method", "archive_report.py")
KEYS = ["worker build rule 1", "checked copy vs live source",
        "worker review critical boundary value"]


def run(mutate):
    with tempfile.TemporaryDirectory() as td:
        os.mkdir(os.path.join(td, "review-method"))
        shutil.copy(os.path.join(OPS, "review-archive.jsonl"), td)
        shutil.copy(os.path.join(OPS, "review-escapes.jsonl"), td)
        os.symlink(os.path.join(OPS, "jobs.json"),
                   os.path.join(td, "jobs.json"))
        base = json.load(open(os.path.join(
            OPS, "review-method", "gap-baselines.json")))
        extra = mutate(base)
        with open(os.path.join(td, "review-method",
                               "gap-baselines.json"), "w") as f:
            json.dump(base, f)
        if isinstance(extra, str) and extra:
            with open(os.path.join(td, "review-archive.jsonl"), "a") as f:
                f.write(extra)
        p = subprocess.run([sys.executable, REPORT, "--check"], cwd=td,
                           capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr


def check(name, cond, out):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        print(out)
    return cond


ok = True
for key in KEYS:
    rc, out = run(lambda b, k=key: b.pop(k))
    label = {"worker build rule 1": "worker_build rule 1",
             "checked copy vs live source": "checked copy vs live source",
             "worker review critical boundary value":
                 "worker_review critical: boundary value"}[key]
    ok &= check(f"baseline removed re-fires gap: {key}",
                f"SKILL GAP: {label}" in out, out)
    rc, out = run(lambda b, k=key: b[k].update(
        count_at_fix=b[k]["count_at_fix"] + 1))
    ok &= check(f"count_at_fix off by one refused by name: {key}",
                rc == 1 and "BASELINE PROBLEM" in out and key in out, out)

rc, out = run(lambda b: b.update({"worker build rule 1": []}))
ok &= check("non-object baseline entry refused by name",
            rc == 1 and "BASELINE PROBLEM" in out, out)

new = "".join(json.dumps({
    "t": "2026-12-26T09:00:00-05:00", "review": "REV-PROBE",
    "finding": "probe", "repeat_key": "worker_build rule 1",
    "disposition": "dropped", "reason": "probe row"}) + "\n"
    for _ in range(3))
rc, out = run(lambda b: new)
ok &= check("3 rows after fix re-fire gap",
            "SKILL GAP: worker_build rule 1 seen 3 times since source fix"
            in out, out)

print("PROBE PASS" if ok else "PROBE FAIL")
sys.exit(0 if ok else 1)
