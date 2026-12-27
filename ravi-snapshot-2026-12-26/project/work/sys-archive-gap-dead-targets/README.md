# SYS-ARCHIVE-GAP-DEAD-TARGETS

Cause: `disposition: job` names an owner job, but the archive had no resolved
transition. When the owner finished, `archive_report.py` listed the item as a dead
target forever (18 at 03:40 Dec 26, 20 by 03:54), indistinguishable from an owner
that closed without handling it. Repeat keys also split one gap by punctuation
spelling (`worker_build: fail closed by name` 8 + `worker_build fail-closed by
name` 3).

Fix, at source:
- `ops/review-method/archive_report.py`: owner open/code-done = live; owner done =
  resolved only with a verified row record
  `"resolved": {"by": "<target>", "t": ..., "evidence": ...}` (by == target,
  evidence non-empty), else dead by name; superseded/missing/unknown/duplicate
  owners and missing lesson paths dead. Repeat keys counted by canonical form
  (lowercase, non-alphanumeric runs = one space), spellings merged named in the
  report. Default report exits 0 always (report tier, never a Blender/draft
  gate); `--check` exits 1 on invalid disposition/dead target, run right after
  appending a row so a dead target fails at write time; unknown args rc 2.
- Live archive re-dispositioned (`redisposition.py`, line-based, untouched rows
  byte-identical, append-safe retry): 17 rows resolved with evidence (owner done
  + method_verdict right way, asserted in the script), 3 retargeted to live
  owners after verifying the done owner had NOT handled them:
  - line 17 cnt_txt -> new live job SYS-DASH-CNT-TXT-STATUSES (dashboard.py still
    omits held/waiting_blender_admission counts);
  - line 19 intended-difference objects=[] -> U3-COMPARE-HARDEN (objects still
    empty live; requirement appended to its task);
  - line 65 U4 extras gate -> U4-DUMP-EXTRAS (scheduled, before U4 spec fill).
- `worker_review` skill archive rule + `review-method/README.md`: resolved
  record, exact repeat_key spelling reuse, `--check` after append.

Derived commands (re-run right before code-done, logs beside this file):
- from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-archive-gap-dead-targets/probe.py`
- from OPS `python3 review-method/archive_report.py --check`

Named limits: resolution evidence is a verified-by record, not machine proof the
owner handled the item (same accident-guard family as the compare pin; the
re-disposition script asserted done + right-way verdict and each row was checked
against its owner task/live state by hand). `fail-closed by name` without the
worker_build prefix (1 row) does not merge mechanically; canonicalisation is
punctuation/case only, never a spelling list. Skill-gap counts themselves
(fail-closed 11 merged, rule 1 x6, named-limit x5) are not closed by this job;
they are the source-fix signal for briefs/skills/tools, already partly gated by
the code_done evidence gate (SYS-ARCHIVE-SKILL-GAP-SOURCE-2).
