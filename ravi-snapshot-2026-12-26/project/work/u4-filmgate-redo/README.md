# U4-FILMGATE-RETIME-REDO (Dec 26 2026) — REV-U4-FILMGATE-RETIME must-fixes

Changed: kit/retime_scene.py, draft/retime_record.py, draft/selftest_draft.py, draft/DRAFT-METHOD.md
(backups with sha256 in backup/). Edits atomic (temp file then rename); no Blender run.

Must-fix one, hash-bound provenance: kit/retime_scene.py hashes the source before editing into the
report as src_sha256, saves the copy, hashes it after save as dst_sha256, and only then writes the
report beside the copy (a curve-mismatch failure still writes a report, without dst_sha256, and saves
nothing). draft/retime_record.py refuses by name when either file no longer hashes to the report
value, and when the report carries no sha256 binding at all (predates the fix: re-run the retime).
The old output-older-than-report mtime refusal is superseded by the dst hash, since the report is
now written after the save and is therefore newer than the output; the source-modified-after-report
refusal stays.

Must-fix two, pinned intended pauses: draft/retime_record.py takes --pauses and refuses by name on
any mismatch with the report edit list, and on a malformed list. The documented record command in
draft/DRAFT-METHOD.md now pins the exact list from draft/u4/chunks.json, ending the documented
record command with --expect 1950 --pauses '[[119, -9], [1290, -3]]'.

Evidence: from PROJ `python3 work/u4-filmgate-redo/probe.py` -> probe.log (isolated copy tree; good
pinned hash-bound record written; output replaced by unretimed bytes, output edited, source replaced
with restored old mtime, and same-total wrong pauses [[119, -12]] and [[500, -9], [1290, -3]] at
--expect 1950 all refused by name, nothing written).
From PROJ `python3 draft/selftest_draft.py` -> selftest_draft.log: ALL PASS 615/615, including the
new selftest plants (output replaced, output edited, source replaced old mtime, report without
dst_sha256, malformed --pauses, both same-total wrong-pause lists, report newer than output with
matching dst_sha256 records). Chunk spans unchanged: c01 draft 1-671 source 1-680, c02 draft
672-1286 source 681-1298, c03 draft 1287-1950 source 1299-1962.
From PROJ `python3 work/u4-filmgate-redo/census.py` -> census.log: live retime records 1. The C1
record draft/u4/c01/retime.json appeared during this job, after the patch landed; its report carries
src_sha256 and dst_sha256 matching the source and output files and pauses [[119, -9], [1290, -3]],
so it does not predate the fix and needs no re-record on provenance or pause grounds. It was not
touched.
