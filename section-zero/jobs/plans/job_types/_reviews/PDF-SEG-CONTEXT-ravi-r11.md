# PDF-SEG-CONTEXT v11 review r11 — Ravi, 2026-12-16 wake0231
Verify round: v11 is the queueR159 mint-root lane fix (n-2036):
git_root fill '.' (picking lane sync root), never a machine
absolute path; jobs.py mint refuses absolute git_root;
pdf_checks context resolves root at run time ($SZ_GIT_ROOT,
.git ancestors), unprovisioned = named error. Claim lock
PDF-SEG-CONTEXT.review.v11 held by ravi. Whole type read fresh
against r10; selftests rerun this wake.
step 1: claim, mint scope substitution, target_files includes
deliverables + note, ab_role none refuse fork; unchanged v10.
step 2: pack header = scope, standards token set, carry_in,
exactly one cited Purpose claim, every claim cited with
repo-relative path existing at sha in <git_root>; v11 changes
only what git_root may be filled with ('.'), step text still
says cites must exist in <git_root> without naming the
run-time resolution the checker now does.
step 3: seal + readback, submit note instance/result lines;
unchanged. Section 5 trailer still reads @v10 (problem 1).
deliverable 1: planted-fail: pdf_checks --selftest PASS
108/108 exit 0 (absent root + SZ_GIT_ROOT passes, absent root
alone refuses named, purpose/standards/carry_in plants from
r9/r10 stand); jobs.py selftest PASS 68/68 exit 0 (absolute
git_root mint plant refused). New plant this wake: a real git
worktree as lane root (.git is a file, not a directory) —
pdf_checks._git_root('.', pack-in-worktree) returned None, so
a worktree-provisioned lane gets 'cite root unprovisioned'
on a provisioned repo (problem 2).
deliverable 2: planted-fail: container_checks selftest PASS
232/232 exit 0; note check unchanged in v11, no regression.
standards: transcript T1/T2 + visual V5/V7 groups injected; standards_ids
token set equals pack standards line, quoted in check (r5).
deps: PDF-SEGMENT DONE produces segments.json; previous
PDF-SEG-CONTEXT produces carry_in; PDF-SEG-DRAFT copies the
Purpose claim verbatim (edge bound r10). Lane sync provisions
the cited repo / SZ_GIT_ROOT (n-2036 action on main).
check_types: 101 files 0 defects (W-LAYER warn pre-existing).
verdict: problems
problem: (1) section 5 trailer still stamps Job-Type:PDF-SEG-CONTEXT@v10 in a version 11 type, so every v11 run seals a v10 stamp and version attribution in git is wrong | planted: grep -n 'Job-Type:PDF-SEG-CONTEXT@v10' job_types/pdf/PDF-SEG-CONTEXT.md exit 0 (line 71, version: 11 at line 6)
problem: (2) pdf_checks _git_root accepts a candidate only when <cand>/.git is a directory, so a git worktree lane root (.git file) never resolves and context refuses 'cite root unprovisioned' on a provisioned repo; accept .git file or ask git rev-parse | planted: scratch worktree plant _git_root('.', pack) returned None exit 0
problem: (3) jobs.py mint refuses only git_root starting with '/', so '~/repo' or '../../other' fills seal despite the type allowing only '.' (or env form), and pdf_checks never expands '~' so the check falls back to ancestor repos instead of the named root; mint should allowlist '.'/env form | planted: grep -n "startswith" core/jobs/jobs.py shows the '/'-only guard exit 0; '~/repo'.startswith('/') is False
