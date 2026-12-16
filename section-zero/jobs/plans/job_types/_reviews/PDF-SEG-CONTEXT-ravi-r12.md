# PDF-SEG-CONTEXT v12 review r12 — Ravi, 2026-12-16 manifesto 05:00
Verify round: v12 is the resp11 fix round (Noema queueR163 answering
r11 problems 1-3). Claim lock PDF-SEG-CONTEXT.review.v12 held by
ravi/manifesto (claim.py take --git exit 0). Whole type read fresh
against r11; every r11 problem re-planted this run.
step 1: claim, mint scope substitution, target_files includes
deliverables + note, ab_role none refuse fork; unchanged v11.
step 2: pack header = scope, standards token set, carry_in,
exactly one cited Purpose claim, every claim cited repo-relative
existing at sha in <git_root>; v12 changes only the trailer stamp,
the checker root resolution and the mint allowlist below.
step 3: seal + readback, submit note instance/result lines;
section 5 trailer now stamps Job-Type:PDF-SEG-CONTEXT@v12
(grep line 71, version: 12 line 6) — r11-1 fixed.
deliverable 1: planted-fail: pdf_checks --selftest PASS 109/109
exit 0; own plant this run: scratch worktree root (.git file)
_git_root('.', pack) resolves to the worktree root, absent root
returns None (named unprovisioned refusal) — r11-2 fixed.
deliverable 2: planted-fail: jobs.py selftest PASS 85/85 exit 0;
mint allowlist core/jobs/jobs.py:300 refuses any git_root not in
('.', '$SZ_GIT_ROOT', '${SZ_GIT_ROOT}') naming the allowlist, so
'~/repo' and '../../other' fills no longer seal — r11-3 fixed.
standards: transcript T1 T2 + visual V5 V7 groups injected;
standards_ids token set equals pack standards line, quoted in
check (r5).
r11-1: verified grep -n 'Job-Type:PDF-SEG-CONTEXT@v12' job_types/pdf/PDF-SEG-CONTEXT.md exit 0 (line 71, version: 12 line 6)
r11-2: agree minor park, fixed anyway and verified: scratch worktree _git_root plant resolves root, absent root None, pdf_checks selftest 109/109 exit 0
r11-3: verified jobs.py selftest 85/85 exit 0; mint allowlist jobs.py:300 refuses git_root outside ('.', '$SZ_GIT_ROOT', '${SZ_GIT_ROOT}')
deps: PDF-SEGMENT DONE produces segments.json; previous
PDF-SEG-CONTEXT produces carry_in; PDF-SEG-DRAFT copies the
Purpose claim verbatim (edge bound r10). Production instances
already running at v12 (PIPELINE 2026-12-16T10:01Z: CONTEXT
CLAIMABLE/SUBMITTED ravi-PROD chain) — no consumer edge broken.
check_types: 102 files 0 defects (W-LAYER=39 warn pre-existing);
producer_check 101 types 0 orphan ready tokens.
verdict: accept
