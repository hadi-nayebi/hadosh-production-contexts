import json, subprocess, sys, pathlib
OPS = pathlib.Path.home()/"workspace/goals/section-zero-blender-film/hidden_files/ops"
SKILL = pathlib.Path.home()/"workspace/custom-skills/worker_review/SKILL.md"
d = json.load(open(OPS/"jobs.json")); by = {j["id"]: j for j in d["jobs"]}
fails = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + detail if detail else ""))
    if not ok: fails.append(name)
base, rev, redo = by.get("SYS-REVIEW-METHOD"), by.get("REV-SYS-REVIEW-METHOD"), by.get("REDO-SYS-REVIEW-METHOD")
check("base_done_shortcut", bool(base) and base.get("status")=="done" and base.get("method_verdict")=="shortcut")
check("base_redo_closure_recorded", bool(base) and "fixed in the review itself" in str(base.get("redo_closure","")))
check("review_done", bool(rev) and rev.get("status")=="done" and rev.get("reviews")==["SYS-REVIEW-METHOD"])
check("redo_entry", bool(redo) and redo.get("redo_of")=="SYS-REVIEW-METHOD" and redo.get("unit")==["all"])
redos = [j["id"] for j in d["jobs"] if j.get("redo_of")=="SYS-REVIEW-METHOD"]
print("redo_count", len(redos), redos)
check("exactly_one_redo", redos == ["REDO-SYS-REVIEW-METHOD"])
text = SKILL.read_text()
check("command_form_from_ops", "from OPS `python3 review-method/archive_report.py --check`" in text)
check("old_bad_form_absent", "python3 review-method/archive_report.py (cwd ops)" not in text)
r = subprocess.run([sys.executable, "review-method/archive_report.py", "--check"], cwd=OPS, capture_output=True, text=True)
print("archive_report_check_rc", r.returncode)
print((r.stdout + r.stderr).strip()[:500])
check("archive_report_rc0", r.returncode == 0)
print("FAILURES", fails if fails else "none")
sys.exit(1 if fails else 0)
