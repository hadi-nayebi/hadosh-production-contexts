# REV-SYS-PROSE-COUNT-DRIFT — verdict: shortcut

Dec 26 2026. Re-ran builder probe (PROBE PASS 11 FAIL 0, diff-empty
vs probe.log), census (rows 7; jobs with record now 1, this job),
gate test under cpulock (ALL PASS, mutants 94), jobsdb check OK,
archive --check rc 0 (prose total 7, 0 since baseline 09:44:15).
CI report-tier classification and worker_build/worker_research
skill lines present. Live-row known-bad stands.

## Must-fix (c: record feeds a false bound/none claim downstream;
## task claims valid record monotonic)

1. Self-binding log accepted: prose file declared as its own log
   (also ./ spelling) binds every token to itself
   (plants.py/plants.log). A stored log that is the prose file is
   not command output; gate never compares log identity to prose
   identity. Redo: refuse by name when a resolved log path equals
   the prose path (any spelling), known-bad plants both spellings.
2. Files->none weakening accepted: a valid bound files record
   replaced after entry by claim none+reason passes; monotonicity
   checks validity only, so a still-valid emptier record weakens
   (code_done precedent). Redo: valid files record may not be
   replaced by claim none; none->files strengthening stays allowed.

Birthplace: gate validates record shape/binding, never record
identity (log vs prose) or record strength across edits. Lesson
folded into worker_build Lessons same hour.

## Covered right way
Absent record build/research/composite/re-type/born-code-done all
refuse; unbound 48/6 refuse; stale/duplicate/reasonless exempt
refuse; claim None capital refuses; baseline census-bound;
named limits accepted on builder evidence.

## Archive
Padded claim " none " and duplicate file entries accepted:
dropped/lesson, no consumer consequence (attestation spelling;
duplicate entry binds identically).
