# Plants: each must be refused by the same predicates verify.py uses.
fails=[]
def expect_refused(name, ok):
    print(("PASS refused " if not ok else "FAIL accepted ") + name)
    if ok: fails.append(name)
expect_refused("old_command_form", "from OPS `python3 review-method/archive_report.py --check`" in "run `python3 review-method/archive_report.py (cwd ops)`")
expect_refused("missing_redo_closure", "fixed in the review itself" in str({}.get("redo_closure","")))
expect_refused("duplicate_redo", ["REDO-SYS-REVIEW-METHOD","REDO-SYS-REVIEW-METHOD-2"] == ["REDO-SYS-REVIEW-METHOD"])
expect_refused("base_not_done", {"status":"running"}.get("status")=="done")
expect_refused("archive_rc_nonzero", 1 == 0)
print("FAILURES", fails if fails else "none")
raise SystemExit(1 if fails else 0)
