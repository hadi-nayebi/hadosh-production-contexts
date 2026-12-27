# REV-U4-FILMGATE-RETIME-REDO (Dec 26 2026) — verdict: right way

Independent probes on an isolated copy tree (draft/film_gate.py + draft/retime_record.py +
kit/retime_scene.py real copies, inode-checked, live files never touched): from PROJ
`python3 work/rev-u4-filmgate-retime-redo/probe.py` -> probe.log, ALL PASS (34 checks).
Selftest re-run independently under cpulock -> selftest_draft.log.

Must-fix 1 (hash-bound provenance) verified: kit/retime_scene.py hashes src before make_local/edits,
saves, hashes dst from the saved bytes, only then writes the report (source order checked);
the curve-mismatch failure branch writes a report with no dst_sha256 and saves nothing, and such a
report cannot record. draft/retime_record.py refuses by name, writing nothing, on: output replaced
by unretimed bytes, output edited by one byte, source replaced with restored old mtime, report
dst_sha256 tampered by one hex char, uppercase src_sha256, missing src/dst binding, short and
non-string dst_sha256. Good record (report newer than output, as now produced) writes with exact
hashes/pauses 1962 -> 1950.

Must-fix 2 (pinned pauses) verified: documented command in draft/DRAFT-METHOD.md ends
--expect 1950 --pauses '[[119,-9],[1290,-3]]' (exact list from draft/u4/chunks.json).
Refused by name, nothing written: same-total [[119,-12]], [[500,-9],[1290,-3]] and duplicate-frame
[[119,-9],[119,-3]]; wrong-total [[119,-9]]; reordered pin; malformed --pauses (not JSON, float,
bool, empty, short pair, object, 3-tuple, string delta, null, bare int). Pre-existing refusals
unchanged (wrong --expect, report names another src, orig-from-plan property); diffs vs
work/u4-filmgate-redo/backup/ touch only the hash binding, the --pauses pin, its selftest plants
and the documented command. Chunk spans unchanged (census in probe.log: live draft/u4/c01/retime.json
pauses [[119,-9],[1290,-3]], report hashes match the source/output files, count_outside 0).

ARCHIVE: --pauses stays optional, so an undocumented record command without the pin still records on
hash binding + --expect alone. The prior must-fix scoped the pin to the documented path, which now
carries it; making it required would break other units' retime records with different edit lists
unless each documents its own pin. Dropped as a named boundary, not a silent hole.
